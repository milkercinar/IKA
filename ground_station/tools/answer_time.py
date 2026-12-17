#!/usr/bin/env python3
"""How long does the rover take to answer a command? (EXP_GCS_009, TESLIM.md H2)

The screen shows "yanıt yok" when a command gets no mission_status within
GS_NO_ANSWER_S seconds (default 10, GS-SMALL-FIXES-001). That value must be longer
than the rover's real answer time, or the warning shows on every command. This tool
measures that time the way the screen sees it: HTTP POST (like the button) -> first
mission_status for that mission on the backend WebSocket /ws.

Run it from the repository root while the broker, the rover (Fake Rover or the Gazebo
Gateway) and the backend are running:

    uv run --project ground_station/backend python ground_station/tools/answer_time.py --label gazebo

Per kind (navigate, survey_area) it sends a few small commands near the rover and
stops each one as soon as it answers, so the rover stays where it is. It waits up to
--timeout seconds (default 60, much longer than 10) so a slow answer is measured, not
cut off. Run the backend with GS_NO_ANSWER_S=120 while measuring, so no "yanıt yok"
appears during the run.

The suggestion for GS_NO_ANSWER_S is twice the slowest answer, rounded up, at least
10 (today's default) and at most 120 (the allowed range). Simulation evidence only.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from websockets.sync.client import connect as ws_connect

from gs_backend.config import NO_ANSWER_RANGE_S, load_settings

DEFAULT_S = 10           # GS_NO_ANSWER_S default today
SAFETY_FACTOR = 2.0      # suggested value = factor x slowest answer
SURVEY_SIDE_M = 2.0      # small square next to the rover


def http(base: str, method: str, path: str, body: dict | None = None) -> tuple[int, object]:
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=10.0) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"null")


class Answers:
    """First mission_status per mission_id, as the screen receives it."""

    def __init__(self):
        self.first: dict[str, tuple[float, str]] = {}
        self.cond = threading.Condition()

    def on_ws(self, event: dict) -> None:
        if event.get("type") != "rover_message" or event.get("topic") != "mission_status":
            return
        data = event["message"]["data"]
        with self.cond:
            self.first.setdefault(data["mission_id"], (time.time(), data["state"]))
            self.cond.notify_all()

    def wait(self, mission_id: str, timeout: float) -> tuple[float, str] | None:
        deadline = time.time() + timeout
        with self.cond:
            while mission_id not in self.first:
                left = deadline - time.time()
                if left <= 0:
                    return None
                self.cond.wait(left)
            return self.first[mission_id]


def position(base: str) -> tuple[float, float]:
    _, snap = http(base, "GET", "/api/rover")
    entry = (snap or {}).get("pose", {}).get("local_map")
    if not entry:
        raise SystemExit("Rover'dan local_map konumu gelmiyor. Rover açık mı?")
    pose = entry["message"]["data"]["pose"]
    return pose["x_m"], pose["y_m"]


def command(base: str, kind: str, i: int) -> tuple[int, object]:
    x, y = position(base)
    if kind == "navigate":
        dx = 0.5 if i % 2 == 0 else -0.5
        return http(base, "POST", "/api/missions/navigate", {
            "coordinate_system": "local_map", "target": {"x_m": x + dx, "y_m": y, "yaw_rad": 0.0}})
    s = SURVEY_SIDE_M
    corners = [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]
    return http(base, "POST", "/api/missions/survey",
                {"boundary": [{"x_m": a, "y_m": b} for a, b in corners]})


def stats(values: list[float]) -> dict:
    if not values:
        return {"n": 0}
    v = sorted(values)
    p95 = v[min(len(v) - 1, math.ceil(0.95 * len(v)) - 1)]
    return {"n": len(v), "min_s": round(v[0], 3), "p50_s": round(v[len(v) // 2], 3),
            "p95_s": round(p95, 3), "max_s": round(v[-1], 3)}


def suggest(slowest: float | None) -> int | None:
    if slowest is None:
        return None
    lo, hi = NO_ANSWER_RANGE_S
    return int(min(hi, max(lo, DEFAULT_S, math.ceil(SAFETY_FACTOR * slowest))))


def run_kind(base: str, answers: Answers, kind: str, count: int, timeout: float, pause: float) -> dict:
    times, rows = [], []
    for i in range(count):
        t0 = time.time()
        code, reply = command(base, kind, i)
        row = {"kind": kind, "i": i + 1, "http": code}
        if code != 202:
            row["error"] = reply
            rows.append(row)
            continue
        mid = reply["mission_id"]
        got = answers.wait(mid, timeout)
        row["mission_id"] = mid
        if got is None:
            row["answer_s"] = None
        else:
            row["answer_s"] = round(got[0] - t0, 3)
            row["first_state"] = got[1]
            times.append(got[0] - t0)
        http(base, "POST", f"/api/missions/{mid}/stop", {"reason": "operator_request"})
        rows.append(row)
        time.sleep(pause)
    return {"stats": stats(times), "no_answer": sum(r.get("answer_s") is None and r["http"] == 202 for r in rows),
            "refused": sum(r["http"] != 202 for r in rows), "rows": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", help="backend address (default from .env GS_HTTP_HOST/PORT)")
    parser.add_argument("--navigate", type=int, default=10, help="navigate commands (0 = none)")
    parser.add_argument("--survey", type=int, default=3, help="survey_area commands (0 = none)")
    parser.add_argument("--timeout", type=float, default=60.0, help="longest wait for an answer, seconds")
    parser.add_argument("--pause", type=float, default=2.0, help="seconds between commands")
    parser.add_argument("--label", default="fake", help="free text saved with the result, e.g. fake, gazebo")
    parser.add_argument("--out", type=Path, help="append the JSON result here (JSON lines)")
    args = parser.parse_args()

    settings = load_settings()
    base = (args.base or f"http://{settings.http_host}:{settings.http_port}").rstrip("/")
    try:
        code, health = http(base, "GET", "/api/health")
    except OSError as exc:
        print(f"Backend'e ulaşılamadı ({base}): {exc}", file=sys.stderr)
        return 2
    if code != 200 or not health.get("broker_connected"):
        print(f"Backend broker'a bağlı değil: {health}", file=sys.stderr)
        return 2

    answers = Answers()
    stop = threading.Event()

    def ws_loop():
        with ws_connect(base.replace("http", "ws", 1) + "/ws", max_size=None) as ws:
            while not stop.is_set():
                try:
                    raw = ws.recv(timeout=0.5)
                except TimeoutError:
                    continue
                answers.on_ws(json.loads(raw))

    threading.Thread(target=ws_loop, daemon=True).start()
    time.sleep(1.5)

    kinds = {}
    for kind, count in (("navigate", args.navigate), ("survey_area", args.survey)):
        if count > 0:
            print(f"{kind}: {count} komut ...", file=sys.stderr)
            kinds[kind] = run_kind(base, answers, kind, count, args.timeout, args.pause)
    stop.set()

    every = [r["answer_s"] for k in kinds.values() for r in k["rows"] if r.get("answer_s") is not None]
    slowest = max(every) if every else None
    no_answer = sum(k["no_answer"] for k in kinds.values())
    result = {
        "experiment": "EXP_GCS_009", "label": args.label,
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "rover_id": settings.rover_id, "timeout_s": args.timeout,
        "kinds": {k: {"stats": v["stats"], "no_answer": v["no_answer"], "refused": v["refused"]} for k, v in kinds.items()},
        "slowest_s": None if slowest is None else round(slowest, 3),
        "no_answer_within_timeout": no_answer,
        "suggested_gs_no_answer_s": suggest(slowest),
        "rows": [r for k in kinds.values() for r in k["rows"]],
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("a", encoding="utf-8") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")

    for k, v in result["kinds"].items():
        s = v["stats"]
        print(f"{k}: {s.get('n', 0)} yanıt, p50 {s.get('p50_s')} sn, en yavaş {s.get('max_s')} sn, "
              f"yanıtsız {v['no_answer']}, reddedilen {v['refused']}")
    if slowest is None:
        print("Hiç yanıt gelmedi: rover komutları alıyor mu? Önerilen değer yok.")
        return 1
    print(f"En yavaş yanıt {slowest:.2f} sn -> önerilen GS_NO_ANSWER_S={result['suggested_gs_no_answer_s']}"
          f" (varsayılan {DEFAULT_S})")
    return 1 if no_answer else 0


if __name__ == "__main__":
    sys.exit(main())
