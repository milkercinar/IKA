"""Unit tests for the synthetic ground-detector model (no Gazebo needed)."""

import importlib.util
import math
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import pytest
import rclpy
from rclpy.parameter import Parameter
from rover_interfaces.msg import GroundDetectorReading
import yaml

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "synthetic_ground_detector.py"
spec = importlib.util.spec_from_file_location("synthetic_ground_detector", SCRIPT)
detector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(detector)

SHARE = Path(get_package_share_directory("rover_simulation"))
TARGETS_FILE = SHARE / "config" / "synthetic_ground_targets.yaml"
DIMS_FILE = Path(get_package_share_directory("rover_description")) / "config" / "sandbox_dimensions.yaml"


def test_scenario_is_labeled_test_only_ground_truth():
    scenario = yaml.safe_load(TARGETS_FILE.read_text())
    assert scenario["status"] == "simulation_only_test_ground_truth"
    ids = [t["id"] for t in scenario["targets"]]
    assert len(ids) == len(set(ids))
    cfg = scenario["detector"]
    # Baseline runs are clean; fault injection must be opted into explicitly.
    assert cfg["dropout_probability"] == cfg["false_spike_probability"] == cfg["degraded_probability"] == 0.0


def test_rotate_yaw_quarter_turn():
    s = math.sqrt(0.5)
    assert detector.rotate((0.0, 0.0, s, s), (1.0, 0.0, 0.0)) == pytest.approx((0.0, 1.0, 0.0), abs=1e-12)


def test_response_peaks_on_target_and_decays():
    targets = [{"x": 1.0, "y": 2.0, "sigma_m": 0.25, "peak": 0.8}]
    assert detector.target_response(1.0, 2.0, targets) == pytest.approx(0.8)
    assert detector.target_response(1.25, 2.0, targets) == pytest.approx(0.8 * math.exp(-0.5))
    assert detector.target_response(3.0, 2.0, targets) < 1e-6


@pytest.fixture
def node():
    rclpy.init()
    instance = detector.SyntheticGroundDetector(
        parameter_overrides=[
            Parameter("targets_file", value=str(TARGETS_FILE)),
            Parameter("dimensions_file", value=str(DIMS_FILE)),
        ]
    )
    yield instance
    instance.destroy_node()
    rclpy.shutdown()


def capture(node):
    published = []
    node.reading_pub.publish = published.append
    return published


def test_missing_pose_reports_fault_not_no_indication(node):
    published = capture(node)
    node.publish_reading()
    assert len(published) == 1
    reading = published[0]
    assert reading.health == GroundDetectorReading.HEALTH_FAULT
    assert reading.signal_quality == 0.0
    assert reading.header.frame_id == "ground_detector_link"


def test_mount_offset_and_signal_over_target(node):
    published = capture(node)
    target = node.targets[0]
    mount_x = node.mount[0]
    node.pose = ((target["x"] - mount_x, target["y"], 0.12), (0.0, 0.0, 0.0, 1.0))
    node.pose_stamp = node.get_clock().now()
    node.cfg["noise_stddev"] = 0.0
    node.publish_reading()
    reading = published[0]
    assert reading.health == GroundDetectorReading.HEALTH_OK
    assert reading.normalized_signal == pytest.approx(min(1.0, target["peak"]), abs=1e-6)


def test_fault_injection_dropout_and_degraded(node):
    published = capture(node)
    node.pose = ((0.0, 0.0, 0.12), (0.0, 0.0, 0.0, 1.0))
    node.pose_stamp = node.get_clock().now()
    node.cfg["dropout_probability"] = 1.0
    node.publish_reading()
    assert published == []
    node.cfg["dropout_probability"] = 0.0
    node.cfg["degraded_probability"] = 1.0
    node.publish_reading()
    assert published[0].health == GroundDetectorReading.HEALTH_DEGRADED
    assert published[0].signal_quality == pytest.approx(node.cfg["degraded_quality"])


def test_force_degraded_parameter_degrades_every_reading(node):
    from rclpy.parameter import Parameter
    published = capture(node)
    node.pose = ((0.0, 0.0, 0.12), (0.0, 0.0, 0.0, 1.0))
    node.pose_stamp = node.get_clock().now()
    node.set_parameters([Parameter("force_degraded", value=True)])
    node.publish_reading()
    assert published[-1].health == GroundDetectorReading.HEALTH_DEGRADED
    node.set_parameters([Parameter("force_degraded", value=False)])
    node.publish_reading()
    assert published[-1].health == GroundDetectorReading.HEALTH_OK


def test_force_silent_parameter_stops_every_reading(node):
    from rclpy.parameter import Parameter
    published = capture(node)
    node.pose = ((0.0, 0.0, 0.12), (0.0, 0.0, 0.0, 1.0))
    node.pose_stamp = node.get_clock().now()
    node.set_parameters([Parameter("force_silent", value=True)])
    node.publish_reading()
    assert published == []
    assert node.last_health == GroundDetectorReading.HEALTH_UNKNOWN
    node.set_parameters([Parameter("force_silent", value=False)])
    node.publish_reading()
    assert published[-1].health == GroundDetectorReading.HEALTH_OK
