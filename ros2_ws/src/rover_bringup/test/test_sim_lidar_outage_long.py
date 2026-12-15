"""Long LiDAR outage: localization comes back and the rover navigates again (EXP_LOC_001).

sim.launch.py navigation:=true lidar_fault_gate:=true: the LiDAR cloud reaches
/sensors/lidar/points through rover_simulation sim_sensor_fault_gate.py, whose runtime
parameter `suspend` (test hook) stops it for every consumer at once, like a driver or
cable fault. sim-v0.6 EXP_RELEASE_008 negative run 5 lost the simulated LiDAR for 115 s
(a host network fault): GLIM integrated the IMU alone, came back ~104 m off in steady
corrections, lio_map_bridge rejected every one of them for the rest of the run and published
no /localization/pose. Here the LiDAR is suspended for LONG_SUSPEND_SIM_S while the rover
stands, then:
1. /localization/pose is published again within RESUME_POSE_SIM_S;
2. the map pose is within MAX_POSE_ERROR_M / MAX_YAW_ERROR_RAD of ground truth;
3. two NavigateToPose goals succeed and the map pose stays within the same limits.
Thresholds are fixed here before the run. Simulation evidence only: no sensor-reliability,
localization-performance or safety claim.
"""

import importlib.util
import math
import os
import time
import unittest
import uuid

from action_msgs.msg import GoalStatus
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseWithCovarianceStamped
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import Odometry
import pytest
from rcl_interfaces.msg import Parameter as ParameterMsg, ParameterType, ParameterValue
from rcl_interfaces.srv import SetParameters
import rclpy
from rclpy.action import ActionClient
from rclpy.duration import Duration
from rclpy.qos import QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from std_srvs.srv import Trigger
from tf2_ros import Buffer, TransformListener

_SHUTDOWN_SPEC = importlib.util.spec_from_file_location(
    "shutdown_checks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shutdown_checks.py"))
shutdown_checks = importlib.util.module_from_spec(_SHUTDOWN_SPEC)
_SHUTDOWN_SPEC.loader.exec_module(shutdown_checks)

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

RELIABLE = QoSProfile(depth=50, reliability=ReliabilityPolicy.RELIABLE)
SETTLE_BEFORE_SIM_S = 10.0        # GLIM and the bridge settle at the start pose
LONG_SUSPEND_SIM_S = 90.0         # EXP_RELEASE_005: 36 s sim already left GLIM unable to return
RESUME_POSE_SIM_S = 30.0          # a /localization/pose again within this after the LiDAR returns
MAX_POSE_ERROR_M = 0.30           # map pose vs ground truth (rover stood during the outage)
MAX_YAW_ERROR_RAD = 0.10
# Obstacle-free start zone (EXP_SURVEY_001 polygon (1, -3) - (5, 0)); spawn at the map origin.
GOALS = [(4.0, -1.5), (1.0, -0.5)]
NAV_WALL_TIMEOUT_S = 600.0
SIM_WINDOW_WALL_TIMEOUT_S = 600.0  # wall bound on any sim-time window (a stalled clock fails the test)


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")
        ),
        launch_arguments={"headless": "true", "navigation": "true", "lidar_fault_gate": "true"}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


# Same teardown tolerances as test_sim_survey_lidar.
TEARDOWN_ABORTS = ("feedback publisher is invalid", "failed to publish message: failed to publish data")


