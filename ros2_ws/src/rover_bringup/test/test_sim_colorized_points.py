"""MVP R15 headless check of the core colorized 3D output in the canonical bringup (EXP_COLOR_001).

sim.launch.py colorized_points:=true starts the AI colorizer (rover_perception,
owner İlker) next to GLIM. This Rover Core test checks the integration, not the
colorization math (EXP_FUSION_001..004 measure that): one publisher on the
contract topic with the contract type/QoS/frame/fields, the scan time kept,
points only inside the front camera's view, and the map-frame geometry of a
known world object (obstacle_box_large, 1 x 1 x 1 m at world (6, 2), brown
material) while the rover stands and while it turns in place, and that the map
frame starts with the rover's true heading (EXP_SLAM_004). Thresholds are
fixed here before the run. The test reads world ground truth (test code).
Simulation TF/intrinsics only: no calibration claim.
"""

import importlib.util
import math
import os
import statistics
import time
import unittest
import uuid

from geometry_msgs.msg import Twist
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from ament_index_python.packages import get_package_share_directory
from nav_msgs.msg import Odometry
import numpy as np
import pytest
import rclpy
from rclpy.qos import QoSProfile, ReliabilityPolicy, qos_profile_sensor_data
from rosgraph_msgs.msg import Clock
from rclpy.time import Time
from sensor_msgs.msg import PointCloud2, PointField
import tf2_ros

_SHUTDOWN_SPEC = importlib.util.spec_from_file_location(
    "shutdown_checks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shutdown_checks.py"))
shutdown_checks = importlib.util.module_from_spec(_SHUTDOWN_SPEC)
_SHUTDOWN_SPEC.loader.exec_module(shutdown_checks)

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

TOPIC = "/perception/lidar/colorized_points"
RELIABLE = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
MIN_CLOUDS = 10                   # per phase
MIN_POINTS = 1000                 # per cloud
MIN_SCAN_STAMP_SHARE = 0.95       # colorized stamps that equal a received /sensors/lidar/points stamp
CAMERA_X_M = 0.64                 # camera_front_link x in sandbox_dimensions.yaml (bearing origin only)
MAX_BEARING_DEG = 47.0            # 90 deg HFOV + margin
MIN_IN_VIEW_SHARE = 0.99
BOX = (5.5, 6.5, 1.5, 2.5)        # obstacle_box_large footprint in world = map (spawn at the origin)
BOX_NEAR_M = 1.5                  # elevated points this close to the box centre are judged
BOX_Z_M = (0.1, 0.7)              # map z (map origin at the spawn base_link height, 0.12 m above ground)
BOX_TOL_M = 0.15
MIN_BOX_POINTS = 50               # per phase
MIN_ON_BOX_SHARE = 0.90
MIN_BROWN_SHARE = 0.80            # on-box points with red > blue + 10 (material 0.6 0.3 0.2)
MAX_MAP_YAW_ERR_RAD = 0.005      # standing rover: map -> base_link yaw vs truth (EXP_SLAM_004, GLIM NAIVE start)
TURN_RAD_S = 0.3
TURN_SIM_S = 1.5                  # ~25 deg left, then back

TEARDOWN_ABORTS = ("feedback publisher is invalid", "failed to publish message: failed to publish data")


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")
        ),
        launch_arguments={"headless": "true", "colorized_points": "true"}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


