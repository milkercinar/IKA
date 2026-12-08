"""MVP R12 headless localization-loss survey test (EXP_SURVEY_005).

sim.launch.py navigation:=true. lio_map_bridge keeps re-stamping the held
map -> odom while GLIM is silent, so the survey checks the stamp of the last
accepted correction (/localization/pose) for every sample (R12, ADR "R12
Lokalizasyon Kaybı"). While SurveyArea scans an obstacle-free 4 x 3 m polygon,
GLIM corrections are suspended for a window (lio_map_bridge runtime parameter
suspend_corrections, test hook): once the last correction is older than the
policy's map_odom_max_age_s no reading becomes valid coverage and the rover holds
position; it resumes when corrections come back and the survey still ends
completed. With corrections suspended for a whole second survey nothing becomes
valid coverage and the survey stops partial naming the localization loss.
Thresholds are fixed here before the run. Simulation evidence only: no
localization-performance, safety or clearance claim.
"""

import importlib.util
import os
import re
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
from nav_msgs.msg import Odometry
import pytest
from rcl_interfaces.msg import Parameter as ParameterMsg, ParameterType, ParameterValue
from rcl_interfaces.srv import SetParameters
import rclpy
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rover_interfaces.action import SurveyArea
from rover_interfaces.msg import SurveyGrid, SurveyStatus
from std_srvs.srv import Trigger

_SHUTDOWN_SPEC = importlib.util.spec_from_file_location(
    "shutdown_checks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shutdown_checks.py"))
shutdown_checks = importlib.util.module_from_spec(_SHUTDOWN_SPEC)
_SHUTDOWN_SPEC.loader.exec_module(shutdown_checks)

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

RELIABLE = QoSProfile(depth=50, reliability=ReliabilityPolicy.RELIABLE)
MAP_LATCHED = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
# Same obstacle-free polygon as EXP_SURVEY_001 (terrain start zone, no target).
POLYGON = [(1.0, -3.0), (5.0, -3.0), (5.0, 0.0), (1.0, 0.0)]
SUSPEND_AFTER_VALID_M2 = 2.0      # start the loss once this much ground is validly scanned
SUSPEND_WALL_S = 40.0             # loss window (wall, ~14 s sim), shorter than the node's hold limit (60 s sim)
STALE_SETTLE_WALL_S = 10.0        # map_odom_max_age_s 2.0 s sim (~6 s wall at RTF 0.35) + hold reaction
MAX_MOVE_AFTER_SETTLE_M = 0.3     # the rover holds position once localization is not current
MAX_VALID_GROWTH_AFTER_SETTLE_M2 = 0.05  # no new valid coverage while localization is not current
LOSS_REASON = "map pose not current (localization lost)"
MAX_FINAL_DEGRADED_SHARE = 0.02   # degraded / reachable at the end
MIN_VALID_OF_REACHABLE = 0.98
MAX_BODY_UNSCANNED_M2 = 0.5       # body on ground without valid evidence (whole survey)
SURVEY_WALL_TIMEOUT_S = 2400.0


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")
        ),
        launch_arguments={"headless": "true", "navigation": "true"}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


# Humble Nav2 action servers abort in their SIGINT cleanup when a behavior is still
# publishing (EXP_SURVEY_003 attempt 11: rcl_action feedback; R14 regression zr2:
# rcl publisher). Only these exact signatures after SIGINT are tolerated.
TEARDOWN_ABORTS = ("feedback publisher is invalid", "failed to publish message: failed to publish data")


