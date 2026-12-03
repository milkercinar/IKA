"""MVP R18.2 Z6: a square on a featureless plain (EXP_ROBUST_002).

sim.launch.py with the generated rough_terrain.sdf (v0.6), navigation:=true, start `plain`: bare flat
ground, nothing within 160 m (LiDAR range 60 m). GLIM sees only the ground, so its x, y and yaw are
not pinned (degenerate); on a bare plain it ran away 1.5-14 m before (EXP_TERRAIN_004). The rover
drives a SIDE_M square through four Nav2 goals and back. Thresholds fixed before the first run
(2026-11-30):
  every goal SUCCEEDED; at every goal |map->base_link - ground truth| <= MAX_LOC_ERROR_M.
The degeneracy gate is chosen outside the test (IKA_GLIM_DEGENERACY_MIN, lio_mapping.launch.py), so
the same test measures it on and off. Simulation placeholder; not an open-field capability claim.
"""

import importlib.util
import math
import os
import time
import unittest
import uuid

from action_msgs.msg import GoalStatus
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseStamped, Vector3Stamped
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import Odometry
import pytest
import rclpy
from rclpy.action import ActionClient
from rclpy.time import Time
from rosgraph_msgs.msg import Clock
from tf2_ros import Buffer, TransformException, TransformListener
import yaml

_SHUTDOWN_SPEC = importlib.util.spec_from_file_location(
    "shutdown_checks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shutdown_checks.py"))
shutdown_checks = importlib.util.module_from_spec(_SHUTDOWN_SPEC)
_SHUTDOWN_SPEC.loader.exec_module(shutdown_checks)

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

SIM_SHARE = get_package_share_directory("rover_simulation")
MANIFEST = yaml.safe_load(open(os.path.join(SIM_SHARE, "config", "rough_terrain_manifest.yaml"), encoding="utf-8"))
START = MANIFEST["starts"]["plain"]

GOAL_WALL_TIMEOUT_S = 600.0
SIDE_M = 12.0
MAX_LOC_ERROR_M = 1.0


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")),
        launch_arguments={"headless": "false" if os.environ.get("IKA_SIM_GUI") else "true", "navigation": "true",
                          "world": os.path.join(SIM_SHARE, "worlds", "rough_terrain.sdf"),
                          "x": str(START[0]), "y": str(START[1]), "z": str(START[2]),
                          "yaw": str(START[3])}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


class TestPlain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r18_plain_probe")
        cls.track, cls.sim, cls.obs, cls.glim = [], 0.0, [], None
        cls.node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 50)
        cls.node.create_subscription(Clock, "/clock", lambda m: setattr(cls, "sim", m.clock.sec + m.clock.nanosec * 1e-9),
                                     10)
        # diagnostics only: the scan observability (smallest eigenvalue) and GLIM's raw odometry
        cls.node.create_subscription(Vector3Stamped, "/glim_ros/observability", lambda m: cls.obs.append(m.vector.x), 10)
        cls.node.create_subscription(Odometry, "/glim_ros/odom", lambda m: setattr(cls, "glim", m.pose.pose.position), 10)
        cls.nav = ActionClient(cls.node, NavigateToPose, "/navigate_to_pose")
        cls.tf_buffer = Buffer()
        cls.tf_listener = TransformListener(cls.tf_buffer, cls.node)

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def on_truth(cls, msg):
        p = msg.pose.pose
        cls.track.append((cls.sim, p.position.x, p.position.y, yaw_of(p.orientation)))

    def spin_until(self, pred, wall):
        end = time.monotonic() + wall
        while time.monotonic() < end and not pred():
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return bool(pred())

    def truth_in_map(self):
        t = self.track[-1]
        x0, y0, yaw0 = self.start
        c, s = math.cos(-yaw0), math.sin(-yaw0)
        return c * (t[1] - x0) - s * (t[2] - y0), s * (t[1] - x0) + c * (t[2] - y0)

    def go(self, mx, my, yaw):
        goal = NavigateToPose.Goal()
        goal.pose = PoseStamped()
        goal.pose.header.frame_id = "map"
        goal.pose.pose.position.x, goal.pose.pose.position.y = mx, my
        goal.pose.pose.orientation.z, goal.pose.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
        sent = self.nav.send_goal_async(goal)
        self.spin_until(sent.done, 30.0)
        handle = sent.result()
        if handle is None or not handle.accepted:
            return GoalStatus.STATUS_ABORTED
        result = handle.get_result_async()
        if not self.spin_until(result.done, GOAL_WALL_TIMEOUT_S):
            handle.cancel_goal_async()
            self.spin_until(lambda: False, 5.0)
            return GoalStatus.STATUS_CANCELED
        return result.result().status

    def test_square_on_a_featureless_plain(self):
        self.assertTrue(self.spin_until(lambda: self.track and self.sim > 5.0, 300), "no ground truth")
        self.assertTrue(self.nav.wait_for_server(timeout_sec=300.0), "no navigate_to_pose")
        self.spin_until(lambda: False, 15.0)
        t = self.track[-1]
        self.start = (t[1], t[2], t[3])
        corners = [(SIDE_M, 0.0), (SIDE_M, SIDE_M), (0.0, SIDE_M), (0.0, 0.0)]
        results, prev = [], (0.0, 0.0)
        for k, (mx, my) in enumerate(corners):
            yaw = math.atan2(my - prev[1], mx - prev[0])
            started = time.monotonic()
            self.obs.clear()
            status = self.go(mx, my, yaw)
            self.spin_until(lambda: False, 2.0)
            tx, ty = self.truth_in_map()
            try:
                p = self.tf_buffer.lookup_transform("map", "base_link", Time()).transform.translation
                loc = math.hypot(p.x - tx, p.y - ty)
            except TransformException:
                loc = math.inf
            glim = math.hypot(self.glim.x - tx, self.glim.y - ty) if self.glim is not None else math.nan
            obs = (min(self.obs), sum(self.obs) / len(self.obs)) if self.obs else (math.nan, math.nan)
            results.append((k, status, loc))
            print(f"EXP_ROBUST_002 corner_{k}: status {status}, {time.monotonic() - started:.0f} s wall, truth "
                  f"({tx:.2f}, {ty:.2f}), map->base err {loc:.2f} m, GLIM odometry err {glim:.2f} m, "
                  f"observability min {obs[0]:.1f} mean {obs[1]:.1f}", flush=True)
            prev = (mx, my)
        for k, status, loc in results:
            self.assertEqual(status, GoalStatus.STATUS_SUCCEEDED, f"corner_{k}")
            self.assertLessEqual(loc, MAX_LOC_ERROR_M, f"corner_{k}")


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        for info in proc_info:
            if info.process_name.startswith("collision_monitor") and info.returncode == -11:
                continue
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
