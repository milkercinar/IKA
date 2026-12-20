"""GS-FAILURE-REASONS-001: Turkish failure reasons in the event log, same table as the screen."""

import re
from pathlib import Path

from gs_backend.events import EventLog, RoverWatch
from gs_backend.failures import FAILURE_LABELS, failure_text

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "src" / "failures.ts"


def test_known_code_is_turkish_with_the_code():
    assert failure_text("GOAL_OUTSIDE_MAP", "The goal lies outside the mapped area") == (
        "Hedef haritalanan alanın dışında, kod GOAL_OUTSIDE_MAP"
    )


def test_unknown_code_and_no_code():
    assert failure_text("NEW_CODE", "x") == "NEW_CODE"
    assert failure_text(None, "Stopped: operator") == "Stopped: operator"
    assert failure_text(None, None) == ""


def test_backend_and_screen_tables_are_equal():
    ts = FRONTEND.read_text(encoding="utf-8")
    body = ts.split("FAILURE_LABELS: Record<string, string> = {", 1)[1].split("\n};", 1)[0]
    pairs = dict(re.findall(r'(\w+):\s*"([^"]*)"', body))
    assert pairs == FAILURE_LABELS


def test_failed_mission_event_says_why_in_turkish():
    log = EventLog()
    watch = RoverWatch(log)
    msg = lambda state, code=None, detail="": {  # noqa: E731
        "rover_id": "r", "message_id": state, "timestamp": "2026-12-03T00:00:00Z",
        "data": {"mission_id": "m-1234567890", "state": state, "progress_percent": 0,
                 "detail": detail, "error_code": code},
    }
    watch.on_accepted("mission_status", msg("running"))
    watch.on_accepted("mission_status", msg("failed", "GOAL_NOT_TRAVERSABLE", "... Stopped 3.4 m from the goal."))
    text = [e["text"] for e in log.recent() if e["kind"] == "mission_state"][-1]
    assert text.startswith("Görev m-123456: sürüyor → başarısız (Hedef geçilmez zeminde")
    assert text.endswith(", kod GOAL_NOT_TRAVERSABLE)")


def test_fault_tables_are_equal_and_turkish_in_the_event_log():
    from gs_backend.failures import FAULT_LABELS

    ts = FRONTEND.read_text(encoding="utf-8")
    body = ts.split("FAULT_LABELS: Record<string, string> = {", 1)[1].split("\n};", 1)[0]
    assert dict(re.findall(r'(\w+):\s*"([^"]*)"', body)) == FAULT_LABELS
    log = EventLog()
    watch = RoverWatch(log)
    watch.on_accepted("telemetry_status", {
        "rover_id": "r", "message_id": "s1", "timestamp": "2026-12-17T00:00:00Z",
        "data": {"operating_state": "autonomous", "health": "warning", "runtime_mode": "fake",
                 "fault_codes": ["LOCALIZATION_LOST", "NEW_FAULT"]}})
    text = [e["text"] for e in log.recent() if e["kind"] == "rover_status"][-1]
    assert text.endswith(": Konum kaybı (araç bekliyor, tarama yok) (LOCALIZATION_LOST); NEW_FAULT")
