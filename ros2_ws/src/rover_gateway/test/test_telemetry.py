"""Gateway telemetry slice: ROS messages -> schema-valid MQTT payloads (no broker, no ROS graph)."""

import math
from pathlib import Path

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav_msgs.msg import Odometry
import pytest
from sensor_msgs.msg import BatteryState

from rover_gateway import telemetry
from rover_gateway.contract import Contract, envelope

REPO = Path(__file__).resolve().parents[4]
ROVER_ID = "ika-test-rover"


class SourceTreeContract(Contract):
    """The repository files themselves (setup.py installs the same files)."""

    def __init__(self):
        import shutil
        import tempfile

        self.tmp = Path(tempfile.mkdtemp())
        shutil.copy(REPO / "compatibility" / "mqtt_contract.yaml", self.tmp)
        (self.tmp / "schemas").mkdir()
        for schema in (REPO / "interfaces" / "schemas").glob("*.schema.json"):
            shutil.copy(schema, self.tmp / "schemas")
        super().__init__(self.tmp, ROVER_ID)


@pytest.fixture(scope="module")
def contract():
    return SourceTreeContract()


def assert_valid(contract, key, data):
    message = envelope(ROVER_ID, data)
    assert contract.errors(contract[key], message) == []
    return message


def pose_msg(x=1.25, y=-2.5, yaw=0.5, frame="map"):
    msg = PoseWithCovarianceStamped()
    msg.header.frame_id = frame
    msg.pose.pose.position.x, msg.pose.pose.position.y = x, y
    msg.pose.pose.orientation.z, msg.pose.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
    return msg


def vehicle_status(level=DiagnosticStatus.OK, **values):
    defaults = {"watchdog_stopped": "False", "lidar_interlock_stopped": "False"}
    defaults.update({k: str(v) for k, v in values.items()})
    status = DiagnosticStatus(level=level, name="rover_vehicle", message="test")
    status.values = [KeyValue(key=k, value=v) for k, v in defaults.items()]
    return DiagnosticArray(status=[status])


def test_topic_paths_use_rover_id(contract):
    assert contract["telemetry_pose"].path == f"rover/{ROVER_ID}/telemetry/pose"
    assert contract["telemetry_status"].retain is True


def test_pose_is_local_map_and_schema_valid(contract):
    odom = Odometry()
    odom.twist.twist.linear.x, odom.twist.twist.linear.y = 0.3, -0.4
    data = telemetry.pose_data(pose_msg(), telemetry.planar_speed(odom))
    assert_valid(contract, "telemetry_pose", data)
    assert data["coordinate_system"] == "local_map" and data["frame_id"] == "map"
    assert data["pose"]["x_m"] == 1.25 and data["pose"]["yaw_rad"] == pytest.approx(0.5, abs=1e-4)
    assert data["linear_speed_mps"] == pytest.approx(0.5)


def test_validator_rejects_contract_violations(contract):
    data = telemetry.pose_data(pose_msg(), 0.2)
    data["coordinate_system"] = "wgs84"
    assert contract.errors(contract["telemetry_pose"], envelope(ROVER_ID, data))
    status = telemetry.status_data(vehicle_status(), True, True, 80.0, "simulation")
    assert contract.errors(contract["telemetry_status"], envelope(ROVER_ID, status))
    message = envelope(ROVER_ID, telemetry.status_data(vehicle_status(), True, True, 80.0, "gazebo"))
    message["rover_id"] = "bad id!"
    assert contract.errors(contract["telemetry_status"], message)


def test_pose_in_wrong_frame_is_rejected():
    with pytest.raises(ValueError):
        telemetry.pose_data(pose_msg(frame="odom"), 0.0)


@pytest.mark.parametrize(
    "status,fresh,expected_state,expected_health,expected_faults",
    [
        (vehicle_status(), True, "manual", "ok", []),
        (vehicle_status(DiagnosticStatus.WARN, watchdog_stopped=True), True, "idle", "ok", []),
        (vehicle_status(DiagnosticStatus.WARN, lidar_interlock_stopped=True), True, "stopped", "warning", ["LIDAR_STALE"]),
        (vehicle_status(DiagnosticStatus.WARN, front_obstacle_blocked=True), True, "manual", "warning", ["OBSTACLE_AHEAD"]),
        (vehicle_status(DiagnosticStatus.WARN, reverse_map_blocked=True, turn_map_blocked=True), True, "manual",
         "warning", ["REVERSE_BLOCKED", "TURN_BLOCKED"]),
        (vehicle_status(DiagnosticStatus.ERROR), True, "fault", "error", ["VEHICLE_ERROR"]),
        (vehicle_status(), False, "fault", "error", ["VEHICLE_STATUS_STALE"]),
        (None, False, "fault", "error", ["VEHICLE_STATUS_STALE"]),
    ],
)
def test_status_mapping(contract, status, fresh, expected_state, expected_health, expected_faults):
    data = telemetry.status_data(status, fresh, True, 80.0, "gazebo")
    assert_valid(contract, "telemetry_status", data)
    assert (data["operating_state"], data["health"], data["fault_codes"]) == (
        expected_state, expected_health, expected_faults,
    )


def test_status_flags_stale_localization_and_low_battery(contract):
    data = telemetry.status_data(vehicle_status(), True, False, 10.0, "gazebo")
    assert_valid(contract, "telemetry_status", data)
    assert data["health"] == "warning"
    assert data["fault_codes"] == ["LOCALIZATION_STALE", "LOW_BATTERY"]


def test_battery_percentage_and_unknown_values(contract):
    msg = BatteryState()
    msg.percentage, msg.voltage, msg.current = 0.8, math.nan, math.nan
    msg.power_supply_status = BatteryState.POWER_SUPPLY_STATUS_DISCHARGING
    data = telemetry.battery_data(msg)
    assert_valid(contract, "telemetry_battery", data)
    assert data == {"percentage": 80.0, "voltage_v": None, "current_a": None, "charging": False}


def test_unknown_battery_percentage_is_not_published():
    msg = BatteryState()
    msg.percentage = math.nan
    with pytest.raises(ValueError):
        telemetry.battery_data(msg)


def test_fake_rover_example_payloads_stay_valid(contract):
    """The canonical examples the Fake Rover and backend use validate with this loader too."""
    import json

    for key, example in (
        ("telemetry_pose", "telemetry.json"),
        ("telemetry_status", "telemetry_status.json"),
        ("telemetry_battery", "telemetry_battery.json"),
    ):
        message = json.loads((REPO / "interfaces" / "examples" / example).read_text())
        assert contract.errors(contract[key], message) == []
