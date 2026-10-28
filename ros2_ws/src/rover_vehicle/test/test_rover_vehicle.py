"""Unit tests for rover_vehicle (watchdog, limits, odometry relay, status); no Gazebo."""

import importlib.util
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from diagnostic_msgs.msg import DiagnosticStatus
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import pytest
import rclpy
from rclpy.duration import Duration
from rclpy.parameter import Parameter
import yaml

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "rover_vehicle_node.py"
spec = importlib.util.spec_from_file_location("rover_vehicle_node", SCRIPT)
vehicle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vehicle)

MODEL_FILE = Path(get_package_share_directory("rover_description")) / "config" / "vehicle_model.yaml"
MODEL = yaml.safe_load(MODEL_FILE.read_text())


@pytest.fixture
def node():
    rclpy.init()
    instance = vehicle.RoverVehicle(
        parameter_overrides=[Parameter("vehicle_model_file", value=str(MODEL_FILE))]
    )
    instance.sent = []
    instance.actuator_pub.publish = instance.sent.append
    yield instance
    instance.destroy_node()
    rclpy.shutdown()


def twist(linear=0.0, angular=0.0):
    msg = Twist()
    msg.linear.x, msg.angular.z = linear, angular
    return msg


def test_model_is_simulation_only():
    assert MODEL["status"] == "simulation_only"
    assert MODEL["watchdog"]["command_timeout_s"] > 0


def test_no_command_yet_outputs_zero(node):
    node.drive()
    assert node.sent[-1] == Twist()
    assert node.stopped_by_watchdog


def test_fresh_command_is_clamped_to_limits(node):
    node.on_cmd(twist(linear=5.0, angular=-5.0))
    node.drive()
    out = node.sent[-1]
    assert out.linear.x == pytest.approx(MODEL["limits"]["max_linear_mps"])
    assert out.angular.z == pytest.approx(-MODEL["limits"]["max_angular_rps"])
    assert not node.stopped_by_watchdog


def test_stale_command_is_zeroed(node):
    node.on_cmd(twist(linear=0.5))
    timeout = MODEL["watchdog"]["command_timeout_s"]
    node.last_cmd_time = node.get_clock().now() - Duration(seconds=timeout + 0.1)
    node.drive()
    assert node.sent[-1] == Twist()
    assert node.stopped_by_watchdog


def test_odometry_relay_sets_contract_frames_and_covariance(node):
    relayed = []
    node.odom_pub.publish = relayed.append
    raw = Odometry()
    raw.header.frame_id = "ika-dev/odom"
    raw.child_frame_id = "ika-dev/base_link"
    node.on_odometry(raw)
    msg = relayed[0]
    assert (msg.header.frame_id, msg.child_frame_id) == ("odom", "base_link")
    diagonal = [msg.pose.covariance[i * 7] for i in range(6)]
    assert diagonal == pytest.approx(MODEL["odometry"]["pose_covariance_diagonal"])


def test_status_reports_missing_odometry_then_watchdog(node):
    statuses = []
    node.status_pub.publish = statuses.append
    node.battery_pub.publish = lambda msg: None
    node.publish_status()
    assert statuses[-1].status[0].level == DiagnosticStatus.ERROR
    node.odometry_seen = True
    node.drive()
    node.publish_status()
    assert statuses[-1].status[0].level == DiagnosticStatus.WARN


def test_unimplemented_physical_adapter_is_rejected():
    rclpy.init()
    try:
        with pytest.raises(RuntimeError):
            vehicle.RoverVehicle(
                parameter_overrides=[
                    Parameter("vehicle_model_file", value=str(MODEL_FILE)),
                    Parameter("adapter", value="physical"),
                ]
            )
    finally:
        rclpy.shutdown()
