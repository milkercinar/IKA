"""GS-MISSION-DB-001: missions and their report data survive a backend restart (TESLIM.md H3)."""

from __future__ import annotations

import sqlite3

import pytest
from fastapi.testclient import TestClient

from conftest import message, mission_status_data, raw, status_data
from test_api import RecordingTransport
from test_report import finished_survey, rows

from gs_backend.config import DEFAULT_DATABASE, load_settings
from gs_backend.events import EventLog
from gs_backend.main import create_app
from gs_backend.state import RoverState
from gs_backend.store import SCHEMA_VERSION, MissionStore, StoreError


def start_backend(settings, contract, db_path, clock=None):
    """One backend run on the database file db_path (a restart = call it again)."""
    store = MissionStore(db_path)
    kwargs = {"clock": clock} if clock else {}
    state = RoverState(contract, store=store, **kwargs)
    transport = RecordingTransport(settings, contract, state, EventLog(store=store, **kwargs))
    return transport, store


def test_missions_and_report_survive_a_restart(settings, contract, tmp_path):
    db = tmp_path / "missions.sqlite3"
    transport, store = start_backend(settings, contract, db)
    with TestClient(create_app(transport=transport)) as client:
        mid = finished_survey(client, transport)
        before = client.get("/api/missions").json()
        csv_before = rows(client.get(f"/api/missions/{mid}/report.csv").content.decode("utf-8"))
    store.close()

    transport, store = start_backend(settings, contract, db)  # backend restarted
    with TestClient(create_app(transport=transport)) as client:
        assert client.get("/api/missions").json() == before
        r = client.get(f"/api/missions/{mid}/report.csv")
        assert r.status_code == 200
        after = rows(r.content.decode("utf-8"))
    store.close()

    def body(table):  # everything except the "report made at" line
        return [row for row in table if row[:2] != ["Künye", "Rapor zamanı"]]

    assert body(after) == body(csv_before)
    points = [row for row in after if row and row[0].startswith("Şüpheli noktalar")]
    assert [p[1] for p in points[1:]] == ["a-1", "a-2"]  # dropped point kept across restart
    events = [row for row in after if row and row[0] == "Olaylar"][1:]
    assert any("Komut gönderildi: Alanı tara" in e[-1] for e in events)


def test_report_finds_old_events_beyond_the_last_500(settings, contract, tmp_path):
    db = tmp_path / "missions.sqlite3"
    transport, store = start_backend(settings, contract, db)
    with TestClient(create_app(transport=transport)) as client:
        mid = finished_survey(client, transport)
        for i in range(700):  # a long field day: far more than 500 newer events
            transport.events.add("note", f"başka olay {i}", category="command", mission_id="other")
        events = [row for row in rows(client.get(f"/api/missions/{mid}/report.csv").content.decode("utf-8"))
                  if row and row[0] == "Olaylar"][1:]
    store.close()
    assert any("Komut gönderildi: Alanı tara" in e[-1] for e in events)
    assert not any("başka olay" in e[-1] for e in events)


def test_order_and_newest_first_after_restart(settings, contract, tmp_path):
    db = tmp_path / "m.sqlite3"
    transport, store = start_backend(settings, contract, db)
    with TestClient(create_app(transport=transport)) as client:
        ids = [client.post("/api/missions/navigate", json={"coordinate_system": "local_map",
                                                          "target": {"x_m": i, "y_m": 0, "yaw_rad": 0}}
                           ).json()["mission_id"] for i in range(3)]
    store.close()
    transport, store = start_backend(settings, contract, db)
    assert [m["mission_id"] for m in transport.state.mission_list()] == ids[::-1]
    store.close()


def test_event_ids_keep_counting_after_restart(settings, contract, tmp_path):
    db = tmp_path / "m.sqlite3"
    store = MissionStore(db)
    first = EventLog(store=store).add("a", "bir", category="system")
    store.close()
    store = MissionStore(db)  # the jsonl file is off here: only the database remembers
    second = EventLog(store=store).add("b", "iki", category="system")
    store.close()
    assert int(second["id"]) == int(first["id"]) + 1


def test_restored_unanswered_mission_warns_again(contract, tmp_path):
    now = [1000.0]
    db = tmp_path / "m.sqlite3"
    store = MissionStore(db)
    state = RoverState(contract, clock=lambda: now[0], store=store)
    state.record_command("command_navigate", message(
        {"mission_id": "m-1", "coordinate_system": "local_map", "frame_id": "map",
         "target": {"x_m": 1, "y_m": 1, "yaw_rad": 0}}))
    store.close()
    now[0] = 5000.0
    store = MissionStore(db)
    state = RoverState(contract, clock=lambda: now[0], store=store)
    assert state.flag_unanswered(10) == []
    now[0] += 11
    assert [m["mission_id"] for m in state.flag_unanswered(10)] == ["m-1"]
    store.close()
    state = RoverState(contract, store=MissionStore(db))  # the note itself was saved
    assert state.mission_list()[0]["no_answer_after_s"] == 10