class TestLongLidarOutage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = node = rclpy.create_node("loc_outage_probe")
        cls.truth = None
        cls.pose_stamps = []
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", lambda m: setattr(cls, "truth", m), 10)
        node.create_subscription(PoseWithCovarianceStamped, "/localization/pose",
                                 lambda m: cls.pose_stamps.append(m.header.stamp.sec + 1e-9 * m.header.stamp.nanosec),
                                 RELIABLE)
        cls.navigate = ActionClient(node, NavigateToPose, "navigate_to_pose")
        cls.gate_params = node.create_client(SetParameters, "/sim_sensor_fault_gate/set_parameters")
        cls.tf_buffer = Buffer()
        cls.tf_listener = TransformListener(cls.tf_buffer, node)
        assert cls.spin_until(lambda: cls.truth is not None, 240), "simulation did not start"
        assert cls.navigate.wait_for_server(timeout_sec=240), "no navigate_to_pose server"
        assert cls.gate_params.wait_for_service(timeout_sec=60), "no sim_sensor_fault_gate parameter service"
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

    @classmethod
    def sim_now(cls) -> float:
        s = cls.truth.header.stamp
        return s.sec + 1e-9 * s.nanosec

    def spin_sim(self, seconds: float, stop=lambda: False):
        end = self.sim_now() + seconds
        self.assertTrue(self.spin_until(lambda: stop() or self.sim_now() >= end, SIM_WINDOW_WALL_TIMEOUT_S),
                        "sim clock stalled")

    def set_suspended(self, value: bool):
        request = SetParameters.Request()
        request.parameters = [ParameterMsg(name="suspend", value=ParameterValue(
            type=ParameterType.PARAMETER_BOOL, bool_value=value))]
        future = self.gate_params.call_async(request)
        self.assertTrue(self.spin_until(future.done, 10))
        self.assertTrue(future.result().results[0].successful)

    def pose_error(self):
        """Planar map -> base_link (newest TF) vs ground truth (spawn at the map origin)."""
        try:
            tf = self.tf_buffer.lookup_transform("map", "base_link", Time(), Duration(seconds=0.5))
        except Exception:  # noqa: BLE001 - no map pose at all is reported as an error
            return None
        t, q = tf.transform.translation, tf.transform.rotation
        p, g = self.truth.pose.pose.position, self.truth.pose.pose.orientation
        yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        true_yaw = math.atan2(2.0 * (g.w * g.z + g.x * g.y), 1.0 - 2.0 * (g.y * g.y + g.z * g.z))
        return math.hypot(t.x - p.x, t.y - p.y), abs(math.atan2(math.sin(yaw - true_yaw), math.cos(yaw - true_yaw)))

    def go(self, xy):
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = "map"
        goal.pose.pose.position.x, goal.pose.pose.position.y = float(xy[0]), float(xy[1])
        goal.pose.pose.orientation.w = 1.0
        sent = self.navigate.send_goal_async(goal)
        self.assertTrue(self.spin_until(sent.done, 30), "goal not answered")
        handle = sent.result()
        self.assertTrue(handle.accepted, "goal rejected")
        result = handle.get_result_async()
        self.spin_until(result.done, NAV_WALL_TIMEOUT_S)
        if not result.done():
            handle.cancel_goal_async()
            self.spin_until(lambda: False, 2.0)
            return None
        return result.result().status

    def test_1_localization_returns_after_a_long_outage_and_the_rover_navigates(self):
        self.spin_sim(SETTLE_BEFORE_SIM_S)
        error_before = self.pose_error()
        self.set_suspended(True)
        suspended_at = self.sim_now()
        self.spin_sim(LONG_SUSPEND_SIM_S)
        self.set_suspended(False)
        resumed_at = self.sim_now()
        print(f"EXP_LOC_001: LiDAR suspended {resumed_at - suspended_at:.1f} s sim; map pose error before "
              f"{error_before} (m, rad)", flush=True)
        self.spin_sim(RESUME_POSE_SIM_S, lambda: any(s > resumed_at + 1.0 for s in self.pose_stamps))
        after = [s for s in self.pose_stamps if s > resumed_at + 1.0]
        first = after[0] - resumed_at if after else None
        self.spin_sim(5.0)
        error_after = self.pose_error()
        print(f"EXP_LOC_001: first /localization/pose {first} s sim after the LiDAR returned; map pose error "
              f"{error_after} (m, rad)", flush=True)
        results = []
        for xy in GOALS:
            status = self.go(xy)
            self.spin_until(lambda: False, 1.0)
            error = self.pose_error()
            results.append((xy, status, error))
            print(f"EXP_LOC_001: goal {xy} status {status}; map pose error {error} (m, rad)", flush=True)
        self.assertIsNotNone(first, f"no /localization/pose within {RESUME_POSE_SIM_S} s sim of the LiDAR's return")
        for error in [error_after] + [r[2] for r in results]:
            self.assertIsNotNone(error, "no map -> base_link")
            self.assertLessEqual(error[0], MAX_POSE_ERROR_M)
            self.assertLessEqual(error[1], MAX_YAW_ERROR_RAD)
        for xy, status, _ in results:
            self.assertEqual(status, GoalStatus.STATUS_SUCCEEDED, f"goal {xy}")


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        # Same teardown tolerances as test_sim_survey_lidar.
        for info in proc_info:
            if info.process_name.startswith("collision_monitor") and info.returncode == -11:
                continue
            if info.process_name.startswith(("behavior_server", "bt_navigator")) and info.returncode == -6:
                text = "".join(o.text.decode(errors="replace") for o in proc_output
                               if o.process_name == info.process_name)
                if "signal_handler(SIGINT" in text and any(sig in text for sig in TEARDOWN_ABORTS):
                    continue
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
