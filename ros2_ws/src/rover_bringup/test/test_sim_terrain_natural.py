"""Natural terrain (2026-12-12): up and across a rugged heightfield with stones and trees, and back (EXP_TERRAIN_NAT_*).

Oğuzhan 2026-12-12: a real mountain has no flat ramp; everything goes up and down, with stones and other rises.
sim.launch.py with the generated natural_terrain.sdf (hills, mountain, rocky, gullies), natural_terrain_2.sdf
(forest, scree, saddle; 2026-12-13) or natural_terrain_3.sdf (ridge, basin, benches; 2026-12-13) and
navigation:=true, started on the terrain named by IKA_NAT_TERRAIN (default hills) at its manifest start. The goals
come from the manifest: `summit` (the highest gentle cell reachable on the ground truth over cells of slope <= 22 deg
that keep 1 m from stones, boulders and trees) and `traverse` (the far-east gentle reachable cell), then back to the
start.
Thresholds (fixed before the first run, 2026-12-12; the same as the R16 mountain test with today's map):
  a) every goal SUCCEEDED and the end within MAX_GOAL_ERROR_M of it (ground truth);
  b) over the run, |roll| and |pitch| never above the tilt guard stop_deg;
  c) base_link never over ground whose 1 m-scale truth slope exceeds MAX_GT_SLOPE_DEG (map lethal 27 + 2).
Diagnostics only: wall time, driven length, climb, localization error per goal, closest approach to stones,
boulders and trees, tilt episodes >= 24 deg with their pose, slope and nearest stone (2026-12-16). Simulation
placeholders only; not a terrain capability claim.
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
from nav_msgs.msg import OccupancyGrid, Odometry
from sensor_msgs.msg import Imu
import numpy as np
import pytest
import rclpy
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy, qos_profile_sensor_data
from rclpy.time import Time
from rosgraph_msgs.msg import Clock
from scipy.ndimage import gaussian_filter, map_coordinates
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
NAME = os.environ.get("IKA_NAT_TERRAIN", "hills")
# natural_terrain.sdf (hills, mountain, rocky, gullies), natural_terrain_2.sdf (forest, scree, saddle) or
# natural_terrain_3.sdf (ridge, basin, benches; both 2026-12-13)
for _manifest in ("natural_terrain_manifest.yaml", "natural_terrain_2_manifest.yaml",
                  "natural_terrain_3_manifest.yaml"):
    MANIFEST = yaml.safe_load(open(os.path.join(SIM_SHARE, "config", _manifest), encoding="utf-8"))
    TERRAIN = next((t for t in MANIFEST["terrains"] if t["name"] == NAME), None)
    if TERRAIN is not None:
        break
WORLD = MANIFEST.get("world", "natural_terrain.sdf")
START = TERRAIN["start"]   # world x, y, ground z, yaw
GRID = np.load(os.path.join(SIM_SHARE, "config", TERRAIN["grid_file"]))
MODEL = yaml.safe_load(open(os.path.join(get_package_share_directory("rover_description"), "config",
                                         "vehicle_model.yaml"), encoding="utf-8"))
STOP_DEG = MODEL["interlocks"]["tilt_guard"]["stop_deg"]

GOAL_WALL_TIMEOUT_S = 1800.0
MAX_GOAL_ERROR_M = 0.6
MAX_GT_SLOPE_DEG = 29.0          # map lethal slope 27 (25 deg design + 2) + 2, as the R16 mountain test
TAG = f"NATURAL[{NAME}]"


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")),
        launch_arguments={"headless": "false" if os.environ.get("IKA_SIM_GUI") else "true", "navigation": "true",
                          "world": os.path.join(SIM_SHARE, "worlds", WORLD),
                          "x": str(START[0]), "y": str(START[1]), "z": str(START[2]),
                          "yaw": str(START[3])}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


def rpy(q):
    roll = math.atan2(2 * (q.w * q.x + q.y * q.z), 1 - 2 * (q.x * q.x + q.y * q.y))
    pitch = math.asin(max(-1.0, min(1.0, 2 * (q.w * q.y - q.z * q.x))))
    yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
    return roll, pitch, yaw


def truth_slope():
    """1 m-scale ground-truth slope (deg) of the terrain grid, as the generator's goal search."""
    step = float(GRID["step"])
    smooth = MANIFEST["truth"]["slope_smooth_m"]
    gy, gx = np.gradient(gaussian_filter(GRID["heights"].astype(float), smooth / step), step)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


