"""MVP R2 headless simulation smoke test.

Starts sim.launch.py headless in an isolated Gazebo partition and checks: the
world runs with exactly one advancing /clock, exactly one rover entity is
spawned under the profile name, the rigid track links survive SDF conversion,
the rover rests at the sandbox height, and robot_state_publisher publishes the
canonical static TF on sim time.
"""

import importlib.util
import os
import re
import subprocess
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
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rosgraph_msgs.msg import Clock
from tf2_msgs.msg import TFMessage
import yaml

_SHUTDOWN_SPEC = importlib.util.spec_from_file_location(
    "shutdown_checks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shutdown_checks.py"))
shutdown_checks = importlib.util.module_from_spec(_SHUTDOWN_SPEC)
_SHUTDOWN_SPEC.loader.exec_module(shutdown_checks)

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
ROVER_NAME = "ika-test-rover"
WORLD = "ika_survey_field"
# Isolate this test from any developer session on the same machine.
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = ROVER_NAME

DIMS = yaml.safe_load(
    open(
        os.path.join(
            get_package_share_directory("rover_description"), "config", "sandbox_dimensions.yaml"
        ),
        encoding="utf-8",
    )
)
EXPECTED_STATIC_EDGES = {
    ("base_link", "left_track"),
    ("base_link", "right_track"),
    ("base_link", "lidar_link"),
    ("base_link", "imu_link"),
    ("base_link", "gnss_link"),
    ("base_link", "camera_front_link"),
    ("base_link", "ground_detector_link"),
    ("camera_front_link", "camera_front_optical_frame"),
}


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")
        ),
        launch_arguments={"headless": "true"}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


def ign(*args: str, timeout: float = 15.0) -> str:
    result = subprocess.run(
        ["ign", *args], capture_output=True, text=True, timeout=timeout, env=os.environ.copy()
    )
    return result.stdout + result.stderr


def wait_for(predicate, timeout: float, interval: float = 0.5):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(interval)
    return predicate()


class TestSimulationSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r2_smoke_probe")

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    def spin_for(self, seconds: float):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            rclpy.spin_once(self.node, timeout_sec=0.1)

    def test_1_clock_advances_with_single_publisher(self):
        stamps = []
        sub = self.node.create_subscription(
            Clock, "/clock", lambda msg: stamps.append(msg.clock.sec + msg.clock.nanosec * 1e-9), 10
        )
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline and (len(stamps) < 2 or stamps[-1] - stamps[0] < 1.0):
            rclpy.spin_once(self.node, timeout_sec=0.2)
        self.node.destroy_subscription(sub)
        self.assertGreaterEqual(len(stamps), 2, "no /clock received")
        self.assertGreater(stamps[-1], stamps[0], "/clock is not advancing")
        publishers = self.node.get_publishers_info_by_topic("/clock")
        self.assertEqual(len(publishers), 1, [p.node_name for p in publishers])

    def test_2_exactly_one_rover_entity(self):
        def models():
            out = ign("model", "--list")
            return re.findall(r"^\s*-\s*(\S+)\s*$", out, flags=re.MULTILINE)

        names = wait_for(lambda: [m for m in models() if m == ROVER_NAME], timeout=60)
        self.assertEqual(names, [ROVER_NAME])

    def test_3_track_links_stay_separate(self):
        out = wait_for(
            lambda: (lambda o: o if "right_track" in o else "")(ign("model", "-m", ROVER_NAME, "-l")),
            timeout=30,
        )
        links = set(re.findall(r"- Name: (\S+)", out)) - {ROVER_NAME}
        self.assertTrue({"base_link", "left_track", "right_track"} <= links, out)

    def test_4_rover_rests_at_sandbox_height(self):
        rest_z = DIMS["tracked_base"]["base_link_height_above_ground_m"]

        def pose():
            out = ign("model", "-m", ROVER_NAME, "-p")
            rows = re.findall(r"\[([-\d.e]+) ([-\d.e]+) ([-\d.e]+)\]", out)
            return [tuple(float(v) for v in row) for row in rows] if len(rows) >= 2 else None

        self.spin_for(3.0)
        rows = wait_for(pose, timeout=30)
        self.assertIsNotNone(rows, "could not read rover pose")
        (x, y, z), (roll, pitch, _yaw) = rows[0], rows[1]
        self.assertAlmostEqual(z, rest_z, delta=0.02)
        self.assertLess(abs(x) + abs(y), 0.05)
        self.assertLess(abs(roll) + abs(pitch), 0.02)

    def test_5_static_tf_on_sim_time(self):
        edges = set()
        qos = QoSProfile(
            depth=10,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            reliability=ReliabilityPolicy.RELIABLE,
        )

        def collect(msg):
            for transform in msg.transforms:
                edges.add((transform.header.frame_id, transform.child_frame_id))

        sub = self.node.create_subscription(TFMessage, "/tf_static", collect, qos)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline and not EXPECTED_STATIC_EDGES <= edges:
            rclpy.spin_once(self.node, timeout_sec=0.2)
        self.node.destroy_subscription(sub)
        self.assertEqual(edges, EXPECTED_STATIC_EDGES)

        result = subprocess.run(
            ["ros2", "param", "get", "/robot_state_publisher", "use_sim_time"],
            capture_output=True, text=True, timeout=20,
        )
        self.assertIn("True", result.stdout, result.stdout + result.stderr)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        # Gazebo may exit with SIGINT codes; only flag crashes (negative, not -2/-15).
        for info in proc_info:
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")

    def test_no_gazebo_left_in_test_partition(self):
        """The Gazebo server must exit with the launch (2026-11-07: a shell wrapper left servers running)."""

        def leftovers():
            found = []
            for pid in filter(str.isdigit, os.listdir("/proc")):
                try:
                    with open(f"/proc/{pid}/cmdline", "rb") as stream:
                        cmdline = stream.read().replace(b"\0", b" ").decode(errors="replace")
                    with open(f"/proc/{pid}/environ", "rb") as stream:
                        environ = stream.read().split(b"\0")
                except OSError:
                    continue  # exited meanwhile or not ours
                if "gazebo" in cmdline and f"IGN_PARTITION={PARTITION}".encode() in environ:
                    found.append(f"{pid}: {cmdline[:120]}")
            return found

        deadline = time.monotonic() + 10.0
        while leftovers() and time.monotonic() < deadline:
            time.sleep(0.5)
        self.assertEqual(leftovers(), [], "Gazebo processes survived the launch shutdown")
