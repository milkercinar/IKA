"""MVP R13 slice 1 headless survey test (EXP_SURVEY_001).

sim.launch.py navigation:=true (Nav2 chain + rover_survey survey_manager). A
4 x 3 m local-map polygon south-east of the start, free of world obstacles and
of the test-only inert targets, is surveyed through SurveyArea. Thresholds are
fixed here before the run. Simulation evidence only: no detection-performance,
safety or clearance claim; scanned_no_indication is not "safe".
"""

import math
import os
from pathlib import Path
import time
import unittest
import uuid

from action_msgs.msg import GoalStatus
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Point32
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from nav_msgs.msg import Odometry, Path as PathMsg
import pytest
import rclpy
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rover_interfaces.action import SurveyArea
from rover_interfaces.msg import SurveyGrid, SurveyStatus
from std_srvs.srv import Trigger
import yaml

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

RELIABLE = QoSProfile(depth=50, reliability=ReliabilityPolicy.RELIABLE)
MAP_LATCHED = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
POLICY = yaml.safe_load(
    (Path(get_package_share_directory("rover_survey")) / "config" / "survey_simulation.yaml").read_text()
)
# Map frame starts at the spawn pose (world origin). No collision object or
# inert target lies inside or within 1 m of this box (terrain.yaml start zone,
# synthetic_ground_targets.yaml).
POLYGON = [(1.0, -3.0), (5.0, -3.0), (5.0, 0.0), (1.0, 0.0)]
MIN_VALID_SHARE = 0.90       # valid_scanned / reachable
MAX_DEGRADED_SHARE = 0.05    # degraded / reachable
MAX_UNREACHABLE_SHARE = 0.10  # unreachable / requested
SURVEY_WALL_TIMEOUT_S = 900.0


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")
        ),
        launch_arguments={"headless": "true", "navigation": "true"}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