def test_restored_running_mission_becomes_orphaned_when_rover_is_idle(contract, tmp_path):
    now = [1000.0]
    db = tmp_path / "m.sqlite3"
    store = MissionStore(db)
    state = RoverState(contract, clock=lambda: now[0], store=store)
    path = contract["mission_status"]
    state.ingest(path, raw(message(mission_status_data("m-1", "running"))), False)
    store.close()
    state = RoverState(contract, clock=lambda: now[0], store=MissionStore(db))
    assert state.mission_list()[0]["state"] == "running"  # nothing is assumed about the rover
    state.ingest(contract["telemetry_status"], raw(message(status_data("idle"))), False)
    now[0] += 6
    assert [m["mission_id"] for m in state.flag_orphaned(5)] == ["m-1"]


def test_unknown_mission_is_still_not_found(settings, contract, tmp_path):
    transport, store = start_backend(settings, contract, tmp_path / "m.sqlite3")
    with TestClient(create_app(transport=transport)) as client:
        r = client.get("/api/missions/nope/report.pdf")
    store.close()
    assert r.status_code == 404 and r.json()["detail"]["error"] == "MISSION_NOT_FOUND"


def test_write_error_keeps_the_backend_in_memory(contract, tmp_path, caplog):
    store = MissionStore(tmp_path / "m.sqlite3")
    state = RoverState(contract, store=store)
    store._db.close()  # simulate a broken disk / file
    state.ingest(contract["mission_status"], raw(message(mission_status_data("m-1"))), False)
    state.ingest(contract["mission_status"], raw(message(mission_status_data("m-1", "completed"))), False)
    assert store.ok is False
    assert state.mission_list()[0]["state"] == "completed"  # memory copy still works
    assert sum("not writable" in r.message for r in caplog.records) == 1  # warned once


def test_newer_database_is_refused(tmp_path):
    db = tmp_path / "m.sqlite3"
    con = sqlite3.connect(db)
    con.execute(f"PRAGMA user_version={SCHEMA_VERSION + 1}")
    con.close()
    with pytest.raises(StoreError, match="daha yeni"):
        MissionStore(db)


def test_broken_file_is_refused_with_a_hint(tmp_path):
    db = tmp_path / "m.sqlite3"
    db.write_bytes(b"this is not a database" * 100)
    with pytest.raises(StoreError, match="yedekleyip"):
        MissionStore(db)


def test_gs_db_setting(repo_root, monkeypatch, tmp_path):
    monkeypatch.setenv("ROVER_ID", "ika-dev-test")
    monkeypatch.delenv("GS_DB", raising=False)
    assert load_settings(repo_root).database == repo_root / DEFAULT_DATABASE
    monkeypatch.setenv("GS_DB", "off")
    assert load_settings(repo_root).database is None
    monkeypatch.setenv("GS_DB", str(tmp_path / "x.sqlite3"))
    assert load_settings(repo_root).database == tmp_path / "x.sqlite3"


def test_default_database_is_git_ignored(repo_root):
    import subprocess

    out = subprocess.run(["git", "-C", str(repo_root), "check-ignore", "-q", str(repo_root / DEFAULT_DATABASE)],
                         capture_output=True)
    if out.returncode == 128:
        pytest.skip("not a git checkout")
    assert out.returncode == 0


def test_retained_messages_after_restart_do_not_repeat_events(settings, contract, tmp_path):
    """The broker hands the last mission/survey/points messages to the restarted backend
    again (retained). The database already knows them, so no event is logged twice."""
    db = tmp_path / "m.sqlite3"
    transport, store = start_backend(settings, contract, db)
    with TestClient(create_app(transport=transport)) as client:
        mid = finished_survey(client, transport)
    store.close()

    transport, store = start_backend(settings, contract, db)
    with TestClient(create_app(transport=transport)):
        before = {e["id"] for e in transport.events.recent(500)}
        from test_report import anomaly_list, rover_says, survey_status
        rover_says(transport, "mission_status", {"mission_id": mid, "state": "completed",
                                                 "progress_percent": 80, "detail": "survey partial"})
        rover_says(transport, "mission_survey_status", survey_status(mid))
        rover_says(transport, "perception_ground_anomalies", anomaly_list(mid, "a-1"))
        new = [e for e in transport.events.recent(500) if e["id"] not in before]
    store.close()
    assert [e for e in new if e.get("mission_id") == mid] == []