def yaw_of(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def decode(msg):
    """x, y, z float32 and packed rgb -> (N, 3) xyz and (N, 3) uint8 rgb."""
    step = msg.point_step
    raw = np.frombuffer(bytes(msg.data), dtype=np.uint8).reshape(-1, step)
    xyz = raw[:, 0:12].copy().view(np.float32).reshape(-1, 3)
    packed = raw[:, 12:16].copy().view(np.uint32).reshape(-1)
    rgb = np.stack([(packed >> 16) & 0xFF, (packed >> 8) & 0xFF, packed & 0xFF], axis=1).astype(np.uint8)
    return xyz, rgb


class TestColorizedPoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = node = rclpy.create_node("r15_colorized_probe")
        cls.truth = None
        cls.sim_time = 0.0
        cls.clouds = []       # (wall, sim time, msg, pose at receipt)
        cls.scan_stamps = set()
        cls.phase = "warmup"
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 10)
        node.create_subscription(Clock, "/clock", cls.on_clock, 10)
        node.create_subscription(PointCloud2, "/sensors/lidar/points", cls.on_scan, qos_profile_sensor_data)
        node.create_subscription(PointCloud2, TOPIC, cls.on_cloud, qos_profile_sensor_data)
        cls.cmd_pub = node.create_publisher(Twist, "/cmd_vel", RELIABLE)
        cls.tf_buffer = tf2_ros.Buffer()
        cls.tf_listener = tf2_ros.TransformListener(cls.tf_buffer, node)
        cls.map_yaw_errors = []  # (phase, map -> base_link yaw - truth yaw) per cloud
        assert cls.spin_until(lambda: cls.truth is not None and cls.sim_time > 1.0, 240), "simulation did not start"
        assert cls.spin_until(lambda: cls.clouds, 300), f"no message on {TOPIC}"
        cls.started = (time.monotonic(), cls.sim_time)

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def on_truth(cls, msg):
        cls.truth = msg

    @classmethod
    def on_clock(cls, msg):
        cls.sim_time = msg.clock.sec + msg.clock.nanosec * 1e-9

    @classmethod
    def on_scan(cls, msg):
        cls.scan_stamps.add((msg.header.stamp.sec, msg.header.stamp.nanosec))

    @classmethod
    def on_cloud(cls, msg):
        p = cls.truth.pose.pose if cls.truth else None
        pose = (p.position.x, p.position.y, yaw_of(p.orientation)) if p else None
        cls.clouds.append((cls.phase, msg, pose))
        if pose is None:
            return
        try:
            tf = cls.tf_buffer.lookup_transform("map", "base_link", Time())
        except tf2_ros.TransformException:
            return
        err = yaw_of(tf.transform.rotation) - pose[2]
        cls.map_yaw_errors.append((cls.phase, math.atan2(math.sin(err), math.cos(err))))

    @classmethod
    def spin_until(cls, predicate, wall_timeout):
        deadline = time.monotonic() + wall_timeout
        while time.monotonic() < deadline and not predicate():
            rclpy.spin_once(cls.node, timeout_sec=0.05)
        return bool(predicate())

    def run_phase(self, name, sim_seconds, angular=0.0):
        self.__class__.phase = name
        cmd = Twist()
        cmd.angular.z = angular
        end = self.sim_time + sim_seconds
        deadline = time.monotonic() + 20 * sim_seconds + 60
        while self.sim_time < end and time.monotonic() < deadline:
            if angular:
                self.cmd_pub.publish(cmd)
            self.spin_until(lambda: False, 0.05)
        self.__class__.phase = "between"
        self.spin_until(lambda: False, 2.0)  # watchdog stop before the next phase

    def box_metrics(self, phase):
        cx, cy = (BOX[0] + BOX[1]) / 2, (BOX[2] + BOX[3]) / 2
        near, on, brown = 0, 0, 0
        reds = []
        for ph, msg, _ in self.clouds:
            if ph != phase:
                continue
            xyz, rgb = decode(msg)
            sel = (np.hypot(xyz[:, 0] - cx, xyz[:, 1] - cy) <= BOX_NEAR_M) & (xyz[:, 2] >= BOX_Z_M[0]) & \
                  (xyz[:, 2] <= BOX_Z_M[1])
            inside = sel & (xyz[:, 0] >= BOX[0] - BOX_TOL_M) & (xyz[:, 0] <= BOX[1] + BOX_TOL_M) & \
                (xyz[:, 1] >= BOX[2] - BOX_TOL_M) & (xyz[:, 1] <= BOX[3] + BOX_TOL_M)
            near += int(sel.sum())
            on += int(inside.sum())
            box_rgb = rgb[inside].astype(int)
            brown += int((box_rgb[:, 0] > box_rgb[:, 2] + 10).sum())
            reds.extend(map(tuple, box_rgb[:200]))
        median = tuple(int(statistics.median(c)) for c in zip(*reds)) if reds else None
        return near, on, brown, median

    def test_colorized_output_in_the_canonical_bringup(self):
        self.run_phase("static", 20.0)
        self.run_phase("turn", TURN_SIM_S, TURN_RAD_S)   # left ...
        self.run_phase("turn", TURN_SIM_S, -TURN_RAD_S)  # ... and back
        wall = time.monotonic() - self.started[0]
        sim = self.sim_time - self.started[1]
        counts = {ph: sum(1 for c in self.clouds if c[0] == ph) for ph in ("static", "turn")}
        print(f"EXP_COLOR_001: clouds per phase {counts}, total {len(self.clouds)}; sim {sim:.1f} s in "
              f"{wall:.1f} s wall (RTF {sim / max(wall, 1e-6):.2f})", flush=True)

        # C0 (EXP_SLAM_004): the map frame starts with the rover's true heading. The box geometry
        # below is judged in world coordinates, so a start-up map heading error moves it (0.03 rad
        # at ~6 m is ~0.18 m, more than BOX_TOL_M).
        standing = [e for ph, e in self.map_yaw_errors if ph == "static"]
        print(f"EXP_SLAM_004: standing map yaw error vs truth min {min(standing, default=float('nan')):+.4f} "
              f"max {max(standing, default=float('nan')):+.4f} rad over {len(standing)} clouds", flush=True)
        self.assertGreaterEqual(len(standing), MIN_CLOUDS)
        self.assertLessEqual(max(abs(e) for e in standing), MAX_MAP_YAW_ERR_RAD)

        # C1: one publisher, the contract type and QoS.
        infos = self.node.get_publishers_info_by_topic(TOPIC)
        print(f"EXP_COLOR_001: publishers {[(i.node_name, i.topic_type) for i in infos]}", flush=True)
        self.assertEqual(len(infos), 1)
        self.assertEqual(infos[0].node_name, "perception_colorizer")
        self.assertEqual(infos[0].topic_type, "sensor_msgs/msg/PointCloud2")
        self.assertEqual(infos[0].qos_profile.reliability, ReliabilityPolicy.BEST_EFFORT)

        # C2: frame, fields, size.
        self.assertGreaterEqual(counts["static"], MIN_CLOUDS)
        self.assertGreaterEqual(counts["turn"], 2)
        sizes = []
        for _, msg, _ in self.clouds:
            self.assertEqual(msg.header.frame_id, "map")
            self.assertEqual([(f.name, f.offset, f.datatype) for f in msg.fields],
                             [("x", 0, PointField.FLOAT32), ("y", 4, PointField.FLOAT32),
                              ("z", 8, PointField.FLOAT32), ("rgb", 12, PointField.FLOAT32)])
            self.assertEqual(msg.point_step, 16)
            sizes.append(msg.width * msg.height)
        print(f"EXP_COLOR_001: points per cloud min {min(sizes)} median {int(statistics.median(sizes))}",
              flush=True)
        self.assertGreaterEqual(min(sizes), MIN_POINTS)

        # C3: the scan time is kept (colours are not re-stamped to the image time).
        stamps = [(m.header.stamp.sec, m.header.stamp.nanosec) for _, m, _ in self.clouds]
        share = sum(s in self.scan_stamps for s in stamps) / len(stamps)
        print(f"EXP_COLOR_001: colorized stamps equal to a scan stamp {share:.3f}", flush=True)
        self.assertGreaterEqual(share, MIN_SCAN_STAMP_SHARE)

        # C4: standing still, every point is inside the front camera's horizontal view.
        in_view, total = 0, 0
        for ph, msg, pose in self.clouds:
            if ph != "static" or pose is None:
                continue
            x0, y0, yaw = pose
            cx, cy = x0 + CAMERA_X_M * math.cos(yaw), y0 + CAMERA_X_M * math.sin(yaw)
            xyz, _ = decode(msg)
            bearing = np.degrees(np.arctan2(xyz[:, 1] - cy, xyz[:, 0] - cx) - yaw)
            bearing = (bearing + 180.0) % 360.0 - 180.0
            in_view += int((np.abs(bearing) <= MAX_BEARING_DEG).sum())
            total += len(bearing)
        print(f"EXP_COLOR_001: static points inside the camera view {in_view / max(total, 1):.4f}", flush=True)
        self.assertGreaterEqual(in_view / max(total, 1), MIN_IN_VIEW_SHARE)

        # C5/C6: a known object stays where it is in map while the rover stands and turns, and is
        # coloured with its material.
        for phase in ("static", "turn"):
            near, on, brown, median = self.box_metrics(phase)
            print(f"EXP_COLOR_001: box {phase}: elevated near {near}, on box {on} "
                  f"({on / max(near, 1):.3f}), brown {brown / max(on, 1):.3f}, median rgb {median}", flush=True)
            self.assertGreaterEqual(near, MIN_BOX_POINTS, phase)
            self.assertGreaterEqual(on / near, MIN_ON_BOX_SHARE, phase)
            self.assertGreaterEqual(brown / max(on, 1), MIN_BROWN_SHARE, phase)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        for info in proc_info:
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