class TestSurvey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = node = rclpy.create_node("r13_survey_probe")
        cls.truth = None
        cls.grids, cls.statuses, cls.routes = [], [], []
        cls.publisher_violations = []
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", lambda m: setattr(cls, "truth", m), 10)
        node.create_subscription(SurveyGrid, "/mapping/survey_state", cls.grids.append, MAP_LATCHED)
        node.create_subscription(SurveyStatus, "/mission/survey_status", cls.statuses.append, RELIABLE)
        node.create_subscription(PathMsg, "/navigation/survey_route", cls.routes.append, RELIABLE)
        cls.survey = ActionClient(node, SurveyArea, "survey_area")
        assert cls.spin_until(lambda: cls.truth is not None, 240), "simulation did not start"
        assert cls.survey.wait_for_server(timeout_sec=240), "no survey_area server"
        # Nav2 must be active as well (the survey drives through it).
        active = cls.node.create_client(Trigger, "/lifecycle_manager_navigation/is_active")
        deadline = time.monotonic() + 300
        while time.monotonic() < deadline:
            if active.wait_for_service(timeout_sec=1.0):
                future = active.call_async(Trigger.Request())
                if cls.spin_until(future.done, 5) and future.result().success:
                    break
            cls.spin_until(lambda: False, 2.0)
        else:
            raise AssertionError("Nav2 never became active")

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def spin_until(cls, predicate, wall_timeout):
        deadline = time.monotonic() + wall_timeout
        last_check = 0.0
        while time.monotonic() < deadline and not predicate():
            rclpy.spin_once(cls.node, timeout_sec=0.05)
            if time.monotonic() - last_check > 1.0:
                last_check = time.monotonic()
                names = {i.node_name for i in cls.node.get_publishers_info_by_topic("/cmd_vel")}
                if names and names != {"collision_monitor"}:
                    cls.publisher_violations.append(sorted(names))
        return predicate()

    def goal(self, mission_id, points, frame="map"):
        goal = SurveyArea.Goal()
        goal.header.frame_id = frame
        goal.mission_id = mission_id
        goal.boundary.points = [Point32(x=float(x), y=float(y)) for x, y in points]
        sent = self.survey.send_goal_async(goal)
        self.assertTrue(self.spin_until(sent.done, 30))
        return sent.result()

    def test_1_invalid_polygons_are_rejected(self):
        bow_tie = [(1.0, -3.0), (5.0, 0.0), (5.0, -3.0), (1.0, 0.0)]
        self.assertFalse(self.goal("bad-bowtie", bow_tie).accepted)
        self.assertFalse(self.goal("bad-frame", POLYGON, frame="wgs84").accepted)
        self.assertFalse(self.goal("bad-tiny", [(1, -1), (1.5, -1), (1.5, -0.5)]).accepted)

    def test_2_survey_polygon(self):
        handle = self.goal("r13-survey", POLYGON)
        self.assertTrue(handle.accepted)
        result = handle.get_result_async()
        self.spin_until(result.done, SURVEY_WALL_TIMEOUT_S)
        if not result.done():
            handle.cancel_goal_async()
            self.spin_until(lambda: False, 3.0)
            self.fail("survey did not finish")
        self.spin_until(lambda: False, 3.0)  # final status and grid
        wrapped = result.result()
        final = [s for s in self.statuses if s.mission_id == "r13-survey"][-1]
        reachable = max(final.reachable_area_m2, 1e-6)
        print(
            f"EXP_SURVEY_001: status {wrapped.status} phase {final.phase} code {final.completion_code}; "
            f"requested {final.requested_area_m2:.2f} reachable {final.reachable_area_m2:.2f} "
            f"valid {final.valid_scanned_area_m2:.2f} degraded {final.degraded_area_m2:.2f} "
            f"unknown {final.unknown_area_m2:.2f} unreachable {final.unreachable_area_m2:.2f} m2; "
            f"suspected {final.suspected_hazard_count}; progress {final.progress_percent:.1f}; detail '{final.detail}'",
            flush=True,
        )
        self.assertEqual(wrapped.status, GoalStatus.STATUS_SUCCEEDED)
        self.assertIn(final.phase, ("completed", "partial"))
        self.assertAlmostEqual(final.requested_area_m2, 12.0, places=3)
        self.assertGreaterEqual(final.valid_scanned_area_m2 / reachable, MIN_VALID_SHARE)
        self.assertLessEqual(final.degraded_area_m2 / reachable, MAX_DEGRADED_SHARE)
        self.assertLessEqual(final.unreachable_area_m2 / final.requested_area_m2, MAX_UNREACHABLE_SHARE)
        self.assertEqual(final.suspected_hazard_count, 0)
        self.assertNotRegex(final.detail.replace("not a safety certification", ""), r"(?i)\b(safe|clear|cleared)\b")
        self.assertEqual(wrapped.result.completion_code, final.completion_code)
        self.assertEqual(self.publisher_violations, [], "a direct /cmd_vel publisher appeared")

    def test_3_evidence_grid_and_route_contract(self):
        self.assertTrue(self.grids, "no /mapping/survey_state")
        grid = self.grids[-1]
        self.assertEqual(grid.header.frame_id, "map")
        self.assertEqual(grid.policy_version, POLICY["policy_version"])
        self.assertTrue(set(grid.cells) <= {SurveyGrid.UNKNOWN, SurveyGrid.SCANNED_NO_INDICATION,
                                             SurveyGrid.SUSPECTED_HAZARD, SurveyGrid.DEGRADED_SCAN},
                        "rover assigned an authority-only evidence state")
        scanned = sum(1 for c in grid.cells if c == SurveyGrid.SCANNED_NO_INDICATION) * grid.info.resolution ** 2
        self.assertGreater(scanned, 0.9 * 12.0 * MIN_VALID_SHARE * 0.9)
        self.assertTrue(self.routes and self.routes[-1].header.frame_id == "map" and len(self.routes[-1].poses) >= 4)
        lane_ys = sorted({round(p.pose.position.y, 2) for p in self.routes[-1].poses})
        spacing = POLICY["detector"]["swath_m"] * (1 - POLICY["lanes"]["overlap"])
        self.assertTrue(all(b - a <= spacing + 1e-6 for a, b in zip(lane_ys, lane_ys[1:])))


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info):
        # Same teardown tolerance as test_sim_navigation: Humble collision_monitor
        # can segfault in its own SIGINT cleanup after the tests passed.
        for info in proc_info:
            if info.process_name.startswith("collision_monitor") and info.returncode == -11:
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
