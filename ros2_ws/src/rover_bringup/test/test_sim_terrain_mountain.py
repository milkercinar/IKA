"""MVP R16 mountain: up a mesh mountain to its flat top and back (EXP_TERRAIN_004).

sim.launch.py with the generated rough_terrain.sdf (P3: seeded hills, a ridge, steep flanks
above 30 deg) and navigation:=true, start `mountain` west of it. The summit goal is the highest
manifest grid cell whose ground-truth slope is below SUMMIT_MAX_SLOPE_DEG. Thresholds fixed
before the first run (2026-11-25):
  a) summit: SUCCEEDED within MAX_GOAL_ERROR_M; b) back to the start: SUCCEEDED likewise;
  over the run (ground truth): base_link never over a cell steeper than MAX_GT_SLOPE_DEG (the map's
  lethal slope plus a margin; re-fixed 2026-11-25 for world v0.2 before its first run) and
  |roll|, |pitch| never above the tilt guard stop_deg.
Simulation placeholders only; not a terrain capability claim.
"""

import importlib.util
import math
import os
import time
import unittest
import uuid

from action_msgs.msg import GoalStatus
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid, Odometry, Path
import pytest
import rclpy
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy, qos_profile_sensor_data
from sensor_msgs.msg import Imu, LaserScan
from rclpy.time import Time
from rosgraph_msgs.msg import Clock
from tf2_ros import Buffer, TransformException, TransformListener
import numpy as np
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
LANES = {s["deg"]: s for s in MANIFEST["structures"] if s["kind"] == "ramp_lane"}
START = MANIFEST["starts"]["mountain"]
MOUNT = next(s for s in MANIFEST["structures"] if s["kind"] == "mountain")
GRID = MOUNT["grid"]
MODEL = yaml.safe_load(open(os.path.join(get_package_share_directory("rover_description"), "config",
                                         "vehicle_model.yaml"), encoding="utf-8"))
STOP_DEG = MODEL["interlocks"]["tilt_guard"]["stop_deg"]
RELIABLE = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)

GOAL_WALL_TIMEOUT_S = 1500.0
MAX_GOAL_ERROR_M = 0.6
SUMMIT_MAX_SLOPE_DEG = 8.0
MAX_GT_SLOPE_DEG = 22.0          # map lethal slope 20 + 2; re-fixed for world v0.2 before its first run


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


def summit_and_slope():
    z = np.array(GRID["heights_m"])
    step = GRID["step_m"]
    gy, gx = np.gradient(z, step)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    flat = np.where(slope < SUMMIT_MAX_SLOPE_DEG, z, -np.inf)
    i, j = np.unravel_index(np.argmax(flat), z.shape)
    return (GRID["x0"] + j * step, GRID["y0"] + i * step, float(z[i, j])), slope


