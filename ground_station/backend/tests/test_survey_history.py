"""GS-SURVEY-HISTORY-001: route revisions and suspected-point changes are kept as an
append-only history (GROUND_SURVEY_UI.md "Persistence"), in memory and in the database."""

from __future__ import annotations

import sqlite3

from fastapi.testclient import TestClient

from conftest import message, raw
from test_api import RecordingTransport
from test_report import SQUARE, rows, rover_says

from gs_backend.events import EventLog
from gs_backend.main import create_app
from gs_backend.report import history_summary
from gs_backend.state import RoverState
from gs_backend.store import MissionStore


def route(mid: str, revision: int, n: int = 3) -> dict:
    return {"mission_id": mid, "coordinate_system": "local_map", "frame_id": "map", "route_revision": revision,
            "classification": "candidate_hazard_avoiding_route_not_safety_certification",
            "points": [{"x_m": float(i), "y_m": 0.0} for i in range(n)]}


def points(mid: str, *items: tuple[str, float, float, int]) -> dict:
    return {"mission_id": mid, "coordinate_system": "local_map", "frame_id": "map", "anomalies": [
        {"anomaly_id": aid, "position": {"x_m": x, "y_m": 1.0, "z_m": 0.0}, "position_uncertainty_m": 0.5,
         "confidence": conf, "detector_id": "ground_detector", "observation_count": obs,
         "classification": "suspected_hazard"} for aid, x, conf, obs in items]}


def send(state: RoverState, contract, key: str, data: dict) -> None:
    state.ingest(contract[key], raw(message(data)), retained=False)


def kinds(state, mid):
    return [(h["kind"], h.get("route_revision") or h.get("change")) for h in state.mission_record(mid)["history"]]


def test_history_is_appended_never_overwritten(contract):
    state = RoverState(contract)
    send(state, contract, "mission_status", {"mission_id": "m", "state": "running", "progress_percent": 1, "detail": ""})
    send(state, contract, "navigation_survey_route", route("m", 1))
    send(state, contract, "navigation_survey_route", route("m", 1))  # same revision again: nothing new
    send(state, contract, "navigation_survey_route", route("m", 2, 5))
    send(state, contract, "perception_ground_anomalies", points("m", ("a", 1.0, 0.5, 1)))
    send(state, contract, "perception_ground_anomalies", points("m", ("a", 1.0, 0.5, 2)))  # only count grew
    send(state, contract, "perception_ground_anomalies", points("m", ("a", 1.2, 0.8, 3)))
    send(state, contract, "perception_ground_anomalies", points("m"))  # dropped from the list
    send(state, contract, "perception_ground_anomalies", points("m", ("a", 1.2, 0.8, 4)))  # back
    assert kinds(state, "m") == [("route", 1), ("route", 2), ("anomaly", "new"), ("anomaly", "revised"),
                                 ("anomaly", "dropped"), ("anomaly", "back")]
    first = state.mission_record("m")["history"][2]
    assert first["confidence"] == 0.5 and first["x_m"] == 1.0  # the first report is still there


def test_history_survives_restart_and_retained_messages_add_nothing(contract, tmp_path):
    db = tmp_path / "m.sqlite3"
    store = MissionStore(db)
    state = RoverState(contract, store=store)
    send(state, contract, "mission_status", {"mission_id": "m", "state": "running", "progress_percent": 1, "detail": ""})
    send(state, contract, "navigation_survey_route", route("m", 1))
    send(state, contract, "perception_ground_anomalies", points("m", ("a", 1.0, 0.5, 1)))
    before = kinds(state, "m")
    store.close()

    store = MissionStore(db)
    state = RoverState(contract, store=store)
    assert kinds(state, "m") == before
    send(state, contract, "navigation_survey_route", route("m", 1))  # broker hands the retained copy again
    send(state, contract, "perception_ground_anomalies", points("m", ("a", 1.0, 0.5, 1)))
    assert kinds(state, "m") == before
    store.close()
    count = sqlite3.connect(db).execute("SELECT COUNT(*) FROM revisions").fetchone()[0]
    assert count == len(before) == 2


def test_version_1_database_is_upgraded_in_place(contract, tmp_path):
    db = tmp_path / "old.sqlite3"
    con = sqlite3.connect(db)
    con.executescript("""
        CREATE TABLE missions (mission_id TEXT PRIMARY KEY, seq INTEGER NOT NULL, record TEXT NOT NULL,
                               command_data TEXT, survey TEXT, anomalies TEXT NOT NULL DEFAULT '[]');
        CREATE TABLE events (id INTEGER PRIMARY KEY, time TEXT NOT NULL, mission_id TEXT,
                             category TEXT NOT NULL, body TEXT NOT NULL);
        INSERT INTO missions VALUES ('old', 1, '{"mission_id": "old", "state": "completed"}', NULL, NULL, '[]');
        PRAGMA user_version=1;
    """)
    con.close()
    state = RoverState(contract, store=MissionStore(db))
    assert state.mission_list()[0]["mission_id"] == "old"  # nothing lost
    send(state, contract, "navigation_survey_route", route("old", 1))
    assert kinds(state, "old") == [("route", 1)]
    assert sqlite3.connect(db).execute("PRAGMA user_version").fetchone()[0] == 2


def test_report_shows_route_revisions_and_point_history(settings, contract):
    transport = RecordingTransport(settings, contract, RoverState(contract), EventLog())
    with TestClient(create_app(transport=transport)) as client:
        mid = client.post("/api/missions/survey", json={"boundary": SQUARE}).json()["mission_id"]
        rover_says(transport, "mission_status", {"mission_id": mid, "state": "running", "progress_percent": 5,
                                                 "detail": ""})
        rover_says(transport, "navigation_survey_route", route(mid, 1, 4))
        rover_says(transport, "navigation_survey_route", route(mid, 2, 6))
        rover_says(transport, "perception_ground_anomalies", points(mid, ("a-1", 3.0, 0.55, 1)))
        rover_says(transport, "perception_ground_anomalies", points(mid, ("a-1", 3.01, 0.56, 2)))  # wiggle
        rover_says(transport, "perception_ground_anomalies", points(mid, ("a-1", 3.02, 0.80, 3)))
        table = rows(client.get(f"/api/missions/{mid}/report.csv").content.decode("utf-8"))
    route_rows = [r for r in table if r and r[0].startswith("Rota revizyonları")][1:]
    assert [(r[1], r[3], r[4]) for r in route_rows] == [("1", "4", "3,0"), ("2", "6", "5,0")]
    hist = [r for r in table if r and r[0].startswith("Şüpheli nokta geçmişi")]
    assert "(2/3 değişiklik" in hist[0][0]  # the small wiggle stays in the database only
    assert [(r[3], r[7]) for r in hist[1:]] == [("ilk bildirim", "%55"), ("güncellendi", "%80")]


def test_summary_hides_small_wiggles_but_keeps_first_last_and_list_changes():
    def h(change, conf, aid="a"):
        return {"anomaly_id": aid, "change": change, "confidence": conf}
    changes = [h("new", 0.5), h("revised", 0.52), h("revised", 0.55), h("revised", 0.61), h("dropped", 0.61),
               h("back", 0.61), h("revised", 0.63), h("revised", 0.64)]
    assert [c["confidence"] for c in history_summary(changes)] == [0.5, 0.61, 0.61, 0.61, 0.64]
