"""MVP R12 headless low-battery survey test (EXP_SURVEY_008).

sim.launch.py navigation:=true. Owner decision (ADR 2026-11-24 "R12 Düşük Batarya
Politikası": option C plus option A's warning). The simulated pack level is set
at run time (rover_vehicle battery_percentage, test hook; no discharge model):
- warning level (survey policy battery.warning_pct): a new survey is refused
  (failed, BATTERY_LOW) and the rover does not move;
- critical level (battery.critical_pct) during a survey: the running goal stops,
  the rover retraces its own path to the survey start (never ground the body has
  not been on) and the survey ends partial naming the battery;
- at the critical level a new survey is refused as well.
Thresholds are fixed here before the run. Simulation evidence only: no battery,
safety or clearance claim.
"""

import importlib.util
import os
import math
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
from rclpy.qos import QoSProfile, ReliabilityPolicy
from rover_interfaces.action import SurveyArea
from rover_interfaces.msg import SurveyStatus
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
# Same obstacle-free polygon as EXP_SURVEY_001 (terrain start zone, no target).
POLYGON = [(1.0, -3.0), (5.0, -3.0), (5.0, 0.0), (1.0, 0.0)]
WARNING_TEST_PCT = 15.0           # below warning_pct 20, above critical_pct 10 (survey_simulation.yaml)
CRITICAL_TEST_PCT = 8.0           # below critical_pct 10
CRITICAL_AFTER_VALID_M2 = 4.0     # a few lanes in, so the own path back is long and bends
MAX_MOVE_REFUSED_M = 0.1          # a refused survey does not move the rover
MAX_START_ERROR_M = 0.5           # end of the retreat vs the survey start (ground truth both)
MAX_BODY_UNSCANNED_M2 = 0.5       # body on ground without valid evidence (whole survey)
REFUSAL_WALL_S = 60.0
SURVEY_WALL_TIMEOUT_S = 2400.0
FORBIDDEN = r"(?i)\b(safe|clear|cleared)\b"


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")
        ),
        launch_arguments={"headless": "true", "navigation": "true"}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


TEARDOWN_ABORTS = ("feedback publisher is invalid", "failed to publish message: failed to publish data")


