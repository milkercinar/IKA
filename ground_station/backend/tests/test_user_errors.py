"""W09 (GS-E2E-DEMO-001): operator mistakes are refused before anything reaches the rover.

Bow-tie / tiny survey polygons (same rule as the screen), and a mission command
that the rover never answers ("no answer" warning after NO_ANSWER_AFTER_S).
"""

import pytest
from fastapi.testclient import TestClient

from conftest import message, mission_status_data, raw
from test_api import RecordingTransport

from gs_backend.main import NO_ANSWER_AFTER_S, create_app
from gs_backend.polygon import polygon_problem
from gs_backend.state import RoverState


def corners(*xy):
    return [{"x_m": x, "y_m": y} for x, y in xy]


SQUARE = corners((0, 0), (4, 0), (4, 3), (0, 3))
BOW_TIE = corners((0, 0), (4, 3), (4, 0), (0, 3))
TINY = corners((0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5))
LINE = corners((0, 0), (2, 0), (4, 0))


@pytest.mark.parametrize(
    "boundary, reason",
    [
        (SQUARE, None),
        (corners((0, 0), (4, 0), (2, 3)), None),
        (corners((0, 0), (4, 0), (4, 3), (2, 1), (0, 3)), None),  # concave is fine
        (BOW_TIE, "Kenarlar birbirini kesiyor"),
        (TINY, "Alan 1 m²'den küçük"),
        (LINE, "Alan 1 m²'den küçük"),
        (corners((0, 0), (4, 0)), "En az 3 köşe gerekli"),
    ],
)
def test_polygon_problem_matches_screen_rule(boundary, reason):
    assert polygon_problem(boundary) == reason


class Clock:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def transport(settings, contract, clock):
    return RecordingTransport(settings, contract, RoverState(contract, clock=clock))


@pytest.fixture
def client(transport):
    with TestClient(create_app(transport=transport)) as c:
        yield c


@pytest.mark.parametrize("boundary", [BOW_TIE, TINY, LINE])
def test_bad_polygon_is_refused_and_nothing_is_sent(client, transport, boundary):
    r = client.post("/api/missions/survey", json={"boundary": boundary})
    assert r.status_code == 422
    assert r.json()["detail"]["error"] == "POLYGON_INVALID"
    assert transport.published == []
    assert client.get("/api/missions").json() == []
    kinds = [e["kind"] for e in client.get("/api/events").json()]
    assert "command_refused" in kinds


def test_good_polygon_is_still_sent(client, transport):
    assert client.post("/api/missions/survey", json={"boundary": SQUARE}).status_code == 202
    assert len(transport.published) == 1


def test_tiny_voice_rectangle_is_not_ready(client, transport):
    draft = client.post("/api/drafts", json={"text": "0 0 ile 0.5 0.5 arasını tara"}).json()
    assert draft["status"] != "ready"
    assert client.post(f"/api/drafts/{draft['draft_id']}/approve").status_code == 409
    assert transport.published == []


def test_unanswered_mission_gets_one_warning(client, transport, clock):
    r = client.post("/api/missions/navigate",
                    json={"coordinate_system": "local_map", "target": {"x_m": 1, "y_m": 1, "yaw_rad": 0}})
    mid = r.json()["mission_id"]
    state = transport.state
    clock.t += NO_ANSWER_AFTER_S - 1
    assert state.flag_unanswered(NO_ANSWER_AFTER_S) == []
    clock.t += 2
    found = state.flag_unanswered(NO_ANSWER_AFTER_S)
    assert [m["mission_id"] for m in found] == [mid]
    assert state.flag_unanswered(NO_ANSWER_AFTER_S) == []  # only once
    mission = client.get("/api/missions").json()[0]
    assert mission["no_answer_after_s"] == round(NO_ANSWER_AFTER_S)
    assert mission["state"] is None  # still active: Stop stays available


def test_late_answer_clears_the_warning(transport, contract, clock):
    state = transport.state
    state.broker_connected = True
    transport.send_command("command_return_home",
                           {"mission_id": "m-late", "home_reference": "configured_home",
                            "reason": "operator_request"})
    clock.t += NO_ANSWER_AFTER_S + 1
    assert len(state.flag_unanswered(NO_ANSWER_AFTER_S)) == 1
    topic = contract["mission_status"]
    state.ingest(topic, raw(message(mission_status_data("m-late", "running"), rover_id=contract.rover_id)), False)
    mission = state.mission_list()[0]
    assert "no_answer_after_s" not in mission
    assert mission["state"] == "running"


def test_answered_mission_is_never_flagged(transport, contract, clock):
    state = transport.state
    state.broker_connected = True
    transport.send_command("command_return_home",
                           {"mission_id": "m-ok", "home_reference": "configured_home",
                            "reason": "operator_request"})
    state.ingest(contract["mission_status"],
                 raw(message(mission_status_data("m-ok", "accepted"), rover_id=contract.rover_id)), False)
    clock.t += 60
    assert state.flag_unanswered(NO_ANSWER_AFTER_S) == []
