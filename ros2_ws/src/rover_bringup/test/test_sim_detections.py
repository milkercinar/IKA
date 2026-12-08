"""MVP R11 bringup gate for the front-camera detector (sim.launch.py detections:=true).

ADR 2026-11-24 "R11/R15 Algılama": the detector starts only when onnxruntime is
importable and the model card's ONNX file exists under $IKA_DATA_ROOT
(ai/tools/fetch_models.sh); otherwise the simulation still starts and the launch
log says why. The test expects whichever case this machine is in:
- runtime or model missing: the simulation clock advances, the launch log carries
  the "detector is NOT started" reason, and no /perception_detector node exists;
- both present: /perception_detector runs and /perception/detections publishes
  vision_msgs/Detection2DArray in the front camera optical frame.
Simulation evidence only: no detection-performance claim.
"""

import importlib.util
import os
import time
import unittest
import uuid

from ament_index_python.packages import get_package_share_directory
import launch
from launch.actions import IncludeLaunchDescription
import launch.logging
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
import pytest
import rclpy
from rosgraph_msgs.msg import Clock
from vision_msgs.msg import Detection2DArray

_SHUTDOWN_SPEC = importlib.util.spec_from_file_location(
    "shutdown_checks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shutdown_checks.py"))
shutdown_checks = importlib.util.module_from_spec(_SHUTDOWN_SPEC)
_SHUTDOWN_SPEC.loader.exec_module(shutdown_checks)

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

ONNX_FINETUNED = ("experiments", "EXP_AI_009", "onnx", "rfdetr-nano.onnx")  # rover_perception detections.launch.py
DATA_ROOT = os.environ.get("IKA_DATA_ROOT", os.path.expanduser("~/ika_data"))
RUNTIME = importlib.util.find_spec("onnxruntime") is not None
MODEL = os.path.isfile(os.path.join(DATA_ROOT, *ONNX_FINETUNED))
EXPECT_DETECTOR = RUNTIME and MODEL
SKIP_REASON = "detections:=true but the detector is NOT started"
CLOCK_WALL_S = 120.0
DETECTIONS_WALL_S = 120.0


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")),
        launch_arguments={"headless": "true", "detections": "true"}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


class TestDetectionsGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r11_detections_probe")
        cls.clocks, cls.detections = [], []
        cls.node.create_subscription(Clock, "/clock", cls.clocks.append, 10)
        cls.node.create_subscription(Detection2DArray, "/perception/detections", cls.detections.append, 10)

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    def spin_until(self, predicate, wall_timeout):
        deadline = time.monotonic() + wall_timeout
        while time.monotonic() < deadline and not predicate():
            rclpy.spin_once(self.node, timeout_sec=0.1)
        return bool(predicate())

    def detector_running(self):
        return "perception_detector" in self.node.get_node_names()

    @staticmethod
    def launch_log():
        """LogInfo goes to the launch logger (this process), not to a process output."""
        path = os.path.join(launch.logging.launch_config.log_dir, "launch.log")
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()

    def test_simulation_runs_and_the_detector_follows_its_prerequisites(self):
        print(f"R11 detections gate: onnxruntime {RUNTIME}, model {MODEL} ({DATA_ROOT}); expect detector "
              f"{EXPECT_DETECTOR}", flush=True)
        self.assertTrue(self.spin_until(lambda: len(self.clocks) >= 20, CLOCK_WALL_S), "simulation clock not running")
        if EXPECT_DETECTOR:
            self.assertTrue(self.spin_until(lambda: self.detections, DETECTIONS_WALL_S), "no /perception/detections")
            self.assertTrue(self.detector_running())
            self.assertEqual(self.detections[-1].header.frame_id, "camera_front_optical_frame")
        else:
            self.spin_until(lambda: False, 10.0)
            reason = [line for line in self.launch_log().splitlines() if SKIP_REASON in line]
            print(f"R11 detections gate: {reason[-1] if reason else 'no reason logged'}", flush=True)
            self.assertTrue(reason, "the launch log does not say why the detector did not start")
            self.assertFalse(self.detector_running(), "detector started without its prerequisites")
            self.assertEqual(self.detections, [])
            first, last = self.clocks[0].clock, self.clocks[-1].clock
            self.assertGreater(last.sec + last.nanosec * 1e-9, first.sec + first.nanosec * 1e-9)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        for info in proc_info:
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
