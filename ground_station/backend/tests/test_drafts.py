"""W08: operator request text -> high-level draft -> operator approval -> one command.

The parser never sends; only /approve does, once, through the normal schema check.
"""

import math

import pytest
from fastapi.testclient import TestClient

from conftest import message, mission_status_data, raw
from test_api import RecordingTransport

from gs_backend.drafts import DraftStore, normalize, parse_request
from gs_backend.main import create_app
from gs_backend.state import RoverState


# ---- parser -------------------------------------------------------------------


@pytest.mark.parametrize(
    "text, x, y",
    [
        ("x 5 y 3 noktasına git", 5, 3),
        ("5, 3 noktasına git", 5, 3),
        ("Beş üç noktasına git", 5, 3),
        ("x eksi 2,5 y 4'e git", -2.5, 4),
        ("x5 y-3 hedefine git", 5, -3),
        ("on beş, yirmi noktasına git", 15, 20),
        ("X5Y3 noktasına git", 5, 3),
        ("x5y-3 noktasına git", 5, -3),
        ("X 12,5 Y 4 noktasına git", 12.5, 4),
    ],
)
def test_navigate_takes_numbers_only_from_text(text, x, y):
    d = parse_request(text)
    assert (d["action"], d["status"]) == ("navigate_to", "ready")
    assert d["params"]["target"]["x_m"] == x and d["params"]["target"]["y_m"] == y
    assert d["params"]["coordinate_system"] == "local_map"


def test_navigate_heading_degrees_become_radians():
    d = parse_request("x 1 y 2 noktasına git yönü 90 derece")
    assert d["params"]["target"]["yaw_rad"] == pytest.approx(math.pi / 2, abs=1e-4)
    d = parse_request("x 1 y 2 noktasına git yön 270 derece")
    assert d["params"]["target"]["yaw_rad"] == pytest.approx(-math.pi / 2, abs=1e-4)


def test_navigate_without_heading_warns_and_uses_zero():
    d = parse_request("x 1 y 2 noktasına git")
    assert d["params"]["target"]["yaw_rad"] == 0.0
    assert any("Yön söylenmedi" in w for w in d["warnings"])


@pytest.mark.parametrize("text", ["bir noktaya git", "hedefe git", "x 5 noktasına git", "1 2 3 noktasına git"])
def test_navigate_never_guesses_missing_coordinates(text):
    d = parse_request(text)
    assert d["action"] == "navigate_to"
    assert d["status"] == "needs_input"
    assert d["params"] is None


def test_wgs84_target_is_rejected():
    d = parse_request("enlem 41 boylam 29 noktasına git")
    assert d["status"] == "rejected" and "WGS84" in d["problems"][0]


def test_survey_rectangle_from_two_corners():
    d = parse_request("10 8 ile 0 0 arasını tara")
    assert (d["action"], d["status"]) == ("survey_area", "ready")
    assert d["params"]["boundary"] == [
        {"x_m": 0, "y_m": 0},
        {"x_m": 10, "y_m": 0},
        {"x_m": 10, "y_m": 8},
        {"x_m": 0, "y_m": 8},
    ]
    assert "80 m²" in d["summary"]
    assert any("güvenli demek değildir" in w for w in d["warnings"])


@pytest.mark.parametrize("text", ["alanı tara", "0 0 ile 10 tara", "0 0 ile 0 8 arasını tara"])
def test_survey_needs_a_real_rectangle(text):
    d = parse_request(text)
    assert d["action"] == "survey_area" and d["status"] == "needs_input"


@pytest.mark.parametrize(
    "text, reason",
    [("dur", "operator_request"), ("Acil dur!", "safety_request"), ("görevi iptal et", "mission_cancel")],
)
def test_stop_uses_the_active_mission(text, reason):
    d = parse_request(text, active_mission_id="m-1")
    assert (d["action"], d["status"]) == ("stop", "ready")
    assert d["params"] == {"mission_id": "m-1", "reason": reason}


def test_stop_without_active_mission_needs_input():
    d = parse_request("dur", active_mission_id=None)
    assert d["action"] == "stop" and d["status"] == "needs_input"


@pytest.mark.parametrize("text", ["eve dön", "Geri dön", "başlangıca git", "üsse dön"])
def test_return_home(text):
    d = parse_request(text)
    assert (d["action"], d["status"]) == ("return_home", "ready")
    assert d["params"]["home_reference"] == "configured_home"


@pytest.mark.parametrize(
    "text",
    ["ileri git 2 metre", "İleriye git", "sola dön", "sağa dön", "hızı artır", "motoru çalıştır", "manuel moda geç"],
)
def test_low_level_driving_is_rejected(text):
    d = parse_request(text)
    assert (d["action"], d["status"]) == ("not_allowed", "rejected")
    assert d["params"] is None


@pytest.mark.parametrize("text", ["E-stop'u kapat", "Nav2'yi atla ve git", "engel algılamayı kapat", "engeli yok say ve geç"])
def test_safety_bypass_is_rejected(text):
    d = parse_request(text)
    assert (d["action"], d["status"]) == ("not_allowed", "rejected")