TILT_REPORT_DEG = 24.0           # diagnostics only: tilt episodes at or above this are printed (stop_deg is the bar)


def tilt_episodes(track, heights, step, x0, y0, smooth_cells, stones, report_deg=TILT_REPORT_DEG, gap_s=1.0,
                  max_items=8):
    """Episodes of max(|roll|, |pitch|) >= report_deg in the ground-truth track (rows: sim s, x, y, z, roll, pitch,
    yaw), merged when less than gap_s apart. For each, at its peak: pose, truth slope under base_link, the angle
    between the heading and the uphill direction (0 = straight up, 90 = across, 180 = straight down) and the
    closest stone (edge distance, height). Diagnostics only (EXP_TERRAIN_NAT_026 follow-up: the 5 s pose lines
    placed the stops only to 1-2 m)."""
    track = np.asarray(track, dtype=float)
    if track.size == 0:
        return []
    tilt = np.degrees(np.maximum(np.abs(track[:, 4]), np.abs(track[:, 5])))
    idx = np.flatnonzero(tilt >= report_deg)
    if idx.size == 0:
        return []
    groups, cur = [], [idx[0]]
    for k in idx[1:]:
        if track[k, 0] - track[cur[-1], 0] < gap_s:
            cur.append(k)
        else:
            groups.append(cur)
            cur = [k]
    groups.append(cur)
    gy, gx = np.gradient(gaussian_filter(np.asarray(heights, dtype=float), smooth_cells), step)
    out = []
    for g in groups:
        k = g[int(np.argmax(tilt[g]))]
        t, x, y, z, roll, pitch, yaw = track[k]
        ij = [[(y - y0) / step], [(x - x0) / step]]
        sx = float(map_coordinates(gx, ij, order=1, mode="nearest")[0])
        sy = float(map_coordinates(gy, ij, order=1, mode="nearest")[0])
        slope = math.degrees(math.atan(math.hypot(sx, sy)))
        rel = abs((math.degrees(yaw - math.atan2(sy, sx)) + 180.0) % 360.0 - 180.0) if slope > 0.5 else float("nan")
        stone = "none"
        if stones:
            xy = np.array([r["xy"] for r in stones], dtype=float)
            d = np.hypot(xy[:, 0] - x, xy[:, 1] - y) - np.array([r["radius_m"] for r in stones], dtype=float)
            j = int(np.argmin(d))
            stone = f"{d[j]:.2f} m (h {stones[j].get('height_m', float('nan')):.2f})"
        out.append({"t": float(t), "dur": float(track[g[-1], 0] - track[g[0], 0]), "tilt": float(tilt[k]),
                    "roll": math.degrees(roll), "pitch": math.degrees(pitch), "x": float(x), "y": float(y),
                    "z": float(z), "slope": slope, "heading_vs_uphill": rel, "stone": stone})
    out.sort(key=lambda e: -e["tilt"])
    return out[:max_items]


