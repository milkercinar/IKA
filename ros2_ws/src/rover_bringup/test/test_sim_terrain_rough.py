"""MVP R18.3 Z1 + Z2: across rough soil and gravel and back (EXP_ROBUST_003).

sim.launch.py with the generated rough_terrain.sdf (v0.6), navigation:=true, start `rough_field`
3 m west of a 6 m wide lane: 12 m micro-relief soil (seeded waves, 8.5 cm peak to peak, <= 7.7 deg),
a 2 m gap, then 10 m of gravel (720 static stones, 2-6 cm), localization features around. Thresholds
fixed before the first run (2026-11-30):
  a) to the lane end and b) back to the start: SUCCEEDED, within MAX_GOAL_ERROR_M of the goal (truth);
  at the lane end, at most MAX_FALSE_LETHAL_SHARE of the observed /mapping/traversability cells inside
  each patch (shrunk by its edge taper + one cell) are lethal (100): neither patch holds an obstacle
  or a lethal slope (ground truth: bumps <= 7.7 deg, stones <= 6 cm < the 0.15 m obstacle band).
Simulation placeholders only; not a terrain capability or clearance claim.
"""

import importlib.util
import math
import os
import time
import unittest
import uuid

from action_msgs.msg import GoalStatus
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseStamped
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid, Odometry
import numpy as np
import pytest
import rclpy
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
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
START = MANIFEST["starts"]["rough_field"]
PATCHES = {s["id"]: s for s in MANIFEST["structures"] if s["kind"] in ("micro_relief", "gravel")}
GOAL = next(s for s in MANIFEST["structures"] if s["id"] == "rough_field_goal")["xy"]

GOAL_WALL_TIMEOUT_S = 900.0
MAX_GOAL_ERROR_M = 0.6
MAX_FALSE_LETHAL_SHARE = 0.05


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


def rpy(q):
    roll = math.atan2(2 * (q.w * q.x + q.y * q.z), 1 - 2 * (q.x * q.x + q.y * q.y))
    pitch = math.asin(max(-1.0, min(1.0, 2 * (q.w * q.y - q.z * q.x))))
    yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
    return roll, pitch, yaw