class TestSurveyBattery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = node = rclpy.create_node("r12_battery_probe")
        cls.truth = None
        cls.statuses = []
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", lambda m: setattr(cls, "truth", m), 10)
        node.create_subscription(SurveyStatus, "/mission/survey_status", cls.statuses.append, RELIABLE)
        cls.survey = ActionClient(node, SurveyArea, "survey_area")
        cls.vehicle_params = node.create_client(SetParameters, "/rover_vehicle/set_parameters")
        assert cls.spin_until(lambda: cls.truth is not None, 240), "simulation did not start"
        assert cls.survey.wait_for_server(timeout_sec=240), "no survey_area server"
        assert cls.vehicle_params.wait_for_service(timeout_sec=60), "no rover_vehicle parameter service"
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

    def set_battery(self, pct: float):
        request = SetParameters.Request()
        request.parameters = [ParameterMsg(name="battery_percentage", value=ParameterValue(
            type=ParameterType.PARAMETER_DOUBLE, double_value=float(pct)))]
        future = self.vehicle_params.call_async(request)
        self.assertTrue(self.spin_until(future.done, 10))
        self.assertTrue(future.result().results[0].successful)
        self.spin_until(lambda: False, 3.0)  # /vehicle/battery is published once a second (sim)

    def latest(self, mission_id):
        mine = [s for s in self.statuses if s.mission_id == mission_id]
        return mine[-1] if mine else None

    def position(self):
        p = self.truth.pose.pose.position
        return p.x, p.y

    def start_survey(self, mission, polygon=POLYGON):
        goal = SurveyArea.Goal()
        goal.header.frame_id = "map"
        goal.mission_id = mission
        goal.boundary.points = [Point32(x=float(x), y=float(y)) for x, y in polygon]
        sent = self.survey.send_goal_async(goal)
        self.assertTrue(self.spin_until(sent.done, 30))
        handle = sent.result()
        self.assertTrue(handle.accepted)
        return handle, handle.get_result_async()

    def assert_refused(self, mission, label):
        here = self.position()
        handle, result = self.start_survey(mission)
        self.assertTrue(self.spin_until(result.done, REFUSAL_WALL_S), f"{label}: survey not refused in time")
        self.spin_until(lambda: False, 3.0)
        final = self.latest(mission)
        there = self.position()
        moved = math.hypot(there[0] - here[0], there[1] - here[1])
        print(f"EXP_SURVEY_008 {label}: status {result.result().status} phase {final.phase} code "
              f"{final.completion_code} valid {final.valid_scanned_area_m2:.2f} m2, moved {moved:.2f} m; "
              f"detail '{final.detail}'", flush=True)
        self.assertEqual(result.result().status, GoalStatus.STATUS_ABORTED)
        self.assertEqual((final.phase, final.completion_code), ("failed", "BATTERY_LOW"))
        self.assertIn("new survey refused", final.detail)
        self.assertEqual(final.valid_scanned_area_m2, 0.0)
        self.assertLessEqual(moved, MAX_MOVE_REFUSED_M)
        self.assertNotRegex(final.detail.replace("not a safety certification", ""), FORBIDDEN)

    def test_1_warning_level_refuses_a_new_survey(self):
        self.set_battery(WARNING_TEST_PCT)
        try:
            self.assert_refused("r12-battery-warning", "warning")
        finally:
            self.set_battery(100.0)

    def test_2_critical_level_stops_the_survey_and_retraces_the_own_path(self, proc_output):
        mission = "r12-battery-critical"
        start = self.position()
        handle, result = self.start_survey(mission)
        started = time.monotonic()

        def valid_enough():
            s = self.latest(mission)
            return result.done() or (s is not None and s.valid_scanned_area_m2 >= CRITICAL_AFTER_VALID_M2)
        self.assertTrue(self.spin_until(valid_enough, SURVEY_WALL_TIMEOUT_S))
        self.assertFalse(result.done(), "survey ended before the battery reached the critical level")
        at_critical = self.position()
        valid_at_critical = self.latest(mission).valid_scanned_area_m2
        self.set_battery(CRITICAL_TEST_PCT)
        critical_at = time.monotonic()
        self.spin_until(result.done, SURVEY_WALL_TIMEOUT_S - (time.monotonic() - started))
        if not result.done():
            handle.cancel_goal_async()
            self.spin_until(lambda: False, 3.0)
            self.fail("survey did not finish after the critical level")
        self.spin_until(lambda: False, 3.0)
        wrapped = result.result()
        final = self.latest(mission)
        end = self.position()
        to_start = math.hypot(end[0] - start[0], end[1] - start[1])
        away = math.hypot(at_critical[0] - start[0], at_critical[1] - start[1])
        retreat_cells = sum(int(m.group(1)) for m in re.finditer(
            r"body entered (\d+) unscanned cell\(s\)[^\n]*during battery retreat",
            "".join(o.text.decode(errors="replace") for o in proc_output)))
        print(f"EXP_SURVEY_008 critical: valid at critical {valid_at_critical:.2f} m2, {away:.2f} m from the start; "
              f"survey ended {time.monotonic() - critical_at:.0f} s wall later; end {to_start:.2f} m from the start; "
              f"cells entered during the retreat {retreat_cells}; status {wrapped.status} phase {final.phase} code "
              f"{final.completion_code}; valid {final.valid_scanned_area_m2:.2f} unknown "
              f"{final.unknown_area_m2:.2f} m2; "
              f"detail '{final.detail}'", flush=True)
        self.assertEqual(wrapped.status, GoalStatus.STATUS_SUCCEEDED)
        self.assertEqual(final.phase, "partial", final.detail)
        self.assertIn("battery critical", final.detail)
        self.assertIn("retraced own track towards the survey start", final.detail)
        self.assertIn("succeeded", final.detail)
        self.assertLessEqual(to_start, MAX_START_ERROR_M)
        body = float(re.search(r"body on unscanned ground ([0-9.]+) m2", final.detail).group(1))
        self.assertLessEqual(body, MAX_BODY_UNSCANNED_M2)
        self.assertNotRegex(final.detail.replace("not a safety certification", ""), FORBIDDEN)

    def test_3_critical_level_refuses_a_new_survey_too(self):
        self.set_battery(CRITICAL_TEST_PCT)
        try:
            self.assert_refused("r12-battery-critical-new", "critical")
        finally:
            self.set_battery(100.0)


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
