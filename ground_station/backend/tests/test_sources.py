"""W14: every event says which source (Fake / Gazebo / physical) its data came from."""

import pytest
from fastapi.testclient import TestClient

from conftest import message, raw, status_data

from gs_backend.events import EventLog, RoverWatch, data_source
from gs_backend.main import create_app
from gs_backend.state import RoverState

from test_events import OfflineTransport


@pytest.mark.parametrize(
    ("mode", "gateway", "want"),
    [
        ("fake", "", "fake"),
        ("gazebo", "fake", "gazebo"),  # the rover's own word wins over the endpoint name
        ("real", "", "physical"),
        (None, "gazebo", "gazebo"),  # rover not heard yet: the endpoint file decides
        (None, "physical", "physical"),
        (None, "env", "unknown"),
        (None, "custom", "unknown"),
        ("something", "", "unknown"),
    ],
)
def test_data_source(mode, gateway, want):
    assert data_source(mode, gateway) == want


def test_event_source_follows_runtime_mode():
    log = EventLog()
    log.gateway_kind = "fake"
    log.add("broker_connected", "bağlandı", category="link")
    watch = RoverWatch(log)
    data = status_data()
    data["runtime_mode"] = "gazebo"
    watch.on_accepted("telemetry_status", message(data))
    events = log.recent()
    assert events[0]["source"] == "fake"  # before the rover spoke: the endpoint name
    assert events[1]["kind"] == "rover_heard" and events[1]["source"] == "gazebo"


def test_events_from_app_carry_source(settings, contract):
    t = OfflineTransport(settings, contract, RoverState(contract))
    with TestClient(create_app(transport=t)) as client:
        t.handle_incoming("rover/ika-dev-test/telemetry/status", raw(message(status_data())), retained=False)
        logged = client.get("/api/events").json()
        assert logged and all(e["source"] in ("fake", "gazebo", "physical", "unknown") for e in logged)
        heard = [e for e in logged if e["kind"] == "rover_heard"]
        assert heard and heard[0]["source"] == "fake"
