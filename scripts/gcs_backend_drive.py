#!/usr/bin/env python3
"""Drive a running Ground Station backend over HTTP, as the UI would (EXP_GCS_003).

Provider-neutral: the backend may be connected to the Fake Rover or to the
Gazebo Gateway; this script does not know which and sends the same requests:
  1. two requests the backend itself refuses (WGS84 navigate -> 409, two-corner
     survey -> 422);
  2. a survey of --polygon until the mission ends;
  3. a second survey, stopped after --stop-after seconds;
  4. navigate to --target, then return home.
It prints one JSON summary (states seen, final survey phase, event kinds, rejected
counters, forbidden-wording hits) and exits 1 if a provider-neutral criterion fails.
Ground-truth checks (anomaly or arrival error) need the simulator and live in
rover_bringup/test/test_sim_ground_station_backend.py.

Standard library only. Simulation/test evidence only: no safety or clearance claim.
"""

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request

FORBIDDEN = re.compile(r"(?i)\b(safe|clear|cleared|mine-free|güvenli|temiz|mayınsız)\b")
NEGATIONS = ("güvenli demek değil", "not a safety certification")
HARD_REJECTIONS = ("invalid_json", "schema_invalid", "rover_id_mismatch")
TERMINAL = ("completed", "failed", "cancelled")
NO_ANSWER_S = 120.0  # no mission/status at all for a command this long -> give up on it


class Backend:
    def __init__(self, base: str):
        self.base = base.rstrip("/")

    def call(self, method: str, path: str, body: dict | None = None):
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(self.base + path, data=data, method=method,
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=5.0) as response:
                return response.status, json.loads(response.read() or b"null")
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read() or b"null")

    def mission(self, mission_id: str) -> dict:
        _, missions = self.call("GET", "/api/missions")
        return next((m for m in missions if m["mission_id"] == mission_id), {})

    def survey_status(self, mission_id: str):
        _, snap = self.call("GET", "/api/rover")
        entry = snap["topics"].get("mission_survey_status")
        if entry and entry["message"]["data"].get("mission_id") == mission_id:
            return entry["message"]["data"]
        return None

    def follow(self, mission_id: str, timeout_s: float, stop_after_s: float | None = None) -> dict:
        states, started, stopped = [], time.monotonic(), None
        while time.monotonic() - started < timeout_s:
            state = self.mission(mission_id).get("state")
            if not states or states[-1] != state:
                states.append(state)
            if state in TERMINAL:
                break
            if state is None and time.monotonic() - started > NO_ANSWER_S:
                break  # the rover never answered the command
            if stop_after_s is not None and stopped is None and state == "running" and \
                    time.monotonic() - started >= stop_after_s:
                code, _ = self.call("POST", f"/api/missions/{mission_id}/stop", {"reason": "operator_request"})
                stopped = (time.monotonic(), code)
            time.sleep(0.5)
        result = {"states": states, "wall_s": round(time.monotonic() - started, 1)}
        if stopped:
            result["stop_http"] = stopped[1]
            result["stop_to_terminal_s"] = round(time.monotonic() - stopped[0], 1)
        return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--polygon", default="1,0 4.5,0 4.5,2.8 1,2.8", help="x,y corners in local_map metres")
    parser.add_argument("--target", default="2.0,-1.5")
    parser.add_argument("--stop-after", type=float, default=20.0)
    parser.add_argument("--timeout", type=float, default=2400.0)
    args = parser.parse_args()
    backend = Backend(args.base)
    corners = [{"x_m": float(x), "y_m": float(y)} for x, y in (p.split(",") for p in args.polygon.split())]
    tx, ty = (float(v) for v in args.target.split(","))
    summary, failures = {"base": args.base}, []

    def check(ok: bool, what: str):
        if not ok:
            failures.append(what)

    code, health = backend.call("GET", "/api/health")
    summary["health"] = health
    check(code == 200 and health.get("broker_connected"), "backend not connected to the broker")

    code, _ = backend.call("POST", "/api/missions/navigate",
                           {"coordinate_system": "wgs84", "target": {"latitude_deg": 39.9, "longitude_deg": 32.8}})
    summary["wgs84_navigate_http"] = code
    check(code == 409, "WGS84 navigate not refused with 409")
    code, _ = backend.call("POST", "/api/missions/survey", {"boundary": corners[:2]})
    summary["two_corner_survey_http"] = code
    check(code == 422, "two-corner survey not refused with 422")

    runs = {}
    for label, path, body, stop_after in (
            ("survey", "/api/missions/survey", {"boundary": corners}, None),
            ("survey_stopped", "/api/missions/survey", {"boundary": corners}, args.stop_after),
            ("navigate", "/api/missions/navigate",
             {"coordinate_system": "local_map", "target": {"x_m": tx, "y_m": ty, "yaw_rad": 0.0}}, None),
            ("return_home", "/api/missions/return_home", {"reason": "operator_request"}, None)):
        code, reply = backend.call("POST", path, body)
        run = {"http": code}
        if code == 202:
            mission_id = reply["mission_id"]
            run.update(backend.follow(mission_id, args.timeout, stop_after))
            time.sleep(3.0)
            if label.startswith("survey"):
                status = backend.survey_status(mission_id)
                run["phase"] = status and status["phase"]
                run["completion_code"] = status and status.get("completion_code")
                run["suspected_hazard_count"] = status and status.get("suspected_hazard_count")
            _, events = backend.call("GET", "/api/events?limit=500")
            run["event_kinds"] = sorted({e["kind"] for e in events if e.get("mission_id") == mission_id})
        runs[label] = run
    summary["runs"] = runs

    survey, stopped = runs["survey"], runs["survey_stopped"]
    check(survey.get("http") == 202 and survey.get("states", [None])[-1] == "completed", "survey not completed")
    check("failed" not in survey.get("states", []), "survey failed")
    check(survey.get("phase") in ("completed", "partial"), "survey phase not completed/partial")
    check({"command_sent", "mission_state", "survey_phase"} <= set(survey.get("event_kinds", [])),
          "survey events missing")
    if survey.get("suspected_hazard_count"):
        check("survey_hazard" in survey.get("event_kinds", []), "suspected hazard without a candidate event")
    check(stopped.get("stop_http") == 202 and stopped.get("states", [None])[-1] == "cancelled",
          "stopped survey not cancelled")
    check(stopped.get("stop_to_terminal_s", 1e9) <= 15.0, "stop took longer than 15 s")
    check(stopped.get("phase") == "cancelled", "stopped survey phase not cancelled")
    for label in ("navigate", "return_home"):
        check(runs[label].get("http") == 202 and runs[label].get("states", [None])[-1] == "completed",
              f"{label} not completed")

    _, snap = backend.call("GET", "/api/rover")
    summary["rejected"] = snap["rejected"]
    for reason in HARD_REJECTIONS:
        check(snap["rejected"].get(reason, 0) == 0, f"backend rejected {reason}")
    _, events = backend.call("GET", "/api/events?limit=500")
    texts = [e["text"] for e in events]
    hits = []
    for text in texts:
        cleaned = text
        for negation in NEGATIONS:
            cleaned = cleaned.replace(negation, "")
        if FORBIDDEN.search(cleaned):
            hits.append(text)
    summary["forbidden_wording"] = hits
    summary["rover_silent_events"] = sum(e["kind"] == "rover_silent" for e in events)
    check(not hits, "forbidden wording in the event log")
    summary["failures"] = failures
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