class TestRough(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r18_rough_probe")
        cls.track, cls.sim, cls.trav, cls.loc_err = [], 0.0, None, []
        cls.node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 50)
        cls.node.create_subscription(Clock, "/clock", lambda m: setattr(cls, "sim", m.clock.sec + m.clock.nanosec * 1e-9),
                                     10)
        latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        cls.node.create_subscription(OccupancyGrid, "/mapping/traversability", lambda m: setattr(cls, "trav", m), latched)
        cls.nav = ActionClient(cls.node, NavigateToPose, "/navigate_to_pose")
        cls.tf_buffer = Buffer()
        cls.tf_listener = TransformListener(cls.tf_buffer, cls.node)
        cls.start = None
        cls.node.create_timer(2.0, cls.sample_error)  # diagnostics: map pose against truth

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def on_truth(cls, msg):
        p = msg.pose.pose
        r, pi, y = rpy(p.orientation)
        cls.track.append((cls.sim, p.position.x, p.position.y, p.position.z, r, pi, y))

    @classmethod
    def to_map(cls, x, y):
        x0, y0, yaw0 = cls.start
        c, s = math.cos(-yaw0), math.sin(-yaw0)
        return c * (x - x0) - s * (y - y0), s * (x - x0) + c * (y - y0)

    @classmethod
    def sample_error(cls):
        if cls.start is None or not cls.track:
            return
        tx, ty = cls.to_map(cls.track[-1][1], cls.track[-1][2])
        try:
            p = cls.tf_buffer.lookup_transform("map", "base_link", Time()).transform.translation
            cls.loc_err.append(math.hypot(p.x - tx, p.y - ty))
        except TransformException:
            pass

    def spin_until(self, pred, wall):
        end = time.monotonic() + wall
        while time.monotonic() < end and not pred():
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return bool(pred())

    def go(self, wx, wy):
        mx, my = self.to_map(wx, wy)
        hx, hy = self.to_map(self.track[-1][1], self.track[-1][2])
        yaw = math.atan2(my - hy, mx - hx)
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

    def false_lethal(self):
        """Per patch: (lethal share, observed cells) inside the patch shrunk by its taper + one cell."""
        out = {}
        g = self.trav
        if g is None:
            return out
        data = np.array(g.data, dtype=np.int16).reshape(g.info.height, g.info.width)
        res, ox, oy = g.info.resolution, g.info.origin.position.x, g.info.origin.position.y
        cx = ox + (np.arange(g.info.width) + 0.5) * res
        cy = oy + (np.arange(g.info.height) + 0.5) * res
        mx, my = np.meshgrid(cx, cy)
        for pid, patch in PATCHES.items():
            xs = [p[0] for p in patch["polygon"]]
            ys = [p[1] for p in patch["polygon"]]
            margin = patch.get("edge_taper_m", 0.0) + res
            x0, y0 = self.to_map(min(xs) + margin, min(ys) + margin)
            x1, y1 = self.to_map(max(xs) - margin, max(ys) - margin)
            inside = (mx >= min(x0, x1)) & (mx <= max(x0, x1)) & (my >= min(y0, y1)) & (my <= max(y0, y1))
            seen = inside & (data >= 0)
            out[pid] = (float((data[seen] >= 100).mean()) if seen.any() else math.nan, int(seen.sum()))
        return out

    def test_across_rough_soil_and_gravel_and_back(self):
        self.assertTrue(self.spin_until(lambda: self.track and self.sim > 5.0, 300), "no ground truth")
        self.assertTrue(self.nav.wait_for_server(timeout_sec=300.0), "no navigate_to_pose")
        self.spin_until(lambda: False, 15.0)
        t = self.track[-1]
        type(self).start = (t[1], t[2], t[6])
        results, lethal = [], {}
        for label, gx, gy in (("a_lane_end", GOAL[0], GOAL[1]), ("b_back", t[1], t[2])):
            started = time.monotonic()
            status = self.go(gx, gy)
            end = self.track[-1]
            err = math.hypot(end[1] - gx, end[2] - gy)
            results.append((label, status, err))
            print(f"EXP_ROBUST_003 {label}: status {status}, {time.monotonic() - started:.0f} s wall, end ({end[1]:.2f}, "
                  f"{end[2]:.2f}, z {end[3]:.2f}), {err:.2f} m from the goal", flush=True)
            if label == "a_lane_end":
                self.spin_until(lambda: False, 3.0)
                lethal = self.false_lethal()
                print("EXP_ROBUST_003 false lethal: " + ", ".join(
                    f"{k} {v[0]:.3f} of {v[1]} cells" for k, v in lethal.items()), flush=True)
        track = np.asarray(self.track)
        max_tilt = float(np.degrees(np.max(np.maximum(np.abs(track[:, 4]), np.abs(track[:, 5])))))
        print(f"EXP_ROBUST_003: max map pose error {max(self.loc_err) if self.loc_err else math.nan:.2f} m; "
              f"max |roll|/|pitch| {max_tilt:.1f} deg", flush=True)
        for label, status, err in results:
            self.assertEqual(status, GoalStatus.STATUS_SUCCEEDED, label)
            self.assertLessEqual(err, MAX_GOAL_ERROR_M, label)
        self.assertEqual(set(lethal), set(PATCHES), "no traversability over the patches")
        for pid, (share, cells) in lethal.items():
            self.assertGreater(cells, 0, pid)
            self.assertLessEqual(share, MAX_FALSE_LETHAL_SHARE, pid)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        for info in proc_info:
            if info.process_name.startswith("collision_monitor") and info.returncode == -11:
                continue
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