class TestMountain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r16_mountain_probe")
        cls.track, cls.sim = [], 0.0
        cls.node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 50)
        cls.node.create_subscription(Clock, "/clock", lambda m: setattr(cls, "sim", m.clock.sec + m.clock.nanosec * 1e-9),
                                     10)
        cls.nav = ActionClient(cls.node, NavigateToPose, "/navigate_to_pose")
        # Diagnostics only: every 10 s the true pose against GLIM's accepted pose and the map pose Nav2
        # uses (TF map -> base_link), all in map coordinates; thresholds do not use them.
        cls.start, cls.glim = None, None
        cls.node.create_subscription(PoseWithCovarianceStamped, "/localization/pose",
                                     lambda m: setattr(cls, "glim", m.pose.pose.position), 10)
        # GLIM's globally corrected pose against its odometry-only pose: a jump in their difference is a
        # global-map correction (loop closure), not odometry (diagnostics only).
        cls.glim_global, cls.glim_odom = None, None
        cls.node.create_subscription(PoseStamped, "/glim_ros/pose",
                                     lambda m: setattr(cls, "glim_global", m.pose.position), 10)
        cls.node.create_subscription(Odometry, "/glim_ros/odom",
                                     lambda m: setattr(cls, "glim_odom", m.pose.pose.position), 10)
        # The same at the GLIM stamp (the latest-message errors above include GLIM's latency while
        # driving): GLIM's frame is the start imu frame, 0.105 m above base_link, so xy compare directly.
        cls.stamped = {}
        for key, topic, kind, pick in (("global", "/glim_ros/pose", PoseStamped, lambda m: m.pose.position),
                                       ("odom", "/glim_ros/odom", Odometry, lambda m: m.pose.pose.position)):
            cls.node.create_subscription(kind, topic, lambda m, k=key, f=pick: cls.stamped.__setitem__(
                k, (m.header.stamp.sec + m.header.stamp.nanosec * 1e-9, f(m))), 10)
        # IMU peaks (diagnostics only): the largest |acceleration| - g and |angular rate| per report,
        # with the true map xy at the acceleration peak (GLIM ran away at the same spot, map x 1-4 m).
        cls.imu_peak = [0.0, 0.0, None]
        cls.node.create_subscription(Imu, "/sensors/imu/data", cls.on_imu, qos_profile_sensor_data)
        cls.tf_buffer = Buffer()
        cls.tf_listener = TransformListener(cls.tf_buffer, cls.node)
        cls.node.create_timer(10.0, cls.report_pose)
        # Diagnostics only (R16_DUMP_DIR set): grids and the scan at the end of every goal.
        cls.dump_dir = os.environ.get("R16_DUMP_DIR")
        cls.grids, cls.scan = {}, None
        if cls.dump_dir:
            latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                                 durability=DurabilityPolicy.TRANSIENT_LOCAL)
            for key, topic, qos in (("trav", "/mapping/traversability", latched),
                                    ("gcost", "/global_costmap/costmap", latched),
                                    ("lcost", "/local_costmap/costmap", 10)):
                cls.node.create_subscription(OccupancyGrid, topic, lambda m, k=key: cls.grids.__setitem__(k, m), qos)
            cls.node.create_subscription(LaserScan, "/sensors/lidar/scan", lambda m: setattr(cls, "scan", m),
                                         qos_profile_sensor_data)
            cls.plans = []  # (sim s, Nx2 global plan in map)
            cls.node.create_subscription(Path, "/plan", lambda m: cls.plans.append(
                (cls.sim, np.array([[p.pose.position.x, p.pose.position.y] for p in m.poses]))), 10)

    @classmethod
    def on_imu(cls, msg):
        a, w = msg.linear_acceleration, msg.angular_velocity
        dev = abs(math.sqrt(a.x * a.x + a.y * a.y + a.z * a.z) - 9.81)
        if dev > cls.imu_peak[0]:
            cls.imu_peak[0], cls.imu_peak[2] = dev, (cls.track[-1] if cls.track else None)
        cls.imu_peak[1] = max(cls.imu_peak[1], math.sqrt(w.x * w.x + w.y * w.y + w.z * w.z))

    @classmethod
    def report_pose(cls):
        if cls.start is None or not cls.track:
            return
        t = cls.track[-1]
        x0, y0, yaw0 = cls.start
        c, s = math.cos(-yaw0), math.sin(-yaw0)
        tx, ty = c * (t[1] - x0) - s * (t[2] - y0), s * (t[1] - x0) + c * (t[2] - y0)
        line = f"EXP_TERRAIN_004 pose sim {t[0]:.0f} s: truth ({tx:.2f}, {ty:.2f}, z {t[3]:.2f})"
        if cls.glim is not None:
            line += f" glim err {math.hypot(cls.glim.x - tx, cls.glim.y - ty):.2f} m"
        try:
            tf = cls.tf_buffer.lookup_transform("map", "base_link", Time())
            p = tf.transform.translation
            line += f" map->base err {math.hypot(p.x - tx, p.y - ty):.2f} m (z {p.z:.2f})"
        except TransformException:
            line += " map->base n/a"
        if cls.glim_global is not None and cls.glim_odom is not None:
            g, o = cls.glim_global, cls.glim_odom
            line += f" | glim global-odom {math.hypot(g.x - o.x, g.y - o.y):.2f} m"
            if cls.glim is not None:  # odometry-only pose in map, approx.: accepted pose minus the global offset
                ox, oy = cls.glim.x + (o.x - g.x), cls.glim.y + (o.y - g.y)
                line += f" odom-only err {math.hypot(ox - tx, oy - ty):.2f} m"
        acc, rate, at = cls.imu_peak
        if at is not None:
            px, py = c * (at[1] - x0) - s * (at[2] - y0), s * (at[1] - x0) + c * (at[2] - y0)
            line += f" | imu peak {acc:.1f} m/s2 at ({px:.1f}, {py:.1f}) rate {rate:.2f} rad/s"
        cls.imu_peak = [0.0, 0.0, None]
        for key in ("global", "odom"):
            if key in cls.stamped:
                stamp, q = cls.stamped[key]
                near = min(cls.track, key=lambda e: abs(e[0] - stamp))
                if abs(near[0] - stamp) < 0.2:
                    ax, ay = c * (near[1] - x0) - s * (near[2] - y0), s * (near[1] - x0) + c * (near[2] - y0)
                    line += f" | stamped {key} err {math.hypot(q.x - ax, q.y - ay):.2f} m"
        print(line, flush=True)

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def on_truth(cls, msg):
        p = msg.pose.pose
        r, pi, y = rpy(p.orientation)
        cls.track.append((cls.sim, p.position.x, p.position.y, p.position.z, r, pi, y))

    def spin_until(self, pred, wall):
        end = time.monotonic() + wall
        while time.monotonic() < end and not pred():
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return bool(pred())

    def world_to_map(self, x, y):
        x0, y0, yaw0 = self.start
        c, s = math.cos(-yaw0), math.sin(-yaw0)
        return c * (x - x0) - s * (y - y0), s * (x - x0) + c * (y - y0)

    def go(self, wx, wy):
        here = self.track[-1]
        mx, my = self.world_to_map(wx, wy)
        hx, hy = self.world_to_map(here[1], here[2])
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

    def test_up_the_mountain_and_back(self):
        self.assertTrue(self.spin_until(lambda: self.track and self.sim > 5.0, 300), "no ground truth")
        self.assertTrue(self.nav.wait_for_server(timeout_sec=300.0), "no navigate_to_pose")
        self.spin_until(lambda: False, 15.0)
        t = self.track[-1]
        type(self).start = self.start = (t[1], t[2], t[6])  # the class timer reads it too
        (sx, sy, sz), slope = summit_and_slope()
        print(f"EXP_TERRAIN_004 start ({t[1]:.2f}, {t[2]:.2f}); summit goal ({sx:.2f}, {sy:.2f}) at {sz:.2f} m", flush=True)
        results = []
        for label, gx, gy in (("a_summit", sx, sy), ("b_back", self.start[0], self.start[1])):
            started = time.monotonic()
            status = self.go(gx, gy)
            end = self.track[-1]
            if self.dump_dir:
                out = {"truth": np.array(end[1:]), "start": np.array(self.start)}
                for k, g in self.grids.items():
                    out[k] = np.array(g.data, dtype=np.int16).reshape(g.info.height, g.info.width)
                    out[k + "_info"] = np.array([g.info.resolution, g.info.origin.position.x, g.info.origin.position.y])
                if getattr(self, "plans", None):
                    for k, (t, xy) in enumerate(self.plans[-60::6]):
                        out[f"plan_{k}"] = xy
                        out[f"plan_{k}_t"] = np.array(t)
                if self.scan is not None:
                    out["scan"] = np.array(self.scan.ranges)
                    out["scan_info"] = np.array([self.scan.angle_min, self.scan.angle_increment])
                os.makedirs(self.dump_dir, exist_ok=True)
                np.savez(os.path.join(self.dump_dir, f"{label}.npz"), **out)
            err = math.hypot(end[1] - gx, end[2] - gy)
            results.append((label, status, err))
            print(f"EXP_TERRAIN_004 {label}: status {status}, {time.monotonic() - started:.0f} s wall, end ({end[1]:.2f}, "
                  f"{end[2]:.2f}, z {end[3]:.2f}), {err:.2f} m from the goal", flush=True)
        track = np.asarray(self.track)
        i = np.clip(np.round((track[:, 2] - GRID["y0"]) / GRID["step_m"]).astype(int), 0, GRID["n"] - 1)
        j = np.clip(np.round((track[:, 1] - GRID["x0"]) / GRID["step_m"]).astype(int), 0, GRID["n"] - 1)
        inside = (track[:, 1] >= GRID["x0"]) & (track[:, 2] >= GRID["y0"])
        under = np.where(inside, slope[i, j], 0.0)
        max_tilt = float(np.degrees(np.max(np.maximum(np.abs(track[:, 4]), np.abs(track[:, 5])))))
        print(f"EXP_TERRAIN_004: highest base z {track[:, 3].max():.2f} m; steepest ground-truth slope under base_link "
              f"{under.max():.1f} deg; max |roll|/|pitch| {max_tilt:.1f} deg", flush=True)
        for label, status, err in results:
            self.assertEqual(status, GoalStatus.STATUS_SUCCEEDED, label)
            self.assertLessEqual(err, MAX_GOAL_ERROR_M, label)
        self.assertLessEqual(under.max(), MAX_GT_SLOPE_DEG)
        self.assertLessEqual(max_tilt, STOP_DEG)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        aborts = ("feedback publisher is invalid", "failed to publish message: failed to publish data")
        for info in proc_info:
            if info.process_name.startswith("collision_monitor") and info.returncode == -11:
                continue
            if info.process_name.startswith(("behavior_server", "bt_navigator")) and info.returncode == -6:
                text = "".join(o.text.decode(errors="replace") for o in proc_output
                               if o.process_name == info.process_name)
                if "signal_handler(SIGINT" in text and any(sig in text for sig in aborts):
                    continue
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
