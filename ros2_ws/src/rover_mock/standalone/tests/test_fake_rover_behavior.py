"""No-broker v0.1 behavior tests around the canonical MQTT boundary."""

import json
import uuid
from types import SimpleNamespace

import pytest

from rover_mock_gateway.contract import Contract, envelope, find_repo_root
from rover_mock_gateway.fake_rover import FakeRover


ROVER_ID = "ika-test"


class RecordingClient:
    def __init__(self):
        self.sent = []

    def publish(self, path, payload, qos, retain):
        self.sent.append((path, json.loads(payload), qos, retain))


@pytest.fixture
def rover():
    contract = Contract(find_repo_root(), ROVER_ID)
    instance = FakeRover(contract, ROVER_ID, "fake", None, 100.0)
    instance.client = RecordingClient()
    return instance


def deliver(rover, key, data, message_id, retained=False):
    message = envelope(ROVER_ID, data)
    message["message_id"] = str(uuid.uuid5(uuid.NAMESPACE_DNS, message_id))
    rover.on_message(None, None, SimpleNamespace(
        topic=rover.contract[key].path,
        payload=json.dumps(message).encode(),
        retain=retained,
    ))


def mission_states(rover):
    path = rover.contract["mission_status"].path
    return [msg["data"]["state"] for topic, msg, _, _ in rover.client.sent if topic == path]


def navigate_data():
    return {
        "mission_id": "mission-test01", "coordinate_system": "local_map",
        "frame_id": "map", "target": {"x_m": 5.0, "y_m": 3.0, "yaw_rad": 0.0},
    }


def test_retained_command_is_not_executed(rover):
    deliver(rover, "command_navigate", navigate_data(), "retain-001", retained=True)
    assert rover.mission is None
    assert rover.client.sent == []


def test_duplicate_command_is_not_executed_twice(rover):
    data = navigate_data()
    deliver(rover, "command_navigate", data, "dedupe-001")
    deliver(rover, "command_navigate", data, "dedupe-001")
    assert mission_states(rover) == ["accepted", "running"]


def test_stop_cancels_running_mission(rover):
    deliver(rover, "command_navigate", navigate_data(), "start-001")
    deliver(rover, "command_stop", {"mission_id": "mission-test01", "reason": "operator_request"}, "stop-001")
    assert rover.mission.state == "cancelled"
    assert mission_states(rover)[-1] == "cancelled"
    assert rover.speed == 0.0


def test_return_home_without_home_fails_explicitly(rover):
    deliver(rover, "command_return_home", {
        "mission_id": "mission-home01", "home_reference": "configured_home",
        "reason": "operator_request",
    }, "home-001")
    assert rover.mission is None
    assert mission_states(rover) == ["failed"]


def test_unknown_topic_is_ignored(rover):
    message = envelope(ROVER_ID, navigate_data())
    rover.on_message(None, None, SimpleNamespace(
        topic=f"rover/{ROVER_ID}/command/unsupported",
        payload=json.dumps(message).encode(), retain=False,
    ))
    assert rover.mission is None
    assert rover.client.sent == []


def test_wgs84_pose_is_off_by_default(rover):
    rover.publish_pose()
    poses = [m["data"] for _, m, _, _ in rover.client.sent]
    assert [p["coordinate_system"] for p in poses] == ["local_map"]


def test_wgs84_option_adds_a_schema_valid_pose_without_fix_claim(rover):
    rover.wgs84_origin = (41.0, 29.0)
    rover.x, rover.y = 10.0, 0.0
    rover.publish_pose()
    poses = [m for _, m, _, _ in rover.client.sent]
    assert [p["data"]["coordinate_system"] for p in poses] == ["local_map", "wgs84"]
    wgs = poses[1]
    assert rover.contract.errors(rover.contract["telemetry_pose"], wgs) == []
    assert wgs["data"]["pose"]["latitude_deg"] == 41.0
    assert 29.0 < wgs["data"]["pose"]["longitude_deg"] < 29.001
    # No fix field exists in the contract, so nothing may claim one.
    assert "fix" not in json.dumps(wgs["data"])
