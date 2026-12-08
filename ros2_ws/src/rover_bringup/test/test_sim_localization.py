"""MVP R5 headless local-EKF test.

Checks that the robot_localization local EKF is the only odom -> base_link
publisher, that /localization/odometry matches the contract, and that after a
scripted drive the EKF pose change agrees with the test-only Gazebo ground
truth within the EXP_SLAM_002 thresholds (workspaces/rover_core/experiments).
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
from rclpy.qos import QoSProfile, ReliabilityPolicy
from rosgraph_msgs.msg import Clock
from tf2_msgs.msg import TFMessage

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

RELIABLE = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
# EXP_SLAM_002 acceptance thresholds, fixed before the run (scripted path:
# ~1.9 m forward, ~1.5 rad left turn, ~1.4 m forward).
MAX_POSITION_ERROR_M = 0.25
MAX_YAW_ERROR_RAD = 0.10
# (sim seconds, linear m/s, angular rad/s)
SCRIPT = [(4.0, 0.5, 0.0), (2.5, 0.0, 0.6), (3.0, 0.5, 0.0)]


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


def planar(msg):
    p = msg.pose.pose
    return p.position.x, p.position.y, yaw_of(p.orientation)


def relative(start, end):
    """Pose change from start to end expressed in the start frame."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    c, s = math.cos(-start[2]), math.sin(-start[2])
    dyaw = math.atan2(math.sin(end[2] - start[2]), math.cos(end[2] - start[2]))
    return c * dx - s * dy, s * dx + c * dy, dyaw


class TestLocalEkf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r5_localization_probe")
        cls.truth = None
        cls.ekf = []
        cls.odom_tf = []
        cls.sim_time = 0.0
        node = cls.node
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls._on_truth, 10)
        node.create_subscription(Odometry, "/localization/odometry", cls.ekf.append, RELIABLE)
        node.create_subscription(Clock, "/clock", cls._on_clock, 10)
        node.create_subscription(TFMessage, "/tf", cls._on_tf, 10)
        cls.cmd_pub = node.create_publisher(Twist, "/cmd_vel", RELIABLE)
        cls.spin_until(lambda: cls.truth is not None and cls.ekf and cls.sim_time > 2.0, 90)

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

    def drive_for(self, sim_seconds, linear, angular):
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

    def test_1_localization_odometry_contract(self):
        msg = self.ekf[-1]
        self.assertEqual((msg.header.frame_id, msg.child_frame_id), ("odom", "base_link"))
        self.assertLess(msg.header.stamp.sec, 100000, "EKF must run on sim time")
        publishers = self.node.get_publishers_info_by_topic("/localization/odometry")
        self.assertEqual([p.node_name for p in publishers], ["local_ekf"])
        self.assertEqual(publishers[0].qos_profile.reliability, ReliabilityPolicy.RELIABLE)

    def test_2_ekf_is_sole_odom_to_base_link_publisher(self):
        self.spin_until(lambda: len(self.odom_tf) > 10, 10)
        self.assertGreater(len(self.odom_tf), 10, "no odom -> base_link on /tf")
        # robot_state_publisher only carries URDF joints, which never include odom;
        # lio_map_bridge only carries map -> odom (test_sim_mapping.py checks that edge);
        # base_footprint_publisher only base_link -> base_footprint (ROS 1.5.0).
        publishers = {p.node_name for p in self.node.get_publishers_info_by_topic("/tf")}
        self.assertEqual(publishers - {"robot_state_publisher", "lio_map_bridge", "base_footprint_publisher"},
                         {"local_ekf"})

    def test_3_ekf_tracks_ground_truth_after_drive(self):
        truth0, ekf0 = planar(self.truth), planar(self.ekf[-1])
        for seconds, linear, angular in SCRIPT:
            self.drive_for(seconds, linear, angular)
        self.wait_sim(1.5)
        truth = relative(truth0, planar(self.truth))
        estimate = relative(ekf0, planar(self.ekf[-1]))
        position_error = math.hypot(estimate[0] - truth[0], estimate[1] - truth[1])
        yaw_error = abs(math.atan2(math.sin(estimate[2] - truth[2]), math.cos(estimate[2] - truth[2])))
        displacement = math.hypot(truth[0], truth[1])
        print(
            f"EXP_SLAM_002 truth={truth} ekf={estimate} displacement={displacement:.3f} m "
            f"position_error={position_error:.3f} m yaw_error={yaw_error:.4f} rad"
        )
        self.assertGreater(displacement, 2.0, "rover did not complete the scripted path")
        self.assertLess(position_error, MAX_POSITION_ERROR_M)
        self.assertLess(yaw_error, MAX_YAW_ERROR_RAD)
