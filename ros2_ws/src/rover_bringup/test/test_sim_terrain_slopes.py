"""MVP R16 slopes: enter and leave a climbable slope, refuse a steeper one, tilt guard (EXP_TERRAIN_003).

sim.launch.py with the generated rough_terrain.sdf and navigation:=true, start `slopes`
(manifest). Ramps rise 1.0 m to a 3 m platform and fall the same angle (P1). In world
coordinates, converted to `map` with the start pose (EXP_SLAM_004):
  a) NavigateToPose onto the 15 deg platform: SUCCEEDED (enter, climb, stand on top);
  b) back to the start: SUCCEEDED (descend and leave the slope);
  c) onto the 25 deg platform (EXP_TERRAIN_005, 2026-12-03: the owner's 25 deg design climb; the map's lethal
     slope is 27 deg): SUCCEEDED within MAX_GOAL_ERROR_M, standing on the platform (truth z);
  e) onto the 30 deg platform (EXP_TERRAIN_008, 2026-12-03 night: the simulated L1 tracks climb 30 deg; the
     map's lethal slope is 32 deg, the pitch stop 34 deg): SUCCEEDED within MAX_GOAL_ERROR_M, standing on the
     platform (truth z);
  f) onto the 35 deg platform (above the lethal slope): never SUCCEEDED, the rover never climbs that ramp,
     the goal ends (ABORTED) within the wall limit, and the rover gives up near the goal instead of where it
     was: it ends at most APPROACH_MAX_M from the goal (EXP_NAV_002 nearest reachable point);
  d) operator teleop (/cmd_vel_teleop) straight up the 35 deg ramp: the tilt guard stops
     forward motion at pitch_stop_deg, the rover does not reach the platform; reversing still works.
Thresholds fixed here before the first run (2026-11-24; c and e re-fixed 2026-12-03 before the EXP_NAV_002
/EXP_TERRAIN_005 runs; e, f and d re-fixed 2026-12-03 night before the EXP_TERRAIN_008 runs: the refused lane
moved from 30 to 35 deg, values unchanged). Simulation placeholders only.
"""

import importlib.util
import math
import os
import time
import unittest
import uuid

from action_msgs.msg import GoalStatus
from ament_index_python.packages import get_package_share_directory
from diagnostic_msgs.msg import DiagnosticArray
from geometry_msgs.msg import PoseStamped, Twist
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
from rclpy.qos import QoSProfile, ReliabilityPolicy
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
LANES = {s["deg"]: s for s in MANIFEST["structures"] if s["kind"] == "ramp_lane"}
START = MANIFEST["starts"]["slopes"]
MODEL = yaml.safe_load(open(os.path.join(get_package_share_directory("rover_description"), "config",
                                         "vehicle_model.yaml"), encoding="utf-8"))
TILT = MODEL["interlocks"]["tilt_guard"]
STOP_DEG = TILT.get("pitch_stop_deg", TILT["stop_deg"])   # d) drives straight up: the pitch stop applies
RELIABLE = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)

GOAL_WALL_TIMEOUT_S = 900.0
MAX_GOAL_ERROR_M = 0.6
MIN_TOP_Z_M = 1.0              # truth base z on a 1.0 m platform (base_link 0.12 above it)
CLIMB_DEG = 30                 # e) the steepest lane the rover climbs (EXP_TERRAIN_008)
REFUSE_DEG = 35                # f), d) the lane above the lethal slope
STEEP_MAX_CLIMB_Z_M = 0.35     # f) never higher than this on the refused lane
APPROACH_MAX_M = 4.5           # f) ends at most this far from the refused platform goal (EXP_NAV_002). Oğuzhan 2026-12-03
#   approved 4.0 -> 4.5: the 30 deg ramp ended 3.23 m from the goal (35 deg: 2.93 m) and the hull adds ~0.7 m
#   lengthwise (EXP_RELEASE_005)
TELEOP_SPEED = 0.3
TELEOP_WALL_S = 40.0
TILT_STOP_MARGIN_DEG = 3.0     # d) truth pitch never beyond stop_deg + margin
TELEOP_MAX_Z_M = 0.9           # d) never onto the refused platform
REVERSE_MIN_M = 0.3            # d) reversing moves the rover back at least this far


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


def rpy(q):
    roll = math.atan2(2 * (q.w * q.x + q.y * q.z), 1 - 2 * (q.x * q.x + q.y * q.y))
    pitch = math.asin(max(-1.0, min(1.0, 2 * (q.w * q.y - q.z * q.x))))
    yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
    return roll, pitch, yaw


