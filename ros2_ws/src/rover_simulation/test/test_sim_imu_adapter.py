"""Unit tests for the simulated IMU covariance adapter (no Gazebo needed)."""

import importlib.util
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import pytest
import rclpy
from rclpy.parameter import Parameter
from sensor_msgs.msg import Imu
import yaml

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sim_imu_adapter.py"
spec = importlib.util.spec_from_file_location("sim_imu_adapter", SCRIPT)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)

MODELS_FILE = Path(get_package_share_directory("rover_description")) / "config" / "sensor_models.yaml"
IMU = yaml.safe_load(MODELS_FILE.read_text())["imu"]


@pytest.fixture
def node():
    rclpy.init()
    instance = adapter.SimImuAdapter(
        parameter_overrides=[Parameter("sensor_models_file", value=str(MODELS_FILE))]
    )
    instance.sent = []
    instance.imu_pub.publish = instance.sent.append
    yield instance
    instance.destroy_node()
    rclpy.shutdown()


def test_covariance_comes_from_sensor_models(node):
    raw = Imu()
    raw.header.frame_id = "imu_link"
    raw.angular_velocity.z = 0.3
    node.on_imu(raw)
    out = node.sent[0]
    assert out.header.frame_id == "imu_link"
    assert out.angular_velocity.z == 0.3
    cases = (
        (out.orientation_covariance, IMU["reported_orientation_stddev_rad"]),
        (out.angular_velocity_covariance, IMU["angular_velocity_noise_stddev_rad_s"]),
        (out.linear_acceleration_covariance, IMU["linear_acceleration_noise_stddev_m_s2"]),
    )
    for covariance, stddev in cases:
        assert [covariance[0], covariance[4], covariance[8]] == pytest.approx([stddev**2] * 3)
        assert [covariance[i] for i in (1, 2, 3, 5, 6, 7)] == [0.0] * 6
