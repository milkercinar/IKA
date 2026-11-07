"""MVP R3 headless sensor contract test.

Starts sim.launch.py headless with a test scenario that places an inert target
under the ground detector, then checks every R3 sensor stream against
compatibility/topic_contract.yaml (name, type, frame, publisher QoS, sim-time
stamps), that no alias topics exist, that time-dependent nodes use sim time and
that the synthetic detector reports a healthy high signal over the target.
"""

import os
import subprocess
import tempfile
import time
import unittest
import uuid

from ament_index_python.packages import get_package_share_directory
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
import pytest
import rclpy
from rclpy.qos import ReliabilityPolicy
from rclpy.qos import qos_profile_sensor_data
from rosidl_runtime_py.utilities import get_message
from rover_interfaces.msg import GroundDetectorReading
import yaml

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

SIM_SHARE = get_package_share_directory("rover_simulation")
DESCRIPTION_SHARE = get_package_share_directory("rover_description")


def load(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as stream:
        return yaml.safe_load(stream)


CONTRACT = load(SIM_SHARE, "contract", "topic_contract.yaml")["topics"]
QOS = load(SIM_SHARE, "contract", "qos_profiles.yaml")["profiles"]
R3_TOPICS = [
    "lidar_points",
    "imu_data",
    "gnss_fix",
    "camera_front_image",
    "camera_front_info",
    "ground_detector_reading",
    "ground_detector_status",
]
# /diagnostics: robot_localization's diagnostic_updater always creates it (R5);
# like /rosout it is ROS infrastructure, not a contract stream.
INFRASTRUCTURE_TOPICS = {
    "/clock", "/tf", "/tf_static", "/robot_description", "/parameter_events", "/rosout", "/diagnostics",
}
SPAWN_X = 2.0
MOUNT_X = load(DESCRIPTION_SHARE, "config", "sandbox_dimensions.yaml")["sensor_mounts"]["ground_detector_link"]["xyz"][0]

scenario = load(SIM_SHARE, "config", "synthetic_ground_targets.yaml")
scenario["scenario_id"] = "test_target_under_detector"
scenario["targets"] = [{"id": "under", "x": SPAWN_X + MOUNT_X, "y": 0.0, "sigma_m": 0.25, "peak": 0.9}]
TARGETS_FILE = os.path.join(tempfile.mkdtemp(prefix="ika_r3_"), "targets.yaml")
with open(TARGETS_FILE, "w", encoding="utf-8") as stream:
    yaml.safe_dump(scenario, stream)


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")
        ),
        launch_arguments={"headless": "true", "x": str(SPAWN_X), "targets_file": TARGETS_FILE}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


class TestSimulatedSensors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r3_sensor_probe")
        cls.samples = {}
        cls.subscriptions = []
        for key in R3_TOPICS:
            spec = CONTRACT[key]
            cls.samples[key] = []
            cls.subscriptions.append(
                cls.node.create_subscription(
                    get_message(spec["type"]),
                    spec["name"],
                    lambda msg, key=key: cls.samples[key].append(msg),
                    qos_profile_sensor_data,
                )
            )
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline and any(len(v) < 3 for v in cls.samples.values()):
            rclpy.spin_once(cls.node, timeout_sec=0.2)

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    def test_1_every_r3_topic_publishes(self):
        missing = [CONTRACT[k]["name"] for k, v in self.samples.items() if len(v) < 3]
        self.assertEqual(missing, [])

    def test_2_types_and_frames_match_contract(self):
        types = dict(self.node.get_topic_names_and_types())
        for key in R3_TOPICS:
            spec = CONTRACT[key]
            self.assertEqual(types.get(spec["name"]), [spec["type"]], spec["name"])
            frames = {msg.header.frame_id for msg in self.samples[key]}
            self.assertEqual(frames, {spec["frame"]}, spec["name"])

    def test_3_publisher_qos_matches_profile(self):
        for key in R3_TOPICS:
            spec = CONTRACT[key]
            expected = QOS[spec["qos"]]["reliability"]
            publishers = self.node.get_publishers_info_by_topic(spec["name"])
            self.assertEqual(len(publishers), 1, spec["name"])
            reliability = publishers[0].qos_profile.reliability
            want = ReliabilityPolicy.BEST_EFFORT if expected == "best_effort" else ReliabilityPolicy.RELIABLE
            self.assertEqual(reliability, want, spec["name"])

    def test_4_stamps_are_sim_time(self):
        for key in R3_TOPICS:
            stamp = self.samples[key][-1].header.stamp
            # Sim time starts near zero; wall-clock stamps would be ~1.7e9 s.
            self.assertLess(stamp.sec, 100000, CONTRACT[key]["name"])

    def test_5_no_alias_topics(self):
        # Only published topics can be aliases; subscription-only names such as
        # robot_state_publisher's /joint_states input carry no data.
        allowed = {spec["name"] for spec in CONTRACT.values()} | INFRASTRUCTURE_TOPICS
        unexpected = [
            name
            for name, _ in self.node.get_topic_names_and_types()
            if name not in allowed
            and not name.startswith("/sim/")
            # GLIM internals, private by ADR 2026-11-04 (ROS 1.4.0); only lio_map_bridge consumes them.
            and not name.startswith("/glim_ros/")
            # Own-body-filtered cloud, private by ADR 2026-11-07 R7; only pointcloud_to_laserscan consumes it.
            and not name.startswith("/lidar_self_filter/")
            and self.node.count_publishers(name) > 0
        ]
        self.assertEqual(unexpected, [])

    def test_6_time_dependent_nodes_use_sim_time(self):
        for node in (
            "/robot_state_publisher",
            "/synthetic_ground_detector",
            "/sim_imu_adapter",
            "/local_ekf",
            "/glim_ros",
            "/lio_map_bridge",
            "/pointcloud_to_laserscan",
            "/lidar_self_filter",
        ):
            result = subprocess.run(
                ["ros2", "param", "get", node, "use_sim_time"], capture_output=True, text=True, timeout=20
            )
            self.assertIn("True", result.stdout, node + result.stderr)

    def test_7_detector_reports_target_under_head(self):
        readings = self.samples["ground_detector_reading"]
        self.assertTrue(all(r.health == GroundDetectorReading.HEALTH_OK for r in readings[-3:]))
        self.assertTrue(all(r.source_mode == "gazebo" for r in readings))
        mean = sum(r.normalized_signal for r in readings[-3:]) / 3
        self.assertGreater(mean, 0.6)
