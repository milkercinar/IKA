"""MVP R4 headless tracked-drive test.

Drives the simulated rover through the final /cmd_vel (test-only publisher;
in the integrated stack only Collision Monitor publishes it) and checks with the
test-only ground truth that it moves forward, stops when commands stop
(rover_vehicle watchdog), turns, publishes contract wheel odometry/vehicle
status/battery and never publishes an odom -> base_link TF.
"""

import math
import os
import time
import unittest
import uuid

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Twist
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from nav_msgs.msg import Odometry
import pytest
import rclpy
from rclpy.qos import qos_profile_sensor_data, QoSProfile, ReliabilityPolicy
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import BatteryState
from diagnostic_msgs.msg import DiagnosticArray
from tf2_msgs.msg import TFMessage
import yaml

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

MODEL = yaml.safe_load(
    open(
        os.path.join(get_package_share_directory("rover_description"), "config", "vehicle_model.yaml"),
        encoding="utf-8",
    )
)
TIMEOUT_S = MODEL["watchdog"]["command_timeout_s"]
RELIABLE = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")
        ),
        launch_arguments={"headless": "true"}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


def yaw_of(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class TestTrackedDrive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r4_drive_probe")
        cls.truth = None
        cls.sim_time = 0.0
        cls.wheel = []
        cls.status = []
        cls.battery = []
        cls.odom_tf = []
        node = cls.node
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls._on_truth, 10)
        node.create_subscription(Clock, "/clock", cls._on_clock, 10)
        node.create_subscription(Odometry, "/sensors/odometry/wheel", cls.wheel.append, qos_profile_sensor_data)
        node.create_subscription(DiagnosticArray, "/vehicle/status", cls.status.append, RELIABLE)
        node.create_subscription(BatteryState, "/vehicle/battery", cls.battery.append, RELIABLE)
        node.create_subscription(TFMessage, "/tf", cls._on_tf, 10)
        cls.cmd_pub = node.create_publisher(Twist, "/cmd_vel", RELIABLE)
        cls.spin_until(lambda: cls.truth is not None and cls.wheel and cls.sim_time > 1.0, 90)

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def _on_truth(cls, msg):
        cls.truth = msg

    @classmethod
    def _on_clock(cls, msg):
        cls.sim_time = msg.clock.sec + msg.clock.nanosec * 1e-9

    @classmethod
    def _on_tf(cls, msg):
        cls.odom_tf.extend(
            t for t in msg.transforms if (t.header.frame_id, t.child_frame_id) == ("odom", "base_link")
        )

    @classmethod
    def spin_until(cls, predicate, wall_timeout):
        deadline = time.monotonic() + wall_timeout
        while time.monotonic() < deadline and not predicate():
            rclpy.spin_once(cls.node, timeout_sec=0.05)
        return predicate()

    def drive_for(self, sim_seconds, linear=0.0, angular=0.0):
        cmd = Twist()
        cmd.linear.x, cmd.angular.z = linear, angular
        end = self.sim_time + sim_seconds
        deadline = time.monotonic() + 20 * sim_seconds + 30
        while self.sim_time < end and time.monotonic() < deadline:
            self.cmd_pub.publish(cmd)
            self.spin_until(lambda: False, 0.05)

    def wait_sim(self, sim_seconds):
        end = self.sim_time + sim_seconds
        self.spin_until(lambda: self.sim_time >= end, 20 * sim_seconds + 30)

    def pose(self):
        p = self.truth.pose.pose
        return p.position.x, p.position.y, yaw_of(p.orientation)

    def test_1_forward_then_watchdog_stop(self):
        x0, y0, _ = self.pose()
        self.drive_for(3.0, linear=0.5)
        x1, y1, _ = self.pose()
        self.assertGreater(x1 - x0, 0.8, "rover did not move forward on /cmd_vel")
        self.assertLess(abs(y1 - y0), 0.2)
        # Commands stop: after the watchdog timeout the rover must stand still.
        self.wait_sim(TIMEOUT_S + 1.0)
        xa, ya, _ = self.pose()
        self.wait_sim(1.5)
        xb, yb, _ = self.pose()
        self.assertLess(math.hypot(xb - xa, yb - ya), 0.02, "rover kept moving without fresh /cmd_vel")

    def test_2_turns_in_place(self):
        _, _, yaw0 = self.pose()
        self.drive_for(2.0, angular=0.6)
        self.wait_sim(TIMEOUT_S + 0.5)
        _, _, yaw1 = self.pose()
        turned = math.atan2(math.sin(yaw1 - yaw0), math.cos(yaw1 - yaw0))
        self.assertGreater(turned, 0.4, "rover did not turn left on positive angular.z")

    def test_3_wheel_odometry_contract(self):
        msg = self.wheel[-1]
        self.assertEqual((msg.header.frame_id, msg.child_frame_id), ("odom", "base_link"))
        self.assertGreater(msg.pose.covariance[0], 0.0)
        self.assertLess(msg.header.stamp.sec, 100000, "wheel odometry must use sim time")

    def test_4_no_odom_tf_from_drive(self):
        self.spin_until(lambda: False, 1.0)
        self.assertEqual(self.odom_tf, [], "odom -> base_link must only come from the R5 EKF")

    def test_5_vehicle_status_and_battery(self):
        self.spin_until(lambda: self.status and self.battery, 30)
        self.assertTrue(self.status and self.battery)
        self.assertEqual(self.status[-1].status[0].name, "rover_vehicle")
        self.assertTrue(0.0 <= self.battery[-1].percentage <= 1.0)
