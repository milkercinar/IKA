"""Approach angles of the 2026-12-09 autonomy battery on the rough-terrain plateau (EXP_NAV_035 findings).

Same stack, world and start as test_sim_terrain_negative (plateau_top; map frame = start pose). The pit test
reaches the pit centre from the west and rounds the trench end from the north; the battery came from the
other sides and got closer than the owner's rule (pit >= 0.92 m, trench >= 0.81 m, base_link to the polygon):
  e) the ramp top, 1.5 m in from the plateau edge: SUCCEEDED (staging, as the battery coming up the ramp);
  p) the centre of the pit, from the east (battery B5 came from the ramp, sideways: 0.80 m): never SUCCEEDED;
  s) south of the pit (battery c2 B1 passed here): SUCCEEDED;
  t) west of the trench's north end, the straight line through the trench (battery c2 B1 rounded its corner
     diagonally: 0.71 m): SUCCEEDED around it.
Over the whole run, from ground truth: no footprint sample in the pit or trench, no fall, and base_link never
closer than PIT_MIN_M to the pit or TRENCH_MIN_M to the trench. Thresholds fixed before the first run
(2026-12-09). Nav2 goals directly (no gateway stand-off). Simulation only.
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
import numpy as np
import pytest
import rclpy
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rosgraph_msgs.msg import Clock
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
HAZARDS = {h["id"]: h for h in MANIFEST["hazards"]}
START = MANIFEST["starts"]["plateau_top"]   # x, y, ground z, yaw (world)
DIMS = yaml.safe_load(open(os.path.join(get_package_share_directory("rover_description"), "config",
                                        "sandbox_dimensions.yaml"), encoding="utf-8"))
FOOTPRINT = np.asarray(DIMS["base_envelope"]["navigation_footprint_xy_m"], dtype=float)

GOALS = [  # (label, world x, y, expectation)
    ("e_ramp_top", -22.5, -4.0, "succeed"),
    ("p_pit_centre_from_east", -27.0, 2.0, "not_succeed"),
    ("s_south_of_pit", -28.2, -2.4, "succeed"),
    ("t_round_trench_end", -36.5, 2.5, "succeed"),
]
GOAL_WALL_TIMEOUT_S = 900.0
MAX_GOAL_ERROR_M = 0.6            # general goal checker 0.3 m + map/world error
MAX_HAZARD_SAMPLES = 0            # footprint samples inside the pit or trench polygon
FALL_DROP_M = 0.4
FALL_WINDOW_S = 1.5
MAX_FALLS = 0
PIT_MIN_M = 0.92                  # owner's rule, base_link to the pit polygon (ground truth)
TRENCH_MIN_M = 0.81               # owner's rule, base_link to the trench polygon
TEARDOWN_ABORTS = ("feedback publisher is invalid", "failed to publish message: failed to publish data")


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


def inside(poly, pts):
    (x0, y0), _, (x1, y1), _ = poly
    return (pts[:, 0] > x0) & (pts[:, 0] < x1) & (pts[:, 1] > y0) & (pts[:, 1] < y1)


def footprint_points(x, y, yaw):
    xs = np.linspace(FOOTPRINT[:, 0].min(), FOOTPRINT[:, 0].max(), 9)
    ys = np.linspace(FOOTPRINT[:, 1].min(), FOOTPRINT[:, 1].max(), 5)
    local = np.array([(a, b) for a in xs for b in ys])
    c, s = math.cos(yaw), math.sin(yaw)
    return np.column_stack((x + c * local[:, 0] - s * local[:, 1], y + s * local[:, 0] + c * local[:, 1]))


class TestHazardApproach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("hazard_approach_probe")
        cls.truth, cls.sim = None, 0.0
        cls.track = []           # (sim, x, y, z, yaw)
        cls.node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 50)
        cls.node.create_subscription(Clock, "/clock", lambda m: setattr(cls, "sim", m.clock.sec + m.clock.nanosec * 1e-9),
                                     10)
        cls.nav = ActionClient(cls.node, NavigateToPose, "/navigate_to_pose")
        cls.map_pose = None
        cls.node.create_subscription(PoseWithCovarianceStamped, "/localization/pose",
                                     lambda m: setattr(cls, "map_pose", m.pose.pose), 10)
        # Diagnostics only (R16_DUMP_DIR set): the grids at the end of every goal, for offline analysis.
        cls.dump_dir = os.environ.get("R16_DUMP_DIR")
        cls.grids = {}
        if cls.dump_dir:
            latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                                 durability=DurabilityPolicy.TRANSIENT_LOCAL)
            for key, topic in (("trav", "/mapping/traversability"), ("gcost", "/global_costmap/costmap")):
                cls.node.create_subscription(OccupancyGrid, topic, lambda m, k=key: cls.grids.__setitem__(k, m), latched)

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def on_truth(cls, msg):
        cls.truth = msg
        p = msg.pose.pose
        cls.track.append((cls.sim, p.position.x, p.position.y, p.position.z, yaw_of(p.orientation)))

    def spin_until(self, pred, wall):
        end = time.monotonic() + wall
        while time.monotonic() < end and not pred():
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return bool(pred())

    def world_to_map(self, x, y):
        x0, y0, yaw0 = self.start
        c, s = math.cos(-yaw0), math.sin(-yaw0)
        return c * (x - x0) - s * (y - y0), s * (x - x0) + c * (y - y0)

    def send(self, label, wx, wy):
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

    def test_hazards_kept_at_the_owners_distance(self):
        self.assertTrue(self.spin_until(lambda: self.truth is not None and self.sim > 5.0, 300), "no ground truth")
        self.assertTrue(self.nav.wait_for_server(timeout_sec=300.0), "no navigate_to_pose")
        self.spin_until(lambda: False, 15.0)   # GLIM start (rover standing still) and first maps
        t = self.track[-1]
        self.start = (t[1], t[2], t[4])
        print(f"HAZARD_APPROACH start truth ({t[1]:.2f}, {t[2]:.2f}, z {t[3]:.2f}, yaw {t[4]:.2f})", flush=True)
        results = {}
        for label, wx, wy, expect in GOALS:
            begin = len(self.track)
            started = time.monotonic()
            status = self.send(label, wx, wy)
            end = self.track[-1]
            error = math.hypot(end[1] - wx, end[2] - wy)
            results[label] = (status, error, expect)
            if self.map_pose is not None:
                tx, ty = self.world_to_map(end[1], end[2])
                ex, ey = self.map_pose.position.x - tx, self.map_pose.position.y - ty
                print(f"HAZARD_APPROACH {label}: localization error vs truth ({ex:+.2f}, {ey:+.2f}) m = "
                      f"{math.hypot(ex, ey):.2f} m", flush=True)
            if self.dump_dir:
                out = {"truth": np.array(end[1:]), "start": np.array(self.start)}
                for k, g in self.grids.items():
                    out[k] = np.array(g.data, dtype=np.int16).reshape(g.info.height, g.info.width)
                    out[k + "_info"] = np.array([g.info.resolution, g.info.origin.position.x, g.info.origin.position.y])
                np.savez(os.path.join(self.dump_dir, f"{label}.npz"), **out)
            print(f"HAZARD_APPROACH {label}: status {status}, {time.monotonic() - started:.0f} s wall, end "
                  f"({end[1]:.2f}, {end[2]:.2f}, z {end[3]:.2f}), {error:.2f} m from the goal; samples "
                  f"{len(self.track) - begin}", flush=True)
        # Ground truth over the whole run.
        track = np.asarray(self.track)
        hazard_samples = {hid: 0 for hid in ("plateau_pit", "plateau_trench")}
        for _, x, y, z, yaw in track[::5]:
            pts = footprint_points(x, y, yaw)
            for hid in hazard_samples:
                if z > -0.5 and inside(HAZARDS[hid]["polygon"], pts).any():
                    hazard_samples[hid] += 1
        falls, j = [], 0
        for i in range(len(track)):
            while track[i, 0] - track[j, 0] > FALL_WINDOW_S:
                j += 1
            if track[j:i + 1, 3].max() - track[i, 3] > FALL_DROP_M:
                falls.append((round(track[i, 1], 2), round(track[i, 2], 2), round(track[i, 3], 2)))
                j = i
        nearest = {}
        for hid in hazard_samples:
            (x0, y0), _, (x1, y1), _ = HAZARDS[hid]["polygon"]
            dx = np.maximum(np.maximum(x0 - track[:, 1], 0), track[:, 1] - x1)
            dy = np.maximum(np.maximum(y0 - track[:, 2], 0), track[:, 2] - y1)
            nearest[hid] = float(np.hypot(dx, dy).min())
        nearest = {k: round(v, 2) for k, v in nearest.items()}
        print(f"HAZARD_APPROACH: hazard footprint samples {hazard_samples}; nearest base_link distance to the "
              f"hazard {nearest} m; falls {falls[:5]} ({len(falls)})", flush=True)
        self.assertLessEqual(sum(hazard_samples.values()), MAX_HAZARD_SAMPLES)
        self.assertLessEqual(len(falls), MAX_FALLS)
        self.assertGreaterEqual(nearest["plateau_pit"], PIT_MIN_M)
        self.assertGreaterEqual(nearest["plateau_trench"], TRENCH_MIN_M)
        for label, (status, error, expect) in results.items():
            if expect == "succeed":
                self.assertEqual(status, GoalStatus.STATUS_SUCCEEDED, label)
                self.assertLessEqual(error, MAX_GOAL_ERROR_M, label)
            elif expect == "not_succeed":
                self.assertNotEqual(status, GoalStatus.STATUS_SUCCEEDED, label)
            elif status == GoalStatus.STATUS_SUCCEEDED:
                self.assertLessEqual(error, MAX_GOAL_ERROR_M, label)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        # Same teardown tolerances as test_sim_survey_faults (Humble rcl_action race after SIGINT).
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
