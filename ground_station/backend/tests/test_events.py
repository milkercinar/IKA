"""Event log (events.py) and how the transport fills it. No broker needed: a fake clock."""

import json

import pytest
from fastapi.testclient import TestClient

from conftest import message, mission_status_data, raw, status_data

from gs_backend.events import EventLog, RoverWatch
from gs_backend.main import create_app
from gs_backend.state import RoverState
from gs_backend.transport import BrokerUnavailable, RoverTransport


class FakeClock:
    def __init__(self, now: float = 1_000_000.0):
        self.now = now

    def __call__(self) -> float:
        return self.now


class FakeReason:
    """Stands in for paho's ReasonCode in direct callback calls."""

    def __init__(self, failure: bool = False):
        self.is_failure = failure


def kinds(log: EventLog) -> list[str]:
    return [e["kind"] for e in log.recent()]


# ---- EventLog ------------------------------------------------------------------


def test_events_are_kept_in_order_and_written_to_file(tmp_path):
    path = tmp_path / "logs" / "events.jsonl"
    log = EventLog(size=3, path=path, clock=FakeClock())
    for i in range(5):
        log.add("test", f"olay {i}", category="system")
    assert [e["text"] for e in log.recent()] == ["olay 2", "olay 3", "olay 4"]  # memory keeps the last 3
    assert log.recent(limit=1)[0]["id"] == "5"
    lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(lines) == 5  # the file keeps everything
    assert lines[0]["time"].endswith("Z")


def test_unwritable_file_does_not_stop_the_log(tmp_path):
    blocker = tmp_path / "not_a_folder"
    blocker.write_text("x")
    log = EventLog(path=blocker / "events.jsonl")
    log.add("test", "yine de kaydedilir", category="system")
    assert kinds(log) == ["test"]


# ---- RoverWatch ----------------------------------------------------------------


def test_rover_silence_and_return_are_logged_once():
    clock = FakeClock()
    log = EventLog(clock=clock)
    watch = RoverWatch(log, silent_after_seconds=10, clock=clock)
    watch.tick()
    assert kinds(log) == []  # never heard the rover: nothing to say yet
    watch.on_accepted("telemetry_status", message(status_data()))
    clock.now += 5
    watch.tick()
    clock.now += 6  # 11 s without a message
    watch.tick()
    watch.tick()
    assert kinds(log) == ["rover_heard", "rover_status", "rover_silent"]
    clock.now += 20
    watch.on_accepted("telemetry_status", message(status_data()))
    assert kinds(log)[-1] == "rover_back"
    assert "31 sn kesinti" in log.recent()[-1]["text"]


def test_mission_state_only_logs_changes():
    log = EventLog()
    watch = RoverWatch(log)
    for state in ["accepted", "running", "running", "running", "failed"]:
        watch.on_accepted("mission_status", message(mission_status_data("m-1234567890", state)))
    mission = [e for e in log.recent() if e["kind"] == "mission_state"]
    assert [e["text"] for e in mission] == [
        "Görev m-123456: kabul edildi",
        "Görev m-123456: kabul edildi → sürüyor",
        "Görev m-123456: sürüyor → başarısız (test)",
    ]
    assert mission[-1]["level"] == "error"
    assert mission[-1]["mission_id"] == "m-1234567890"


def survey_data(phase: str, hazards: int) -> dict:
    return {"mission_id": "s1", "phase": phase, "suspected_hazard_count": hazards, "progress_percent": 40}


def test_survey_phase_and_new_hazards():
    log = EventLog()
    watch = RoverWatch(log)
    watch.on_accepted("mission_survey_status", message(survey_data("surveying", 0)))
    watch.on_accepted("mission_survey_status", message(survey_data("surveying", 1)))
    watch.on_accepted("mission_survey_status", message(survey_data("surveying", 1)))
    watch.on_accepted("mission_survey_status", message(survey_data("partial", 1)))
    texts = [e["text"] for e in log.recent() if e["category"] == "mission"]
    assert texts == [
        "Tarama s1: taranıyor",
        "Tarama s1: şüpheli bölge sayısı 1 (güvenli demek değil, aday)",
        "Tarama s1: kısmen bitti, %40",
    ]
    assert all("güvenli" not in t or "değil" in t for t in texts)  # never "safe"


def anomalies(*points: tuple[str, float]) -> dict:
    return {
        "mission_id": "s1",
        "coordinate_system": "local_map",
        "frame_id": "map",
        "anomalies": [
            {
                "anomaly_id": aid,
                "position": {"x_m": 3.0, "y_m": -1.25, "z_m": 0.0},
                "position_uncertainty_m": 0.5,
                "confidence": conf,
                "detector_id": "ground_detector",
                "observation_count": 4,
                "classification": "suspected_hazard",
            }
            for aid, conf in points
        ],
    }


