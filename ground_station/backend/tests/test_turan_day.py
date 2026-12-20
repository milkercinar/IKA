"""ground_station/tools/answer_time.py and turan_day.py (TESLIM H2, H11): bookkeeping, no broker."""

from __future__ import annotations

import importlib.util
import json
import threading

from gs_backend.config import find_repo_root

TOOLS = find_repo_root() / "ground_station" / "tools"


def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


at = load("answer_time")
day = load("turan_day")


def test_suggestion_is_twice_the_slowest_within_range():
    assert at.suggest(None) is None
    assert at.suggest(0.05) == 10          # fast rover: keep today's default
    assert at.suggest(7.2) == 15           # 2 x 7.2 = 14.4 -> 15
    assert at.suggest(80) == 120           # never above the allowed range


def test_stats():
    assert at.stats([]) == {"n": 0}
    s = at.stats([0.3, 0.1, 0.2, 0.4])
    assert (s["n"], s["min_s"], s["max_s"]) == (4, 0.1, 0.4)


def test_answers_keep_the_first_mission_status_only():
    answers = at.Answers()
    def ws(state):
        return {"type": "rover_message", "topic": "mission_status",
                "message": {"data": {"mission_id": "m1", "state": state}}}
    threading.Timer(0.05, lambda: answers.on_ws(ws("accepted"))).start()
    got = answers.wait("m1", 2.0)
    assert got is not None and got[1] == "accepted"
    answers.on_ws(ws("running"))
    assert answers.first["m1"][1] == "accepted"
    assert answers.wait("other", 0.05) is None
    answers.on_ws({"type": "rover_message", "topic": "telemetry_status", "message": {"data": {}}})
    assert list(answers.first) == ["m1"]


def test_summary_helpers(tmp_path):
    assert day.last_line("ok\nwarning: The `UV_NATIVE_TLS` thing\n") == "ok"
    f = tmp_path / "r.jsonl"
    f.write_text("\n".join(json.dumps(x) for x in [
        {"phase": "demo", "id": "D1", "title": "a", "ok": True},
        {"phase": "demo", "id": "D2", "title": "b", "ok": False},
        {"phase": "errors", "id": "E1", "title": "c", "ok": True}]) + "\n")
    assert day.phase_checks(f, "demo") == "1/2 geçti; kalan: D2 b"
    assert day.phase_checks(f, "errors") == "1/1 geçti"


def test_endpoint_file_must_have_an_address(tmp_path, monkeypatch):
    gw = tmp_path / "ground_station" / "gateways"
    gw.mkdir(parents=True)
    monkeypatch.setattr(day, "ROOT", tmp_path)
    assert "yok" in day.endpoint_problem("gazebo")
    (gw / "gazebo.env").write_text("MQTT_HOST=\nMQTT_PORT=1883\n")
    assert "MQTT_HOST boş" in day.endpoint_problem("gazebo")
    (gw / "gazebo.env").write_text("MQTT_HOST=100.0.0.1\n")
    assert day.endpoint_problem("gazebo") is None
