"""Diagnostic probe for the start lock (EXP_NAV_037, 2026-12-09; not an acceptance test).

Same stack, world and start as test_sim_terrain_negative. The rover stands 15 s, then gets the pit test's first
goal (a_beyond_pit). For PROBE_S seconds after the goal the probe stores, once per second, the cells within
PROBE_HALF_M of the start of /mapping/traversability and /mapping/map, the ground-truth pose and the localisation
pose, then cancels the goal. Output: $START_PROBE_DIR/probe_<stamp>.npz. The test passes when the data were taken;
"moved" (truth >= 1 m from the start at the end) is printed, not asserted.
"""

import math
import os
import time
import unittest
import uuid

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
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
from rosgraph_msgs.msg import Clock
import yaml

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

SIM_SHARE = get_package_share_directory("rover_simulation")
MANIFEST = yaml.safe_load(open(os.path.join(SIM_SHARE, "config", "rough_terrain_manifest.yaml"), encoding="utf-8"))
START = MANIFEST["starts"]["plateau_top"]
GOAL_WORLD = (-27.0, 5.0)        # a_beyond_pit
PROBE_S = 60.0
PROBE_HALF_M = 2.0
OUT = os.environ.get("START_PROBE_DIR", os.path.expanduser("~/.ros/start_probe"))
if os.environ.get("START_PROBE_LAYERS") == "1":
    # map_projection's own layer dump (step, shadow, obstacle band, ...) per publish, one directory per run.
    LAYERS = os.path.join(OUT, "layers_" + time.strftime("%H%M%S"))
    os.makedirs(LAYERS, exist_ok=True)
    os.environ["MAP_PROJECTION_DEBUG_DIR"] = LAYERS


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")),
        launch_arguments={"headless": "true", "navigation": "true",
                          "world": os.path.join(SIM_SHARE, "worlds", "rough_terrain.sdf"),
                          "x": str(START[0]), "y": str(START[1]), "z": str(START[2]),
                          "yaw": str(START[3])}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


def yaw_of(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class TestStartProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("start_lock_probe")
        cls.truth, cls.sim, cls.map_pose = None, 0.0, None
        cls.grids = {}
        cls.node.create_subscription(Odometry, "/sim/ground_truth/odometry", lambda m: setattr(cls, "truth", m), 50)
        cls.node.create_subscription(Clock, "/clock", lambda m: setattr(cls, "sim", m.clock.sec + m.clock.nanosec * 1e-9),
                                     10)
        cls.node.create_subscription(PoseWithCovarianceStamped, "/localization/pose",
                                     lambda m: setattr(cls, "map_pose", m.pose.pose), 10)
        latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        for key, topic in (("trav", "/mapping/traversability"), ("occ", "/mapping/map")):
            cls.node.create_subscription(OccupancyGrid, topic, lambda m, k=key: cls.grids.__setitem__(k, m), latched)
        cls.nav = ActionClient(cls.node, NavigateToPose, "/navigate_to_pose")

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    def spin_until(self, pred, wall):
        end = time.monotonic() + wall
        while time.monotonic() < end and not pred():
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return bool(pred())

    def crop(self, grid):
        res, ox, oy = grid.info.resolution, grid.info.origin.position.x, grid.info.origin.position.y
        a = np.array(grid.data, dtype=np.int16).reshape(grid.info.height, grid.info.width)
        n = int(round(PROBE_HALF_M / res))
        i0, j0 = int((0.0 - oy) / res), int((0.0 - ox) / res)   # map origin = start pose
        return a[i0 - n:i0 + n, j0 - n:j0 + n].copy(), np.array([res, ox + (j0 - n) * res, oy + (i0 - n) * res])

    def snapshot(self, rows, t0):
        p = self.truth.pose.pose
        q = self.map_pose
        row = {"t": self.sim - t0, "truth": [p.position.x, p.position.y, p.position.z, yaw_of(p.orientation)],
               "pose": [q.position.x, q.position.y, yaw_of(q.orientation)] if q is not None else [np.nan] * 3}
        for k in ("trav", "occ"):
            if k in self.grids:
                row[k], row[k + "_info"] = self.crop(self.grids[k])
        rows.append(row)

    def test_probe(self):
        self.assertTrue(self.spin_until(lambda: self.truth is not None and self.sim > 5.0, 300), "no ground truth")
        self.assertTrue(self.nav.wait_for_server(timeout_sec=300.0), "no navigate_to_pose")
        rows, t0 = [], self.sim
        for _ in range(15):
            self.spin_until(lambda: False, 1.0)
            self.snapshot(rows, t0)
        start = self.truth.pose.pose
        x0, y0, yaw0 = start.position.x, start.position.y, yaw_of(start.orientation)
        c, s = math.cos(-yaw0), math.sin(-yaw0)
        mx = c * (GOAL_WORLD[0] - x0) - s * (GOAL_WORLD[1] - y0)
        my = s * (GOAL_WORLD[0] - x0) + c * (GOAL_WORLD[1] - y0)
        goal = NavigateToPose.Goal()
        goal.pose = PoseStamped()
        goal.pose.header.frame_id = "map"
        goal.pose.pose.position.x, goal.pose.pose.position.y = mx, my
        yaw = math.atan2(my, mx)
        goal.pose.pose.orientation.z, goal.pose.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
        sent = self.nav.send_goal_async(goal)
        self.spin_until(sent.done, 30.0)
        handle = sent.result()
        for _ in range(int(PROBE_S)):
            self.spin_until(lambda: False, 1.0)
            self.snapshot(rows, t0)
        if handle is not None and handle.accepted:
            handle.cancel_goal_async()
            self.spin_until(lambda: False, 3.0)
        end = self.truth.pose.pose
        moved = math.hypot(end.position.x - x0, end.position.y - y0)
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, f"probe_{time.strftime('%H%M%S')}.npz")
        np.savez_compressed(path, rows=np.array(rows, dtype=object), start=np.array([x0, y0, yaw0]))
        print(f"START_PROBE moved {moved:.2f} m in {PROBE_S:.0f} s; {len(rows)} snapshots -> {path}", flush=True)
        self.assertGreater(len(rows), 30)