def test_suspected_points_leave_an_audit_trail():
    """W07: new / revised / dropped / back points become events; nothing is deleted."""
    log = EventLog()
    watch = RoverWatch(log)
    watch.on_accepted("perception_ground_anomalies", message(anomalies(("a1", 0.55))))
    watch.on_accepted("perception_ground_anomalies", message(anomalies(("a1", 0.60))))  # small change: quiet
    watch.on_accepted("perception_ground_anomalies", message(anomalies(("a1", 0.80), ("a2", 0.4))))
    watch.on_accepted("perception_ground_anomalies", message(anomalies(("a2", 0.4))))  # a1 dropped
    watch.on_accepted("perception_ground_anomalies", message(anomalies(("a2", 0.4))))  # still dropped: quiet
    watch.on_accepted("perception_ground_anomalies", message(anomalies(("a1", 0.80), ("a2", 0.4))))
    hz = [e for e in log.recent() if e["kind"].startswith("hazard_")]
    assert [e["kind"] for e in hz] == [
        "hazard_new", "hazard_revised", "hazard_new", "hazard_dropped", "hazard_back",
    ]
    assert hz[0]["text"] == (
        "Tarama s1: yeni şüpheli nokta a1 (x 3.0, y -1.2 m, ±0.5 m, güven %55); aday, doğrulanmış mayın değil"
    )
    assert "güven %55 → %80" in hz[1]["text"]
    assert "kayıt silinmedi" in hz[3]["text"]
    assert all(e["mission_id"] == "s1" and e["category"] == "mission" for e in hz)
    assert all("güvenli" not in e["text"] for e in hz)


def test_rejected_messages_do_not_flood():
    clock = FakeClock()
    log = EventLog(clock=clock)
    watch = RoverWatch(log, rejected_every_seconds=30, clock=clock)
    for _ in range(50):
        watch.on_rejected("telemetry_pose", "rover_id_mismatch")
    clock.now += 31
    watch.on_rejected("telemetry_pose", "rover_id_mismatch")
    assert kinds(log) == ["message_rejected", "message_rejected"]
    assert "rover_id bizim rover değil" in log.recent()[0]["text"]


# ---- transport: broker link and commands ---------------------------------------


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def transport(settings, contract, clock):
    return RoverTransport(settings, contract, RoverState(contract), EventLog(clock=clock), clock=clock)


def test_broker_outage_is_logged_with_its_length(transport, clock):
    t = transport
    t._down_since = clock()  # what start() does
    t._on_connect_fail(None, None)
    t._on_connect_fail(None, None)  # paho retries; only one event per outage
    t._on_connect(t.client, None, None, FakeReason(), None)
    clock.now += 60
    t._on_disconnect(t.client, None, None, FakeReason(), None)
    t._on_disconnect(t.client, None, None, FakeReason(), None)  # already down: no second event
    clock.now += 7
    t._on_connect_fail(None, None)
    t._on_connect(t.client, None, None, FakeReason(), None)
    assert kinds(t.events) == [
        "broker_unreachable", "broker_connected", "broker_lost", "broker_unreachable", "broker_back",
    ]
    assert t.events.recent()[-1]["text"].startswith("Broker bağlantısı geri geldi (7 sn kesinti)")


def test_command_while_broker_down_is_logged_not_queued(transport):
    transport.state.broker_connected = False
    with pytest.raises(BrokerUnavailable):
        transport.send_command("command_return_home", {
            "mission_id": "rh-1", "home_reference": "configured_home", "reason": "operator_request",
        })
    last = transport.events.recent()[-1]
    assert last["kind"] == "command_blocked"
    assert last["level"] == "error"
    assert "Eve dön" in last["text"]


def test_stop_is_not_logged_as_an_outage(transport):
    transport.state.broker_connected = True
    transport.stop()
    transport._on_disconnect(transport.client, None, None, FakeReason(), None)
    assert kinds(transport.events) == ["backend_stopped"]


# ---- API + WebSocket -----------------------------------------------------------


class OfflineTransport(RoverTransport):
    def start(self):
        self.state.broker_connected = True

    def stop(self):
        pass

    def publish(self, path, msg, qos):
        pass


def test_events_reach_api_and_websocket(settings, contract):
    t = OfflineTransport(settings, contract, RoverState(contract))
    with TestClient(create_app(transport=t)) as client:
        r = client.post(
            "/api/missions/navigate",
            json={"coordinate_system": "local_map", "target": {"x_m": 5, "y_m": 3, "yaw_rad": 0}},
        )
        assert r.status_code == 202
        logged = client.get("/api/events").json()
        assert logged[-1]["kind"] == "command_sent"
        assert logged[-1]["text"].startswith("Komut gönderildi: Hedefe git (5, 3)")
        with client.websocket_connect("/ws") as ws:
            first = ws.receive_json()
            assert first["type"] == "snapshot"
            assert first["events"][-1]["kind"] == "command_sent"  # a reconnecting screen gets the list back
            t.handle_incoming("rover/ika-dev-test/telemetry/status", raw(message(status_data())), retained=False)
            seen = [ws.receive_json() for _ in range(3)]
            assert [m["type"] for m in seen] == ["rover_message", "event", "event"]
            assert seen[1]["event"]["kind"] == "rover_heard"


def test_restarted_backend_reads_earlier_events_back(tmp_path):
    path = tmp_path / "events.jsonl"
    first = EventLog(path=path)
    first.add("broker_lost", "koptu", category="link", level="error")
    first.add("backend_stopped", "kapatılıyor", category="system")
    with path.open("a", encoding="utf-8") as f:
        f.write("{bozuk satır\n")  # a half-written line must not break the start
    second = EventLog(path=path)
    second.add("backend_started", "açıldı", category="system")
    assert [e["id"] for e in second.recent()] == ["1", "2", "3"]
    assert second.recent()[0]["kind"] == "broker_lost"


def test_old_retained_message_is_information_not_warning():
    log = EventLog()
    RoverWatch(log).on_rejected("mission_status", "stale_retained")
    assert log.recent()[0]["level"] == "info"
    assert log.recent()[0]["text"].startswith("Mesaj atlandı")
