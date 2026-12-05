"""Shared out-and-back lane course for the R18 robustness lanes (world rough_terrain v0.6).

A lane test defines LANE = {"start", "goal", "patch_kinds", "tag", "max_goal_error_m",
"max_false_lethal_share" (None: report only)} and optionally "stake_kind" (manifest hazard kind of rigid
stakes hidden in the patch: per stake, lethal in /mapping/traversability at the lane end and the closest
truth distance between the stake and the body envelope; "max_stake_contacts" asserts, None reports) and binds
    generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
Optional (EXP_NAV_003): "start_pose" [x, y, z, yaw] spawns there instead of a manifest start, "goal_xy" [x, y]
replaces the manifest goal structure, "return": False skips b). Optional (EXP_NAV_008): "wall_lane" (gap lane id):
per run the closest truth distance between that lane's walls (manifest hazards kind gap_wall) and the body (hull
box plus the front module box of the navigation footprint); "max_wall_contacts" asserts, None reports.
The rover drives from the start (west of the lane) to the lane's goal beyond its east end (a) and back
(b). Printed per run: goal errors (truth), per-patch lethal share of the observed /mapping/traversability
cells inside the patch (shrunk by its edge taper + one cell), the largest map pose error (sampled every
2 s) and the largest |roll|/|pitch|. Each lane test documents its thresholds, fixed before its first
counted run. Simulation placeholders only; not a terrain capability or clearance claim.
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

GOAL_WALL_TIMEOUT_S = 900.0


def rpy(q):
    roll = math.atan2(2 * (q.w * q.x + q.y * q.z), 1 - 2 * (q.x * q.x + q.y * q.y))
    pitch = math.asin(max(-1.0, min(1.0, 2 * (q.w * q.y - q.z * q.x))))
    yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
    return roll, pitch, yaw


def make(lane):
    partition = f"ika_test_{uuid.uuid4().hex[:8]}"
    os.environ["GZ_PARTITION"] = partition
    os.environ["IGN_PARTITION"] = partition
    os.environ["ROVER_ID"] = "ika-test-rover"
    sim_share = get_package_share_directory("rover_simulation")
    manifest = yaml.safe_load(open(os.path.join(sim_share, "config", "rough_terrain_manifest.yaml"), encoding="utf-8"))
    start = lane.get("start_pose") or manifest["starts"][lane["start"]]
    patches = {s["id"]: s for s in manifest["structures"] if s["kind"] in lane["patch_kinds"]}
    goal_xy = lane.get("goal_xy") or next(s for s in manifest["structures"] if s["id"] == lane["goal"])["xy"]
    tag = lane["tag"]
    # Only the stakes inside this lane's patches (the tall and the low grass lane both hide stakes).
    def in_patch(xy):
        return any(min(p[0] for p in s["polygon"]) <= xy[0] <= max(p[0] for p in s["polygon"])
                   and min(p[1] for p in s["polygon"]) <= xy[1] <= max(p[1] for p in s["polygon"])
                   for s in patches.values())
    stakes = [h for h in manifest.get("hazards", []) if h["kind"] == lane.get("stake_kind") and in_patch(h["xy"])]
    walls = [h for h in manifest.get("hazards", []) if h["kind"] == "gap_wall" and h.get("lane") == lane.get("wall_lane")]
    dims = yaml.safe_load(open(os.path.join(get_package_share_directory("rover_description"), "config",
                                            "sandbox_dimensions.yaml"), encoding="utf-8"))
    half_l, half_w = dims["base_envelope"]["length_m"] / 2.0, dims["base_envelope"]["width_m"] / 2.0
    fp = np.array(dims["base_envelope"]["navigation_footprint_xy_m"])
    module = (half_l, float(fp[:, 0].max()), float(np.abs(fp[fp[:, 0] > half_l + 1e-6, 1]).max()))  # x0, x1, half y

    def generate_test_description():
        sim = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")),
            launch_arguments={"headless": "false" if os.environ.get("IKA_SIM_GUI") else "true", "navigation": "true",
                              "world": os.path.join(sim_share, "worlds", "rough_terrain.sdf"),
                              "x": str(start[0]), "y": str(start[1]), "z": str(start[2]),
                              "yaw": str(start[3])}.items(),
        )
        return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])

    class TestLane(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            rclpy.init()
            cls.node = rclpy.create_node(f"r18_{lane['start']}_probe")
            cls.track, cls.sim, cls.trav, cls.loc_err, cls.start, cls.trace = [], 0.0, None, [], None, []
            cls.node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 50)
            cls.node.create_subscription(Clock, "/clock",
                                         lambda m: setattr(cls, "sim", m.clock.sec + m.clock.nanosec * 1e-9), 10)
            latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                                 durability=DurabilityPolicy.TRANSIENT_LOCAL)
            cls.node.create_subscription(OccupancyGrid, "/mapping/traversability",
                                         lambda m: setattr(cls, "trav", m), latched)
            cls.costmaps = {}
            if os.environ.get("IKA_DUMP_GRIDS"):  # EXP_NAV_010 diagnosis: grids the gate / RPP / planner read
                for name in ("local_costmap", "global_costmap"):
                    cls.node.create_subscription(OccupancyGrid, f"/{name}/costmap",
                                                 lambda m, n=name: cls.costmaps.__setitem__(n, m), 1)
                # EXP_NAV_013: obstacle-band grid alone, to tell obstacle cells from step/shadow cells
                cls.node.create_subscription(OccupancyGrid, "/mapping/map",
                                             lambda m: cls.costmaps.__setitem__("mapping_map", m), latched)
            cls.nav = ActionClient(cls.node, NavigateToPose, "/navigate_to_pose")
            cls.tf_buffer = Buffer()
            cls.tf_listener = TransformListener(cls.tf_buffer, cls.node)
            cls.node.create_timer(2.0, cls.sample_error)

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
                cls.trace.append((cls.sim, tx, ty, p.x - tx, p.y - ty))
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

        def dump_grids(self, label):
            out = os.environ.get("IKA_DUMP_GRIDS")
            if not out:
                return
            self.spin_until(lambda: False, 1.0)
            os.makedirs(out, exist_ok=True)
            arrs = {"start": np.asarray(self.start), "track": np.asarray(self.track[-400:])}
            for name, g in [("traversability", self.trav)] + list(self.costmaps.items()):
                if g is None:
                    continue
                arrs[name] = np.array(g.data, dtype=np.int16).reshape(g.info.height, g.info.width)
                arrs[name + "_info"] = np.array([g.info.resolution, g.info.origin.position.x,
                                                 g.info.origin.position.y])
            np.savez_compressed(os.path.join(out, f"{label}.npz"), **arrs)
            print(f"{tag} grids dumped: {label} {sorted(arrs)}", flush=True)

        def lethal_shares(self):
            out = {}
            g = self.trav
            if g is None:
                return out
            data = np.array(g.data, dtype=np.int16).reshape(g.info.height, g.info.width)
            res, ox, oy = g.info.resolution, g.info.origin.position.x, g.info.origin.position.y
            mx, my = np.meshgrid(ox + (np.arange(g.info.width) + 0.5) * res, oy + (np.arange(g.info.height) + 0.5) * res)
            for pid, patch in patches.items():
                xs = [p[0] for p in patch["polygon"]]
                ys = [p[1] for p in patch["polygon"]]
                margin = patch.get("edge_taper_m", 0.0) + res
                x0, y0 = self.to_map(min(xs) + margin, min(ys) + margin)
                x1, y1 = self.to_map(max(xs) - margin, max(ys) - margin)
                inside = (mx >= min(x0, x1)) & (mx <= max(x0, x1)) & (my >= min(y0, y1)) & (my <= max(y0, y1))
                seen = inside & (data >= 0)
                out[pid] = (float((data[seen] >= 100).mean()) if seen.any() else math.nan, int(seen.sum()))
            return out

        def stake_report(self):
            """Per stake: (lethal at its cell, closest gap between the stake and the body envelope over the run, m)."""
            out = {}
            g = self.trav
            track = np.asarray(self.track)
            for st in stakes:
                sx, sy, r = st["xy"][0], st["xy"][1], st["radius_m"]
                lethal = None
                if g is not None:
                    data = np.array(g.data, dtype=np.int16).reshape(g.info.height, g.info.width)
                    res, ox, oy = g.info.resolution, g.info.origin.position.x, g.info.origin.position.y
                    mx, my = self.to_map(sx, sy)
                    i, j = int((my - oy) / res), int((mx - ox) / res)
                    window = data[max(0, i - 1):i + 2, max(0, j - 1):j + 2]
                    lethal = bool((window >= 100).any())
                dx, dy = sx - track[:, 1], sy - track[:, 2]
                c, s_ = np.cos(track[:, 6]), np.sin(track[:, 6])
                u, v = c * dx + s_ * dy, -s_ * dx + c * dy           # stake in the body frame
                gap = np.hypot(np.maximum(np.abs(u) - half_l, 0.0), np.maximum(np.abs(v) - half_w, 0.0)) - r
                out[st["id"]] = (lethal, float(gap.min()))
            return out

        def wall_report(self):
            """Closest truth gap (m) between the lane's walls and the body over the run (<= 0: contact), and where."""
            pts = []
            for h in walls:
                poly = h["polygon"] + h["polygon"][:1]
                for (x0, y0), (x1, y1) in zip(poly[:-1], poly[1:]):
                    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 0.02) + 1)
                    pts += list(zip(np.linspace(x0, x1, n), np.linspace(y0, y1, n)))
            if not pts:
                return None
            pts = np.asarray(pts)
            track = np.asarray(self.track)[::5]
            best = (math.inf, None)
            for row in track:
                c, s_ = math.cos(row[6]), math.sin(row[6])
                dx, dy = pts[:, 0] - row[1], pts[:, 1] - row[2]
                u, v = c * dx + s_ * dy, -s_ * dx + c * dy
                hull = np.hypot(np.maximum(np.abs(u) - half_l, 0.0), np.maximum(np.abs(v) - half_w, 0.0))
                mod = np.hypot(np.maximum(np.maximum(module[0] - u, u - module[1]), 0.0),
                               np.maximum(np.abs(v) - module[2], 0.0))
                d = float(np.minimum(hull, mod).min())
                if d < best[0]:
                    best = (d, (round(float(row[1]), 2), round(float(row[2]), 2)))
            return best

        def test_out_and_back(self):
            self.assertTrue(self.spin_until(lambda: self.track and self.sim > 5.0, 300), "no ground truth")
            self.assertTrue(self.nav.wait_for_server(timeout_sec=300.0), "no navigate_to_pose")
            self.spin_until(lambda: False, 15.0)
            t = self.track[-1]
            type(self).start = (t[1], t[2], t[6])
            results, lethal = [], {}
            legs = [("a_lane_end", goal_xy[0], goal_xy[1]), ("b_back", t[1], t[2])]
            for label, gx, gy in legs if lane.get("return", True) else legs[:1]:
                started = time.monotonic()
                status = self.go(gx, gy)
                end = self.track[-1]
                err = math.hypot(end[1] - gx, end[2] - gy)
                results.append((label, status, err))
                print(f"{tag} {label}: status {status}, {time.monotonic() - started:.0f} s wall, end ({end[1]:.2f}, "
                      f"{end[2]:.2f}, z {end[3]:.2f}), {err:.2f} m from the goal", flush=True)
                self.dump_grids(label)
                if label == "a_lane_end":
                    self.spin_until(lambda: False, 3.0)
                    lethal = self.lethal_shares()
                    print(f"{tag} lethal share: " + ", ".join(
                        f"{k} {v[0]:.3f} of {v[1]} cells" for k, v in lethal.items()), flush=True)
            # diagnostics: map-frame truth and map pose error every ~10 s (sim time)
            last = -math.inf
            for t, tx, ty, ex, ey in self.trace:
                if t - last >= 10.0:
                    last = t
                    print(f"{tag} trace t {t:.0f} truth ({tx:.2f}, {ty:.2f}) map err ({ex:+.2f}, {ey:+.2f})", flush=True)
            track = np.asarray(self.track)
            max_tilt = float(np.degrees(np.max(np.maximum(np.abs(track[:, 4]), np.abs(track[:, 5])))))
            print(f"{tag}: max map pose error {max(self.loc_err) if self.loc_err else math.nan:.2f} m; "
                  f"max |roll|/|pitch| {max_tilt:.1f} deg", flush=True)
            if stakes:
                rep = self.stake_report()
                contacts = sum(1 for _, gap in rep.values() if gap <= 0.0)
                print(f"{tag} stakes: " + ", ".join(f"{k} lethal {lt} gap {gap:.2f} m" for k, (lt, gap) in rep.items())
                      + f"; contacts {contacts}", flush=True)
                if lane.get("max_stake_contacts") is not None:
                    self.assertLessEqual(contacts, lane["max_stake_contacts"], "the body touched a rigid stake")
            if walls:
                gap, where = self.wall_report()
                print(f"{tag} walls: closest body gap {gap:.3f} m at {where}; contact {gap <= 0.0}", flush=True)
                if lane.get("max_wall_contacts") is not None:
                    self.assertLessEqual(int(gap <= 0.0), lane["max_wall_contacts"], "the body touched a wall")
            for label, status, err in results:
                self.assertEqual(status, GoalStatus.STATUS_SUCCEEDED, label)
                self.assertLessEqual(err, lane["max_goal_error_m"], label)
            if lane.get("max_false_lethal_share") is not None:
                self.assertEqual(set(lethal), set(patches), "no traversability over the patches")
                for pid, (share, cells) in lethal.items():
                    self.assertGreater(cells, 0, pid)
                    self.assertLessEqual(share, lane["max_false_lethal_share"], pid)

    @launch_testing.post_shutdown_test()
    class TestShutdown(unittest.TestCase):
        def test_processes_exit_cleanly(self, proc_info, proc_output):
            for info in proc_info:
                if info.process_name.startswith("collision_monitor") and info.returncode == -11:
                    continue
                if shutdown_checks.known_teardown_abort(info, proc_output):
                    continue
                self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")

    return generate_test_description, TestLane, TestShutdown