class TestSlopes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r16_slopes_probe")
        cls.track, cls.sim, cls.tilt_states = [], 0.0, []
        cls.node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 50)
        cls.node.create_subscription(Clock, "/clock", lambda m: setattr(cls, "sim", m.clock.sec + m.clock.nanosec * 1e-9),
                                     10)
        cls.node.create_subscription(DiagnosticArray, "/vehicle/status", cls.on_status, RELIABLE)
        cls.teleop = cls.node.create_publisher(Twist, "/cmd_vel_teleop", RELIABLE)
        cls.nav = ActionClient(cls.node, NavigateToPose, "/navigate_to_pose")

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
    def on_status(cls, msg):
        for st in msg.status:
            values = {kv.key: kv.value for kv in st.values}
            if "tilt_state" in values:
                cls.tilt_states.append((time.monotonic(), values["tilt_state"]))

    def spin_until(self, pred, wall):
        end = time.monotonic() + wall
        while time.monotonic() < end and not pred():
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return bool(pred())

    def world_to_map(self, x, y):
        x0, y0, yaw0 = self.start
        c, s = math.cos(-yaw0), math.sin(-yaw0)
        return c * (x - x0) - s * (y - y0), s * (x - x0) + c * (y - y0)

    def go(self, wx, wy, wyaw):
        mx, my = self.world_to_map(wx, wy)
        yaw = wyaw - self.start[2]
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

    def drive(self, v, wall):
        msg = Twist()
        msg.linear.x = float(v)
        end = time.monotonic() + wall
        while time.monotonic() < end:
            self.teleop.publish(msg)
            rclpy.spin_once(self.node, timeout_sec=0.05)
        self.teleop.publish(Twist())
        self.spin_until(lambda: False, 2.0)

    def test_slopes_and_tilt_guard(self):
        self.assertTrue(self.spin_until(lambda: self.track and self.sim > 5.0, 300), "no ground truth")
        self.assertTrue(self.nav.wait_for_server(timeout_sec=300.0), "no navigate_to_pose")
        self.spin_until(lambda: False, 15.0)
        t = self.track[-1]
        self.start = (t[1], t[2], t[6])
        print(f"EXP_TERRAIN_003 start truth ({t[1]:.2f}, {t[2]:.2f}, z {t[3]:.2f}, yaw {t[6]:.2f})", flush=True)

        # a) onto the 15 deg platform
        lane15 = LANES[15]
        top15 = (sum(lane15["x_top"]) / 2, lane15["y"])
        mark = len(self.track)
        status_a = self.go(top15[0], top15[1], 0.0)
        end = self.track[-1]
        seg = self.track[mark:]
        err_a = math.hypot(end[1] - top15[0], end[2] - top15[1])
        print(f"EXP_TERRAIN_003 a_15deg_top: status {status_a}, end ({end[1]:.2f}, {end[2]:.2f}, z {end[3]:.2f}), "
              f"{err_a:.2f} m from the goal; max pitch {math.degrees(max(abs(r[5]) for r in seg)):.1f} deg", flush=True)

        # b) back to the start
        mark = len(self.track)
        status_b = self.go(self.start[0], self.start[1], 0.0)
        end = self.track[-1]
        err_b = math.hypot(end[1] - self.start[0], end[2] - self.start[1])
        print(f"EXP_TERRAIN_003 b_back: status {status_b}, end ({end[1]:.2f}, {end[2]:.2f}, z {end[3]:.2f}), "
              f"{err_b:.2f} m from the start", flush=True)

        # c) onto the 25 deg platform (EXP_TERRAIN_005: climbable)
        lane25 = LANES[25]
        top25 = (sum(lane25["x_top"]) / 2, lane25["y"])
        mark = len(self.track)
        status_c = self.go(top25[0], top25[1], 0.0)
        end = self.track[-1]
        seg = self.track[mark:]
        err_c = math.hypot(end[1] - top25[0], end[2] - top25[1])
        print(f"EXP_TERRAIN_005 c_25deg_top: status {status_c}, end ({end[1]:.2f}, {end[2]:.2f}, z {end[3]:.2f}), "
              f"{err_c:.2f} m from the goal; max pitch {math.degrees(max(abs(r[5]) for r in seg)):.1f} deg, "
              f"max roll {math.degrees(max(abs(r[4]) for r in seg)):.1f} deg", flush=True)

        # e) onto the 30 deg platform (EXP_TERRAIN_008: climbable)
        lane_e = LANES[CLIMB_DEG]
        top_e = (sum(lane_e["x_top"]) / 2, lane_e["y"])
        mark = len(self.track)
        status_e = self.go(top_e[0], top_e[1], 0.0)
        end = self.track[-1]
        seg = self.track[mark:]
        err_e = math.hypot(end[1] - top_e[0], end[2] - top_e[1])
        z_e = end[3]
        print(f"EXP_TERRAIN_008 e_{CLIMB_DEG}deg_top: status {status_e}, end ({end[1]:.2f}, {end[2]:.2f}, z {z_e:.2f}), "
              f"{err_e:.2f} m from the goal; max pitch {math.degrees(max(abs(r[5]) for r in seg)):.1f} deg, "
              f"max roll {math.degrees(max(abs(r[4]) for r in seg)):.1f} deg", flush=True)

        # f) onto the 35 deg platform (above the lethal slope): no climb, give up near the goal
        lane_f = LANES[REFUSE_DEG]
        top_f = (sum(lane_f["x_top"]) / 2, lane_f["y"])
        mark = len(self.track)
        t0 = time.monotonic()
        status_f = self.go(top_f[0], top_f[1], 0.0)
        wall_f = time.monotonic() - t0
        end = self.track[-1]
        seg = self.track[mark:]
        on_lane = [r for r in seg if abs(r[2] - lane_f["y"]) < 1.5 and r[1] > lane_f["x_up"][0]]
        climb_f = max((r[3] for r in on_lane), default=0.0)
        near_f = math.hypot(end[1] - top_f[0], end[2] - top_f[1])
        print(f"EXP_NAV_002 f_{REFUSE_DEG}deg_top: status {status_f} after {wall_f:.0f} s wall; highest base z on that "
              f"ramp {climb_f:.2f} m; ends ({end[1]:.2f}, {end[2]:.2f}) {near_f:.2f} m from the goal", flush=True)

        # d) teleop up the 35 deg ramp from its foot
        foot = (lane_f["x_up"][0] - 1.6, lane_f["y"])
        status_foot = self.go(foot[0], foot[1], 0.0)
        mark = len(self.track)
        tilt_mark = len(self.tilt_states)
        self.drive(TELEOP_SPEED, TELEOP_WALL_S)
        seg = self.track[mark:]
        top_z = max(r[3] for r in seg)
        max_pitch = max(abs(r[5]) for r in seg)
        states = sorted({s for _, s in self.tilt_states[tilt_mark:]})
        before = self.track[-1]
        self.drive(-0.2, 8.0)
        after = self.track[-1]
        back = math.hypot(after[1] - before[1], after[2] - before[2])
        print(f"EXP_TERRAIN_003 d_{REFUSE_DEG}deg_teleop: foot goal status {status_foot}; highest base z {top_z:.2f}, "
              f"max pitch {math.degrees(max_pitch):.1f} deg, tilt states {states}; reversed {back:.2f} m", flush=True)

        self.assertEqual(status_a, GoalStatus.STATUS_SUCCEEDED)
        self.assertLessEqual(err_a, MAX_GOAL_ERROR_M)
        self.assertEqual(status_b, GoalStatus.STATUS_SUCCEEDED)
        self.assertLessEqual(err_b, MAX_GOAL_ERROR_M)
        self.assertEqual(status_c, GoalStatus.STATUS_SUCCEEDED)
        self.assertLessEqual(err_c, MAX_GOAL_ERROR_M)
        self.assertEqual(status_e, GoalStatus.STATUS_SUCCEEDED)
        self.assertLessEqual(err_e, MAX_GOAL_ERROR_M)
        self.assertGreaterEqual(z_e, MIN_TOP_Z_M)
        self.assertNotEqual(status_f, GoalStatus.STATUS_SUCCEEDED)
        self.assertEqual(status_f, GoalStatus.STATUS_ABORTED)
        self.assertLessEqual(climb_f, STEEP_MAX_CLIMB_Z_M)
        self.assertLessEqual(near_f, APPROACH_MAX_M)
        self.assertEqual(status_foot, GoalStatus.STATUS_SUCCEEDED)
        self.assertLessEqual(top_z, TELEOP_MAX_Z_M)
        self.assertLessEqual(math.degrees(max_pitch), STOP_DEG + TILT_STOP_MARGIN_DEG)
        self.assertGreaterEqual(back, REVERSE_MIN_M)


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