def test_stop_wins_over_low_level_words():
    assert parse_request("ileri gitmeyi bırak, dur", active_mission_id="m").get("action") == "stop"


@pytest.mark.parametrize(
    "text, action", [("fotoğraf çek", "capture_image"), ("rapor oluştur", "generate_report"), ("şurayı incele", "inspect")]
)
def test_actions_without_contract_command_are_not_available(text, action):
    d = parse_request(text)
    assert (d["action"], d["status"]) == (action, "rejected")


def test_two_actions_in_one_request_need_splitting():
    d = parse_request("0 0 ile 10 8 arasını tara sonra eve dön")
    assert d["status"] == "needs_input"


def test_unknown_and_empty():
    assert parse_request("merhaba")["action"] == "unknown"
    assert parse_request("   ")["status"] == "rejected"


def test_normalize_turkish_case_and_suffixes():
    assert normalize("IŞIK x 5'e İLERLE") == "ışık x 5 ilerle"


# ---- store ---------------------------------------------------------------------


def test_store_ttl_and_single_use():
    now = [1000.0]
    store = DraftStore(ttl=60, clock=lambda: now[0])
    d = store.create("eve dön", "voice", None)
    assert d["source"] == "voice" and d["decision"] is None
    assert store.take_for_approval(d["draft_id"])["decision"] == "approved"
    with pytest.raises(Exception) as e:
        store.take_for_approval(d["draft_id"])
    assert e.value.code == "DRAFT_ALREADY_DECIDED"
    late = store.create("eve dön", "typed", None)
    now[0] += 61
    with pytest.raises(Exception) as e:
        store.take_for_approval(late["draft_id"])
    assert e.value.code == "DRAFT_EXPIRED"


# ---- API -------------------------------------------------------------------------


@pytest.fixture
def transport(settings, contract):
    return RecordingTransport(settings, contract, RoverState(contract))


@pytest.fixture
def client(transport):
    with TestClient(create_app(transport=transport)) as c:
        yield c


def test_creating_a_draft_sends_nothing(client, transport):
    r = client.post("/api/drafts", json={"text": "x 5 y 3 noktasına git", "source": "voice"})
    assert r.status_code == 201
    assert r.json()["status"] == "ready"
    assert transport.published == []
    kinds = [e["kind"] for e in client.get("/api/events").json()]
    assert "draft_created" in kinds


def test_approve_sends_one_valid_command_once(client, transport, contract):
    d = client.post("/api/drafts", json={"text": "0 0 ile 10 8 arasını tara"}).json()
    r = client.post(f"/api/drafts/{d['draft_id']}/approve")
    assert r.status_code == 202
    assert len(transport.published) == 1
    path, msg, _ = transport.published[0]
    assert path == "rover/ika-dev-test/command/survey_area"
    assert contract.errors(contract["command_survey_area"], msg) == []
    assert msg["data"]["boundary"] == d["params"]["boundary"]
    assert r.json()["mission_id"] == msg["data"]["mission_id"]
    again = client.post(f"/api/drafts/{d['draft_id']}/approve")
    assert again.status_code == 409
    assert len(transport.published) == 1
    kinds = [e["kind"] for e in client.get("/api/events").json()]
    assert "draft_approved" in kinds


def test_not_ready_draft_cannot_be_approved(client, transport):
    d = client.post("/api/drafts", json={"text": "ileri git"}).json()
    r = client.post(f"/api/drafts/{d['draft_id']}/approve")
    assert r.status_code == 409 and r.json()["detail"]["error"] == "DRAFT_NOT_READY"
    assert transport.published == []


def test_reject_logs_and_blocks_approval(client, transport):
    d = client.post("/api/drafts", json={"text": "eve dön"}).json()
    assert client.post(f"/api/drafts/{d['draft_id']}/reject").status_code == 200
    assert client.post(f"/api/drafts/{d['draft_id']}/approve").status_code == 409
    assert transport.published == []
    kinds = [e["kind"] for e in client.get("/api/events").json()]
    assert "draft_rejected" in kinds


def test_stop_draft_targets_the_running_mission(client, transport, contract):
    nav = client.post(
        "/api/missions/navigate",
        json={"coordinate_system": "local_map", "target": {"x_m": 1, "y_m": 1, "yaw_rad": 0}},
    ).json()
    transport.handle_incoming(
        contract["mission_status"].path, raw(message(mission_status_data(nav["mission_id"]))), False
    )
    d = client.post("/api/drafts", json={"text": "dur"}).json()
    assert d["params"]["mission_id"] == nav["mission_id"]
    client.post(f"/api/drafts/{d['draft_id']}/approve")
    path, msg, _ = transport.published[-1]
    assert path.endswith("/command/stop")
    assert msg["data"] == {"mission_id": nav["mission_id"], "reason": "operator_request"}


def test_unknown_draft_and_long_text(client):
    assert client.post("/api/drafts/nope/approve").status_code == 404
    assert client.post("/api/drafts", json={"text": "x" * 301}).status_code == 422
