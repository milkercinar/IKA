"""MVP R6 headless LiDAR-inertial mapping test (ROS contract 1.4.0).

Checks that lio_map_bridge alone publishes map -> odom from GLIM, that
/localization/pose and the level /sensors/lidar/scan match the contract, and
that after a scripted square drive the map-frame pose agrees with the test-only
Gazebo ground truth within thresholds fixed before the run, and /mapping/points
arrives in `map` (EXP_SLAM_001 LIO slice, workspaces/rover_core/experiments).
"""

import math
import os
import time
import unittest
import uuid

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseWithCovarianceStamped, Twist
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from nav_msgs.msg import Odometry
import pytest
import rclpy
from rclpy.qos import QoSProfile, ReliabilityPolicy, qos_profile_sensor_data
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import LaserScan, PointCloud2
from tf2_msgs.msg import TFMessage

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

RELIABLE = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
# EXP_SLAM_001 (LIO slice) thresholds, fixed before the run: a ~12 m square with
# four ~95 degree in-place turns inside the clear start zone.
MAX_POSITION_ERROR_M = 0.20
MAX_YAW_ERROR_RAD = 0.07
MIN_MAP_POINTS = 1000
# (sim seconds, linear m/s, angular rad/s)
SIDE = (6.0, 0.5, 0.0)
TURN = (3.0, 0.0, 0.55)
SCRIPT = [SIDE, TURN, SIDE, TURN, SIDE, TURN, SIDE]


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


def planar(pose):
    return pose.position.x, pose.position.y, yaw_of(pose.orientation)


def relative(start, end):
    """Pose change from start to end expressed in the start frame."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    c, s = math.cos(-start[2]), math.sin(-start[2])
    dyaw = math.atan2(math.sin(end[2] - start[2]), math.cos(end[2] - start[2]))
    return c * dx - s * dy, s * dx + c * dy, dyaw


class TestLioMapping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r6_mapping_probe")
        cls.truth = None
        cls.poses = []
        cls.scans = []
        cls.maps = []
        cls.map_edges = []
        cls.sim_time = 0.0
        node = cls.node
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls._on_truth, 10)
        node.create_subscription(PoseWithCovarianceStamped, "/localization/pose", cls.poses.append, RELIABLE)
        node.create_subscription(LaserScan, "/sensors/lidar/scan", cls.scans.append, qos_profile_sensor_data)
        node.create_subscription(PointCloud2, "/mapping/points", cls.maps.append, qos_profile_sensor_data)
        node.create_subscription(Clock, "/clock", cls._on_clock, 10)
        node.create_subscription(TFMessage, "/tf", cls._on_tf, 10)
        cls.cmd_pub = node.create_publisher(Twist, "/cmd_vel", RELIABLE)
        cls.spin_until(
            lambda: cls.truth is not None and cls.poses and cls.scans and cls.map_edges and cls.sim_time > 5.0, 180
        )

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
        cls.map_edges.extend(
            (t.header.frame_id, t.child_frame_id)
            for t in msg.transforms
            if "map" in (t.header.frame_id, t.child_frame_id) or t.child_frame_id == "odom"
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

    def test_1_lio_map_bridge_owns_map_to_odom(self):
        self.assertTrue(self.map_edges, "no map -> odom transform observed")
        self.assertEqual(set(self.map_edges), {("map", "odom")})
        publishers = {p.node_name for p in self.node.get_publishers_info_by_topic("/tf")}
        self.assertEqual(publishers, {"robot_state_publisher", "local_ekf", "lio_map_bridge"})
        # GLIM's own TF stays private.
        glim_tf = {p.node_name for p in self.node.get_publishers_info_by_topic("/glim_ros/tf")}
        self.assertEqual(glim_tf, {"glim_ros"})

    def test_2_localization_pose_contract(self):
        self.assertEqual({p.header.frame_id for p in self.poses}, {"map"})
        publishers = self.node.get_publishers_info_by_topic("/localization/pose")
        self.assertEqual([p.node_name for p in publishers], ["lio_map_bridge"])
        self.assertEqual(publishers[0].qos_profile.reliability, ReliabilityPolicy.RELIABLE)

    def test_3_scan_is_level_base_link_slice_with_rear_blind_zone(self):
        scan = self.scans[-1]
        self.assertEqual(scan.header.frame_id, "base_link")
        publishers = self.node.get_publishers_info_by_topic("/sensors/lidar/scan")
        self.assertEqual([p.node_name for p in publishers], ["pointcloud_to_laserscan"])
        self.assertEqual(publishers[0].qos_profile.reliability, ReliabilityPolicy.BEST_EFFORT)
        # Directly behind the dome-forward LiDAR nothing is observed: +inf, never "free".
        rear = [
            r for i, r in enumerate(scan.ranges)
            if abs(math.atan2(math.sin(scan.angle_min + i * scan.angle_increment), math.cos(scan.angle_min + i * scan.angle_increment))) > 2.8
        ]
        self.assertTrue(rear and all(math.isinf(r) for r in rear))

    def test_4_map_pose_tracks_truth_and_map_is_published(self):
        truth_start, pose_start = planar(self.truth.pose.pose), planar(self.poses[-1].pose.pose)
        for step in SCRIPT:
            self.drive_for(*step)
        self.wait_sim(2.0)
        truth = relative(truth_start, planar(self.truth.pose.pose))
        pose = relative(pose_start, planar(self.poses[-1].pose.pose))
        position_error = math.hypot(pose[0] - truth[0], pose[1] - truth[1])
        yaw_error = abs(math.atan2(math.sin(pose[2] - truth[2]), math.cos(pose[2] - truth[2])))
        print(
            f"EXP_SLAM_001 lio slice truth={truth} map_pose={pose} "
            f"position_error={position_error:.3f} m yaw_error={yaw_error:.4f} rad",
            flush=True,
        )
        self.assertGreater(math.hypot(truth[0], truth[1]) + abs(truth[2]), 0.5, "rover did not move")
        self.assertLess(position_error, MAX_POSITION_ERROR_M)
        self.assertLess(yaw_error, MAX_YAW_ERROR_RAD)

        self.spin_until(lambda: self.maps, 120)
        self.assertTrue(self.maps, "no /mapping/points received")
        self.assertEqual(self.maps[-1].header.frame_id, "map")
        self.assertGreater(self.maps[-1].width * self.maps[-1].height, MIN_MAP_POINTS)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info):
        # Gazebo may exit with SIGINT codes; only flag crashes (negative, not -2/-15).
        for info in proc_info:
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
