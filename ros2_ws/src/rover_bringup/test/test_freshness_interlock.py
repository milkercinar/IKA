"""MVP R7 freshness interlock acceptance with the real Humble Collision Monitor; no Gazebo.

Reproduces demonstrate_humble_stale_scan_fail_open.sh and checks the downstream
gate: with an old-stamped /sensors/lidar/scan the Humble Collision Monitor still
passes a nonzero /cmd_vel, while rover_vehicle keeps its actuator output at zero.
Then fresh scans resume motion without a jump, losing the scan stops within the
scan timeout, and losing /cmd_vel stops within the command timeout. Thresholds
come from config/simulation/vehicle_model.yaml (simulation-only); measured stop
latencies are printed.
"""

import importlib.util
import math
import os
import time
import unittest

from ament_index_python.packages import get_package_share_directory
from diagnostic_msgs.msg import DiagnosticArray
from geometry_msgs.msg import Twist
import launch
import launch_ros.actions
import launch_testing
import launch_testing.actions
import pytest
import rclpy
from rclpy.qos import QoSProfile, ReliabilityPolicy, qos_profile_sensor_data
from rclpy.time import Time
from nav_msgs.msg import OccupancyGrid
from rclpy.qos import DurabilityPolicy
from sensor_msgs.msg import LaserScan
import yaml

_SHUTDOWN_SPEC = importlib.util.spec_from_file_location(
    "shutdown_checks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shutdown_checks.py"))
shutdown_checks = importlib.util.module_from_spec(_SHUTDOWN_SPEC)
_SHUTDOWN_SPEC.loader.exec_module(shutdown_checks)

MODEL_FILE = os.path.join(get_package_share_directory("rover_description"), "config", "vehicle_model.yaml")
DIMENSIONS_FILE = os.path.join(get_package_share_directory("rover_description"), "config", "sandbox_dimensions.yaml")
with open(MODEL_FILE, encoding="utf-8") as stream:
    MODEL = yaml.safe_load(stream)
SCAN_TIMEOUT = MODEL["interlocks"]["scan_timeout_s"]
COMMAND_TIMEOUT = MODEL["watchdog"]["command_timeout_s"]
PERIOD = 1.0 / MODEL["watchdog"]["output_rate_hz"]
STEP = MODEL["limits"]["max_linear_accel_mps2"] * PERIOD
LATENCY_MARGIN_S = 0.2  # timers, executor and DDS delivery
COMMAND = 0.2
RELIABLE = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
with open(DIMENSIONS_FILE, encoding="utf-8") as stream:
    WALL_X = max(x for x, _ in yaml.safe_load(stream)["base_envelope"]["front_stop_zone_xy_m"]) - 0.05


@pytest.mark.launch_test
def generate_test_description():
    control = os.path.join(get_package_share_directory("rover_navigation"), "config", "safe_control_simulation.yaml")
    return launch.LaunchDescription(
        [
            launch_ros.actions.Node(
                package="nav2_collision_monitor",
                executable="collision_monitor",
                name="collision_monitor",
                parameters=[control, {"use_sim_time": False}],
                output="log",
            ),
            launch_ros.actions.Node(
                package="nav2_lifecycle_manager",
                executable="lifecycle_manager",
                name="lifecycle_manager_interlock_test",
                parameters=[{"use_sim_time": False, "autostart": True, "node_names": ["collision_monitor"]}],
                output="log",
            ),
            # base_shift_correction needs odom -> base_link; the rover stands still here.
            launch_ros.actions.Node(
                package="tf2_ros",
                executable="static_transform_publisher",
                arguments=["--frame-id", "odom", "--child-frame-id", "base_link"],
                output="log",
            ),
            # R8 map gate: rover_vehicle needs map -> base_link and /mapping/traversability.
            launch_ros.actions.Node(
                package="tf2_ros",
                executable="static_transform_publisher",
                arguments=["--frame-id", "map", "--child-frame-id", "odom"],
                output="log",
            ),
            launch_ros.actions.Node(
                package="rover_vehicle",
                executable="rover_vehicle_node.py",
                name="rover_vehicle",
                parameters=[{"vehicle_model_file": MODEL_FILE, "dimensions_file": DIMENSIONS_FILE,
                             "adapter": "gazebo", "use_sim_time": False}],
                output="screen",
            ),
            launch_testing.actions.ReadyToTest(),
        ]
    )