class TestSurveyLocalizationLoss(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = node = rclpy.create_node("r12_localization_probe")
        cls.truth = None
        cls.statuses = []
        cls.grids = []
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", lambda m: setattr(cls, "truth", m), 10)
        node.create_subscription(SurveyStatus, "/mission/survey_status", cls.statuses.append, RELIABLE)
        node.create_subscription(SurveyGrid, "/mapping/survey_state", cls.grids.append, MAP_LATCHED)
        cls.survey = ActionClient(node, SurveyArea, "survey_area")
        cls.bridge_params = node.create_client(SetParameters, "/lio_map_bridge/set_parameters")
        assert cls.spin_until(lambda: cls.truth is not None, 240), "simulation did not start"
        assert cls.survey.wait_for_server(timeout_sec=240), "no survey_area server"
        assert cls.bridge_params.wait_for_service(timeout_sec=60), "no lio_map_bridge parameter service"
        active = node.create_client(Trigger, "/lifecycle_manager_navigation/is_active")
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
        while time.monotonic() < deadline and not predicate():
            rclpy.spin_once(cls.node, timeout_sec=0.05)
        return predicate()

    def set_suspended(self, value: bool):
        request = SetParameters.Request()
        request.parameters = [ParameterMsg(name="suspend_corrections", value=ParameterValue(
            type=ParameterType.PARAMETER_BOOL, bool_value=value))]
        future = self.bridge_params.call_async(request)
        self.assertTrue(self.spin_until(future.done, 10))
        self.assertTrue(future.result().results[0].successful)

    def latest(self, mission_id):
        mine = [s for s in self.statuses if s.mission_id == mission_id]
        return mine[-1] if mine else None

    def position(self):
        p = self.truth.pose.pose.position
        return p.x, p.y

    def test_1_survey_holds_while_localization_is_lost_and_completes_after(self):
        mission = "r12-localization-window"
        goal = SurveyArea.Goal()
        goal.header.frame_id = "map"
        goal.mission_id = mission
        goal.boundary.points = [Point32(x=float(x), y=float(y)) for x, y in POLYGON]
        sent = self.survey.send_goal_async(goal)
        self.assertTrue(self.spin_until(sent.done, 30))
        handle = sent.result()
        self.assertTrue(handle.accepted)
        result = handle.get_result_async()
        started = time.monotonic()

        def valid_enough():
            s = self.latest(mission)
            return result.done() or (s is not None and s.valid_scanned_area_m2 >= SUSPEND_AFTER_VALID_M2)
        self.assertTrue(self.spin_until(valid_enough, SURVEY_WALL_TIMEOUT_S))
        self.assertFalse(result.done(), "survey ended before the loss window")
        self.set_suspended(True)
        suspended_at = time.monotonic()
        self.spin_until(lambda: result.done(), STALE_SETTLE_WALL_S)
        settled = self.latest(mission)
        before = self.position()
        self.spin_until(lambda: result.done(), SUSPEND_WALL_S - (time.monotonic() - suspended_at))
        after = self.position()
        ended = self.latest(mission)
        self.set_suspended(False)
        moved = ((after[0] - before[0]) ** 2 + (after[1] - before[1]) ** 2) ** 0.5
        growth = ended.valid_scanned_area_m2 - settled.valid_scanned_area_m2
        print(f"EXP_SURVEY_005: loss window {SUSPEND_WALL_S:.0f} s wall; after {STALE_SETTLE_WALL_S:.0f} s: "
              f"moved {moved:.2f} m, valid growth {growth:.2f} m2 (valid {settled.valid_scanned_area_m2:.2f} -> "
              f"{ended.valid_scanned_area_m2:.2f})", flush=True)

        self.spin_until(result.done, SURVEY_WALL_TIMEOUT_S - (time.monotonic() - started))
        if not result.done():
            handle.cancel_goal_async()
            self.spin_until(lambda: False, 3.0)
            self.fail("survey did not finish")
        self.spin_until(lambda: False, 3.0)
        wrapped = result.result()
        final = self.latest(mission)
        reachable = max(final.reachable_area_m2, 1e-6)
        print(f"EXP_SURVEY_005: {time.monotonic() - started:.0f} s wall; status {wrapped.status} phase {final.phase} "
              f"code {final.completion_code}; reachable {final.reachable_area_m2:.2f} valid "
              f"{final.valid_scanned_area_m2:.2f} degraded {final.degraded_area_m2:.2f} unknown "
              f"{final.unknown_area_m2:.2f} m2; detail '{final.detail}'", flush=True)
        self.assertLessEqual(moved, MAX_MOVE_AFTER_SETTLE_M)
        self.assertLessEqual(growth, MAX_VALID_GROWTH_AFTER_SETTLE_M2)
        body = float(re.search(r"body on unscanned ground ([0-9.]+) m2", final.detail).group(1))
        self.assertLessEqual(body, MAX_BODY_UNSCANNED_M2)
        self.assertEqual(wrapped.status, GoalStatus.STATUS_SUCCEEDED)
        self.assertEqual(final.phase, "completed", final.detail)
        self.assertLessEqual(final.degraded_area_m2 / reachable, MAX_FINAL_DEGRADED_SHARE)
        self.assertGreaterEqual(final.valid_scanned_area_m2 / reachable, MIN_VALID_OF_REACHABLE)
        self.assertEqual(final.suspected_hazard_count, 0)

    def test_2_a_survey_without_localization_is_not_completed(self):
        """GLIM corrections suspended for a whole second survey: nothing becomes valid coverage."""
        mission = "r12-localization-lost"
        self.set_suspended(True)
        try:
            self.spin_until(lambda: False, STALE_SETTLE_WALL_S)
            goal = SurveyArea.Goal()
            goal.header.frame_id = "map"
            goal.mission_id = mission
            goal.boundary.points = [Point32(x=float(x), y=float(y)) for x, y in
                                    [(-3.0, -1.0), (-1.0, -1.0), (-1.0, 1.0), (-3.0, 1.0)]]
            sent = self.survey.send_goal_async(goal)
            self.assertTrue(self.spin_until(sent.done, 30))
            handle = sent.result()
            self.assertTrue(handle.accepted)
            result = handle.get_result_async()
            self.spin_until(result.done, SURVEY_WALL_TIMEOUT_S)
            if not result.done():
                handle.cancel_goal_async()
                self.spin_until(lambda: False, 3.0)
                self.fail("survey did not finish")
            self.spin_until(lambda: False, 3.0)
        finally:
            self.set_suspended(False)
        final = self.latest(mission)
        print(f"EXP_SURVEY_005 lost: phase {final.phase} valid {final.valid_scanned_area_m2:.2f} "
              f"degraded {final.degraded_area_m2:.2f} unknown {final.unknown_area_m2:.2f} m2; "
              f"detail '{final.detail}'", flush=True)
        self.assertEqual(final.phase, "partial")
        self.assertEqual(final.valid_scanned_area_m2, 0.0)
        self.assertIn(LOSS_REASON, final.detail)
        self.assertIn("survey stopped", final.detail)
        body = float(re.search(r"body on unscanned ground ([0-9.]+) m2", final.detail).group(1))
        self.assertLessEqual(body, MAX_BODY_UNSCANNED_M2)
        self.assertNotRegex(final.detail.replace("not a safety certification", ""), r"(?i)\b(safe|clear|cleared)\b")


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        # Same teardown tolerances as test_sim_survey.
        for info in proc_info:
            if info.process_name.startswith("collision_monitor") and info.returncode == -11:
                continue
            # Humble rcl_action teardown race after SIGINT, same signature in both Nav2
            # action servers (bt_navigator seen in EXP_HAZARD_001).
            if info.process_name.startswith(("behavior_server", "bt_navigator")) and info.returncode == -6:
                text = "".join(o.text.decode(errors="replace") for o in proc_output
                               if o.process_name == info.process_name)
                if "signal_handler(SIGINT" in text and any(sig in text for sig in TEARDOWN_ABORTS):
                    continue
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
