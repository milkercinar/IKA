import json

import pytest
from fastapi.testclient import TestClient

from conftest import message, raw, status_data

from gs_backend.main import create_app
from gs_backend.state import RoverState
from gs_backend.transport import RoverTransport


class RecordingTransport(RoverTransport):
    """Test double: same RoverTransport logic, but records publishes instead of using a broker."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.published: list[tuple[str, dict, int]] = []

    def start(self):
        self.state.broker_connected = True

    def stop(self):
        pass

    def publish(self, path, msg, qos):
        self.published.append((path, msg, qos))


@pytest.fixture
def transport(settings, contract):
    return RecordingTransport(settings, contract, RoverState(contract))


@pytest.fixture
def client(transport):
    with TestClient(create_app(transport=transport)) as c:
        yield c


def test_health(client):
    body = client.get("/api/health").json()
    assert body["broker_connected"] is True
    assert body["rover_id"] == "ika-dev-test"


def test_navigate_local_map_publishes_valid_command(client, transport, contract):
    r = client.post(
        "/api/missions/navigate",
        json={"coordinate_system": "local_map", "target": {"x_m": 5, "y_m": 3, "yaw_rad": 0}},
    )
    assert r.status_code == 202
    path, msg, qos = transport.published[0]
    assert path == "rover/ika-dev-test/command/navigate"
    assert qos == 1
    assert contract.errors(contract["command_navigate"], msg) == []
    assert client.get("/api/missions").json()[0]["mission_id"] == r.json()["mission_id"]


def test_navigate_wgs84_is_disabled(client, transport):
    r = client.post(
        "/api/missions/navigate",
        json={"coordinate_system": "wgs84", "target": {"latitude_deg": 41, "longitude_deg": 29}},
    )
    assert r.status_code == 409
    # The low-GNSS-fix guard answers first: the contract has no fix field, so fix is unknown.
    assert r.json()["detail"] == {"error": "GNSS_FIX_LOW", "fix": "unknown"}
    assert transport.published == []


def test_navigate_with_bad_target_is_422(client, transport):
    r = client.post(
        "/api/missions/navigate",
        json={"coordinate_system": "local_map", "target": {"x_m": 5, "y_m": 3}},
    )
    assert r.status_code == 422
    assert r.json()["detail"]["error"] == "SCHEMA_INVALID"
    assert transport.published == []


def test_no_command_when_broker_is_down(client, transport):
    transport.state.broker_connected = False
    r = client.post("/api/missions/return_home", json={})
    assert r.status_code == 503
    assert transport.published == []


def test_stop_and_return_home(client, transport):
    assert client.post("/api/missions/m1/stop", json={"reason": "operator_request"}).status_code == 202
    assert client.post("/api/missions/return_home").status_code == 202
    assert [p for p, _, _ in transport.published] == [
        "rover/ika-dev-test/command/stop",
        "rover/ika-dev-test/command/return_home",
    ]


def test_websocket_gets_snapshot_then_live_message(client, transport):
    with client.websocket_connect("/ws") as ws:
        assert ws.receive_json()["type"] == "snapshot"
        transport.handle_incoming(
            "rover/ika-dev-test/telemetry/status", raw(message(status_data())), retained=False
        )
        event = ws.receive_json()
        assert event["type"] == "rover_message"
        assert event["topic"] == "telemetry_status"


SQUARE = [{"x_m": 0, "y_m": 0}, {"x_m": 6, "y_m": 0}, {"x_m": 6, "y_m": 4}, {"x_m": 0, "y_m": 4}]


def test_survey_publishes_valid_survey_area_command(client, transport, contract):
    r = client.post("/api/missions/survey", json={"boundary": SQUARE})
    assert r.status_code == 202
    path, msg, qos = transport.published[0]
    assert path == "rover/ika-dev-test/command/survey_area"
    assert qos == 1
    assert contract.errors(contract["command_survey_area"], msg) == []
    assert msg["data"]["boundary"] == SQUARE
    assert msg["data"]["policy_version"] == "survey-policy-v0.1"
    mission = client.get("/api/missions").json()[0]
    assert mission["mission_id"] == r.json()["mission_id"]
    assert mission["command"] == "command_survey_area"


def test_survey_with_two_corners_is_422(client, transport):
    r = client.post("/api/missions/survey", json={"boundary": SQUARE[:2]})
    assert r.status_code == 422
    assert r.json()["detail"]["error"] == "SCHEMA_INVALID"
    assert transport.published == []