class TestFreshnessInterlock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r7_interlock_probe")
        cls.monitor_out = []  # (wall time, linear x) of Collision Monitor /cmd_vel
        cls.actuator = []  # (wall time, linear x) of rover_vehicle's private actuator command
        cls.status = []
        node = cls.node
        node.create_subscription(Twist, "/cmd_vel", lambda m: cls.monitor_out.append((time.monotonic(), m.linear.x)), RELIABLE)
        node.create_subscription(
            Twist, "/sim/vehicle/cmd_vel", lambda m: cls.actuator.append((time.monotonic(), m.linear.x)), 10
        )
        node.create_subscription(DiagnosticArray, "/vehicle/status", cls.status.append, RELIABLE)
        cls.cmd_pub = node.create_publisher(Twist, "/cmd_vel_smoothed", RELIABLE)
        cls.scan_pub = node.create_publisher(LaserScan, "/sensors/lidar/scan", qos_profile_sensor_data)
        cls.grid_pub = node.create_publisher(
            OccupancyGrid, "/mapping/traversability",
            QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL),
        )
        cls.obstacle_behind = False
        cls.ticks = 0
        # Collision Monitor active (lifecycle) once it forwards a command.
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline and not cls.monitor_out:
            cls.publish(cmd=True, scan=None)
            rclpy.spin_once(node, timeout_sec=0.05)

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    command = COMMAND

    @classmethod
    def publish_grid(cls):
        """10 x 10 m observed free ground around the (static) rover; optionally a box 0.2-0.6 m behind it."""
        grid = OccupancyGrid()
        grid.header.frame_id = "map"
        grid.header.stamp = cls.node.get_clock().now().to_msg()
        grid.info.resolution, grid.info.width, grid.info.height = 0.2, 50, 50
        grid.info.origin.position.x = grid.info.origin.position.y = -5.0
        grid.info.origin.orientation.w = 1.0
        data = [0] * 2500
        if cls.obstacle_behind:
            for iy in range(23, 27):  # y -0.4..0.4
                for ix in range(21, 22):  # x -0.8..-0.6 -> 0.15 m behind the hull, inside the checked 0.3 m
                    data[iy * 50 + ix] = 100
        grid.data = data
        cls.grid_pub.publish(grid)

    @classmethod
    def publish(cls, cmd, scan):
        cls.ticks += 1
        if cls.ticks % 10 == 1:  # ~2 Hz while a phase runs (the gate needs a grid newer than 3 s)
            cls.publish_grid()
        if cmd:
            twist = Twist()
            twist.linear.x = cls.command
            cls.cmd_pub.publish(twist)
        if scan is not None:
            msg = LaserScan()
            msg.header.frame_id = "base_link"
            msg.header.stamp = Time(seconds=1).to_msg() if scan == "stale" else cls.node.get_clock().now().to_msg()
            if scan == "wall":  # flat wall straight ahead inside the front stop zone
                msg.angle_min, msg.angle_max, msg.angle_increment = -0.3, 0.3, 0.01
                msg.range_min, msg.range_max = 0.1, 10.0
                msg.ranges = [WALL_X / math.cos(-0.3 + i * 0.01) for i in range(61)]
            else:
                msg.angle_min, msg.angle_max, msg.angle_increment = 0.0, 0.1, 0.1
                msg.range_min, msg.range_max, msg.ranges = 0.1, 10.0, [5.0, 5.0]
            cls.scan_pub.publish(msg)

    def run_phase(self, seconds, cmd, scan):
        """Publish cmd at 20 Hz and scans at 10 Hz (scan None = no scans) for `seconds`."""
        start = time.monotonic()
        tick = 0
        while time.monotonic() - start < seconds:
            self.publish(cmd=cmd, scan=scan if tick % 2 == 0 else None)
            tick += 1
            end = time.monotonic() + 0.05
            while time.monotonic() < end:
                rclpy.spin_once(self.node, timeout_sec=0.01)
        return start

    def actuator_since(self, start):
        return [value for stamp, value in self.actuator if stamp >= start]

    def first_zero_after(self, start):
        return next((stamp - start for stamp, value in self.actuator if stamp >= start and value == 0.0), None)

    def test_1_interlock_sequence(self):
        self.assertTrue(self.monitor_out, "Collision Monitor never became active")

        # A: old-stamped scan (Humble fail-open). Collision Monitor passes the command...
        start = self.run_phase(3.0, cmd=True, scan="stale")
        monitor = [value for stamp, value in self.monitor_out if stamp >= start + 1.0]
        self.assertTrue(monitor and max(monitor) > 0.9 * COMMAND, "expected Humble fail-open evidence on /cmd_vel")
        # ...but the actuator never moves.
        stale = self.actuator_since(start)
        self.assertTrue(stale, "rover_vehicle published no actuator command")
        self.assertEqual(max(abs(v) for v in stale), 0.0)
        values = {kv.key: kv.value for kv in self.status[-1].status[0].values}
        self.assertEqual(values["lidar_interlock_stopped"], "True")

        # B: fresh scans resume motion without a jump.
        start = self.run_phase(3.0, cmd=True, scan="fresh")
        resumed = [v for v in self.actuator_since(start) if v > 0.0]
        self.assertTrue(resumed, "fresh scans did not resume motion")
        self.assertLessEqual(resumed[0], STEP + 1e-6)
        self.assertTrue(all(b >= a - 1e-9 for a, b in zip(resumed, resumed[1:])), "resume is not a monotonic ramp")
        self.assertAlmostEqual(resumed[-1], COMMAND, places=3)

        # C: the LiDAR stops while /cmd_vel stays fresh.
        start = self.run_phase(2.0, cmd=True, scan=None)
        scan_stop = self.first_zero_after(start)
        self.assertIsNotNone(scan_stop, "actuator did not stop after the scan stopped")
        self.assertLess(scan_stop, SCAN_TIMEOUT + LATENCY_MARGIN_S)
        self.assertEqual(max(abs(v) for v in self.actuator_since(start + scan_stop)), 0.0)

        # D: scans fresh again, /cmd_vel stops.
        self.run_phase(1.0, cmd=True, scan="fresh")
        start = self.run_phase(2.0, cmd=False, scan="fresh")
        command_stop = self.first_zero_after(start)
        self.assertIsNotNone(command_stop, "actuator did not stop after /cmd_vel stopped")
        self.assertLess(command_stop, COMMAND_TIMEOUT + LATENCY_MARGIN_S)
        print(
            f"R7 interlock: stale-scan actuator max 0.0 while Collision Monitor passed {max(monitor):.2f} m/s; "
            f"resume first step {resumed[0]:.3f} m/s; stop after scan loss {scan_stop:.3f} s "
            f"(timeout {SCAN_TIMEOUT} s); stop after command loss {command_stop:.3f} s (timeout {COMMAND_TIMEOUT} s)",
            flush=True,
        )


    def test_2_front_obstacle_blocks_forward_not_backing_away(self):
        """R8 ek: a wall inside the front stop zone. Collision Monitor (slowdown zone)
        only scales the command; rover_vehicle zeroes forward motion but lets the
        rover back away, so it can never lock up in front of an obstacle."""
        type(self).command = COMMAND
        start = self.run_phase(2.0, cmd=True, scan="wall")
        monitor = [value for stamp, value in self.monitor_out if stamp >= start + 1.0]
        forward = self.actuator_since(start + 0.5)
        self.assertTrue(monitor and 0.0 < max(monitor) < COMMAND, "Collision Monitor should slow, not stop")
        self.assertEqual(max(abs(v) for v in forward), 0.0, "forward motion passed with an obstacle ahead")
        type(self).command = -COMMAND
        start = self.run_phase(3.0, cmd=True, scan="wall")
        backing = self.actuator_since(start + 2.0)
        type(self).command = COMMAND
        self.assertTrue(backing and min(backing) < -0.05, "rover could not back away from the obstacle")
        values = {kv.key: kv.value for kv in self.status[-1].status[0].values}
        self.assertEqual(values["front_obstacle_blocked"], "True")
        print(f"R8 front gate: Collision Monitor forward {max(monitor):.2f} m/s (slowdown), actuator forward 0.0, "
              f"backing away {min(backing):.2f} m/s", flush=True)


    def test_3_mapped_obstacle_behind_blocks_reverse(self):
        """R8 map gate: the LiDAR cannot see behind, the remembered grid can."""
        type(self).obstacle_behind = True
        type(self).command = -COMMAND
        self.publish_grid()
        start = self.run_phase(3.0, cmd=True, scan="fresh")
        monitor = [value for stamp, value in self.monitor_out if stamp >= start + 1.0]
        actuator = self.actuator_since(start + 1.0)
        type(self).obstacle_behind = False
        start = self.run_phase(3.0, cmd=True, scan="fresh")
        released = self.actuator_since(start + 2.0)
        type(self).command = COMMAND
        self.assertTrue(monitor and min(monitor) < -0.1, "Collision Monitor should pass the reverse command")
        self.assertEqual(max(abs(v) for v in actuator), 0.0, "reversed into a mapped obstacle")
        self.assertTrue(released and min(released) < -0.05, "reverse not released after the obstacle left the map")
        print(f"R8 map gate: Collision Monitor reverse {min(monitor):.2f} m/s, actuator 0.0 with a mapped obstacle "
              f"behind; released {min(released):.2f} m/s", flush=True)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        for info in proc_info:
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