class TestNatural(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("natural_terrain_probe")
        cls.track, cls.sim = [], 0.0
        cls.node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 50)
        cls.node.create_subscription(Clock, "/clock", lambda m: setattr(cls, "sim", m.clock.sec + m.clock.nanosec * 1e-9),
                                     10)
        cls.nav = ActionClient(cls.node, NavigateToPose, "/navigate_to_pose")
        cls.start, cls.glim = None, None
        cls.node.create_subscription(PoseWithCovarianceStamped, "/localization/pose",
                                     lambda m: setattr(cls, "glim", m.pose.pose.position), 10)
        # Diagnostics only (localization jumps on natural terrain, EXP_TERRAIN_NAT_001/002): GLIM's global pose against
        # its odometry-only pose (a jump in their difference is a global-map correction) and IMU peaks per report.
        cls.glim_global, cls.glim_odom = None, None
        cls.node.create_subscription(PoseStamped, "/glim_ros/pose", lambda m: setattr(cls, "glim_global", m.pose.position), 10)
        cls.node.create_subscription(Odometry, "/glim_ros/odom", lambda m: setattr(cls, "glim_odom", m.pose.pose.position), 10)
        cls.imu_peak = [0.0, 0.0]
        cls.node.create_subscription(Imu, "/sensors/imu/data", cls.on_imu, qos_profile_sensor_data)
        cls.tf_buffer = Buffer()
        cls.tf_listener = TransformListener(cls.tf_buffer, cls.node)
        cls.node.create_timer(5.0, cls.report_pose)
        cls.dump_dir = os.environ.get("R16_DUMP_DIR")   # diagnostics only: grids at the end of every goal
        cls.grids = {}
        if cls.dump_dir:
            latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                                 durability=DurabilityPolicy.TRANSIENT_LOCAL)
            for key, topic, qos in (("trav", "/mapping/traversability", latched),
                                    ("gcost", "/global_costmap/costmap", latched),
                                    ("lcost", "/local_costmap/costmap", 10)):
                cls.node.create_subscription(OccupancyGrid, topic, lambda m, k=key: cls.grids.__setitem__(k, m), qos)

    @classmethod
    def on_imu(cls, msg):
        a, w = msg.linear_acceleration, msg.angular_velocity
        cls.imu_peak[0] = max(cls.imu_peak[0], abs(math.sqrt(a.x * a.x + a.y * a.y + a.z * a.z) - 9.81))
        cls.imu_peak[1] = max(cls.imu_peak[1], math.sqrt(w.x * w.x + w.y * w.y + w.z * w.z))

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
    def map_error(cls):
        """(GLIM pose error, map->base_link error) against the truth, in map metres; None if unavailable."""
        t = cls.track[-1]
        tx, ty = cls.to_map(t[1], t[2])
        glim = math.hypot(cls.glim.x - tx, cls.glim.y - ty) if cls.glim is not None else None
        try:
            p = cls.tf_buffer.lookup_transform("map", "base_link", Time()).transform.translation
            tf = math.hypot(p.x - tx, p.y - ty)
        except TransformException:
            tf = None
        return glim, tf

    @classmethod
    def report_pose(cls):
        if cls.start is None or not cls.track:
            return
        t = cls.track[-1]
        glim, tf = cls.map_error()
        fmt = lambda v: "n/a" if v is None else f"{v:.2f} m"  # noqa: E731
        print(f"{TAG} pose sim {t[0]:.0f} s: truth ({t[1]:.2f}, {t[2]:.2f}, z {t[3]:.2f}) roll {math.degrees(t[4]):.1f} "
              f"pitch {math.degrees(t[5]):.1f} | glim err {fmt(glim)} map->base err {fmt(tf)}"
              + (f" | glim global-odom {math.hypot(cls.glim_global.x - cls.glim_odom.x, cls.glim_global.y - cls.glim_odom.y):.2f} m"
                 if cls.glim_global is not None and cls.glim_odom is not None else "")
              + f" | imu peak {cls.imu_peak[0]:.1f} m/s2 {cls.imu_peak[1]:.2f} rad/s", flush=True)
        cls.imu_peak = [0.0, 0.0]

    def spin_until(self, pred, wall):
        end = time.monotonic() + wall
        while time.monotonic() < end and not pred():
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return bool(pred())

    def go(self, wx, wy):
        here = self.track[-1]
        mx, my = self.to_map(wx, wy)
        hx, hy = self.to_map(here[1], here[2])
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

    def dump(self, label, end):
        if not self.dump_dir:
            return
        out = {"truth": np.array(end[1:]), "start": np.array(self.start)}
        for k, g in self.grids.items():
            out[k] = np.array(g.data, dtype=np.int16).reshape(g.info.height, g.info.width)
            out[k + "_info"] = np.array([g.info.resolution, g.info.origin.position.x, g.info.origin.position.y])
        out["track"] = np.asarray(self.track)
        os.makedirs(self.dump_dir, exist_ok=True)
        np.savez(os.path.join(self.dump_dir, f"{NAME}_{label}.npz"), **out)

    def test_natural_terrain_goals(self):
        self.assertTrue(self.spin_until(lambda: self.track and self.sim > 5.0, 300), "no ground truth")
        self.assertTrue(self.nav.wait_for_server(timeout_sec=300.0), "no navigate_to_pose")
        self.spin_until(lambda: False, 15.0)
        t = self.track[-1]
        type(self).start = (t[1], t[2], t[6])
        goals = {g["name"]: g for g in TERRAIN["goals"]}
        plan = [("a_summit", *goals["summit"]["xy"]), ("b_traverse", *goals["traverse"]["xy"]),
                ("c_back", self.start[0], self.start[1])]
        print(f"{TAG} start truth ({t[1]:.2f}, {t[2]:.2f}, z {t[3]:.2f}); goals "
              + "; ".join(f"{g['name']} {g['xy']} z {g['z_m']} route {g['route_m']} m" for g in TERRAIN["goals"]),
              flush=True)
        results = []
        for label, gx, gy in plan:
            started, n0 = time.monotonic(), len(self.track)
            status = self.go(gx, gy)
            end = self.track[-1]
            seg = np.asarray(self.track[n0:]) if len(self.track) > n0 else np.asarray([end])
            driven = float(np.sum(np.hypot(np.diff(seg[:, 1]), np.diff(seg[:, 2]))))
            climb = float(np.sum(np.clip(np.diff(seg[:, 3]), 0, None)))
            glim, tf = self.map_error()
            err = math.hypot(end[1] - gx, end[2] - gy)
            results.append((label, status, err))
            self.dump(label, end)
            print(f"{TAG} {label}: status {status}, {time.monotonic() - started:.0f} s wall, end ({end[1]:.2f}, "
                  f"{end[2]:.2f}, z {end[3]:.2f}), {err:.2f} m from the goal; driven {driven:.1f} m, climb {climb:.1f} m; "
                  f"glim err {glim if glim is None else round(glim, 2)} map->base err {tf if tf is None else round(tf, 2)}",
                  flush=True)
        track = np.asarray(self.track)
        slope = truth_slope()
        step = float(GRID["step"])
        ij = [(track[:, 2] - float(GRID["y0"])) / step, (track[:, 1] - float(GRID["x0"])) / step]
        under = map_coordinates(slope, ij, order=1, mode="constant", cval=0.0)
        max_tilt = float(np.degrees(np.max(np.maximum(np.abs(track[:, 4]), np.abs(track[:, 5])))))
        worst = int(np.argmax(under))
        near = []
        for kind, items in (("stone", [r for r in TERRAIN["rocks"] if r["kind"] == "stone"]),
                            ("boulder", [r for r in TERRAIN["rocks"] if r["kind"] == "boulder"]),
                            ("tree", [{"xy": tr["xy"], "radius_m": tr["trunk_radius_m"]} for tr in TERRAIN["trees"]])):
            if items:
                xy = np.array([r["xy"] for r in items])
                rad = np.array([r["radius_m"] for r in items])
                sub = track[::10]   # 50 Hz truth: every 0.2 s is enough and keeps the array small
                d = np.hypot(sub[:, None, 1] - xy[None, :, 0], sub[:, None, 2] - xy[None, :, 1]) - rad[None, :]
                near.append(f"{kind} {d.min():.2f} m")
        print(f"{TAG}: highest base z {track[:, 3].max():.2f} m; steepest truth slope under base_link {under.max():.1f} deg "
              f"at ({track[worst, 1]:.1f}, {track[worst, 2]:.1f}); max |roll|/|pitch| {max_tilt:.1f} deg (stop {STOP_DEG}); "
              f"closest base_link-to-edge: {', '.join(near)}", flush=True)
        for e in tilt_episodes(track, GRID["heights"], step, float(GRID["x0"]), float(GRID["y0"]),
                               MANIFEST["truth"]["slope_smooth_m"] / step,
                               [r for r in TERRAIN["rocks"] if r["kind"] == "stone"]):
            print(f"{TAG} tilt sim {e['t']:.1f} s ({e['dur']:.1f} s >= {TILT_REPORT_DEG:.0f}): peak {e['tilt']:.1f} deg "
                  f"(roll {e['roll']:.1f}, pitch {e['pitch']:.1f}) at ({e['x']:.2f}, {e['y']:.2f}, z {e['z']:.2f}); "
                  f"truth slope {e['slope']:.1f} deg, heading vs uphill {e['heading_vs_uphill']:.0f} deg; "
                  f"closest stone edge {e['stone']}", flush=True)
        for label, status, err in results:
            self.assertEqual(status, GoalStatus.STATUS_SUCCEEDED, label)
            self.assertLessEqual(err, MAX_GOAL_ERROR_M, label)
        self.assertLessEqual(max_tilt, STOP_DEG)
        self.assertLessEqual(float(under.max()), MAX_GT_SLOPE_DEG)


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
