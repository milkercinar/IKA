#!/usr/bin/env python3
"""Ground Station parity, continuity and latency measurement (EXP_GCS_004/005).

Run it from the repository root while the broker, the rover (Fake Rover or the
Gazebo Gateway) and the Ground Station backend are running:

    uv run --project ground_station/backend python ground_station/tools/gcs_latency.py

It listens twice to the same rover at the same time:
  * straight on the MQTT broker (what the rover really sent), and
  * on the backend WebSocket /ws (what the screen receives),
then compares the two. After a quiet listening phase it also sends a few
navigate + stop pairs through the backend HTTP API, the way the UI does.

Measured (all times on THIS computer's clock):
  1. Parity: every rover message seen on MQTT reaches the WebSocket with the same
     message_id and exactly the same JSON; nothing extra arrives. Messages the
     backend rejects (duplicate, stale retained, schema) are counted separately.
     The live 3D map (`mapping_cloud`) never goes on the WebSocket by design (the
     screen polls GET /api/map/live): it is counted apart ("http_only"), not as missing.
  2. Latency per topic: rover timestamp -> MQTT, rover timestamp -> WebSocket and
     the backend's own share (MQTT -> WebSocket). Rover timestamps have 1 ms
     resolution. If the rover runs on another computer its clock may differ, so
     the rover-based numbers are then only indicative (a warning is printed);
     the backend share and the command round trip never use the rover clock.
  3. Continuity on the WebSocket: messages, rate and the largest gap per topic,
     compared with the contract's stale_after_seconds.
  4. Command round trip: HTTP POST -> command on MQTT -> first mission_status for
     that mission on the WebSocket; stop -> `cancelled` on the WebSocket.

Pass/fail thresholds are fixed below BEFORE the runs (provisional, not team
targets). Simulation/test evidence only: no safety or clearance claim.
Exit code 0 = every criterion passed, 1 = a criterion failed, 2 = could not run.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

import paho.mqtt.client as mqtt
from websockets.sync.client import connect as ws_connect

from gs_backend.config import load_settings
from gs_backend.contract import Contract

# ---- criteria, fixed before the runs (EXP_GCS_005, 2026-12-01) ----
MAX_ROVER_TO_WS_P95_MS = 250.0     # rover message -> screen side (same computer)
MAX_BACKEND_P95_MS = 100.0         # MQTT -> WebSocket inside the backend
MAX_COMMAND_ACK_P95_MS = 500.0     # HTTP POST -> first mission_status on the WebSocket
MAX_STOP_P95_MS = 1000.0           # stop POST -> `cancelled` on the WebSocket
GRACE_S = 2.0                      # messages this close to the end may still be in flight
ANSWER_TIMEOUT_S = 10.0


def parse_ts(text: str) -> float:
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def pct(values: list[float], q: float) -> float | None:
    if not values:
        return None
    values = sorted(values)
    k = (len(values) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (k - lo)


def stats_ms(values: list[float]) -> dict:
    ms = [v * 1000.0 for v in values]
    if not ms:
        return {"n": 0}
    return {"n": len(ms), "p50": round(pct(ms, 0.5), 1), "p95": round(pct(ms, 0.95), 1),
            "max": round(max(ms), 1), "min": round(min(ms), 1)}


class Recorder:
    """Collects what arrives on MQTT and on the WebSocket, with arrival times."""

    def __init__(self, contract: Contract):
        self.contract = contract
        self.lock = threading.Lock()
        self.mqtt: dict[str, dict] = {}      # message_id -> {topic, t, msg, retained}
        self.ws: dict[str, dict] = {}        # message_id -> {topic, t, msg}
        self.ws_order: list[tuple[str, float]] = []   # (topic, t) for continuity
        self.commands: dict[str, float] = {}           # mission_id -> t command seen on MQTT
        self.mission_seen: dict[str, list[tuple[float, str]]] = {}  # mission_id -> [(t, state)]
        self.ws_extra_ids: list[str] = []
        self.answer = threading.Condition(self.lock)

    def on_mqtt(self, _c, _u, msg: mqtt.MQTTMessage) -> None:
        now = time.time()
        topic = self.contract.by_path(msg.topic)
        if topic is None:
            return
        try:
            message = json.loads(msg.payload)
        except ValueError:
            return
        with self.lock:
            if topic.is_command:
                mission_id = message.get("data", {}).get("mission_id")
                if mission_id and not msg.retain:
                    self.commands.setdefault(mission_id, now)
                return
            self.mqtt[message.get("message_id", f"?{now}")] = {
                "topic": topic.key, "t": now, "msg": message, "retained": bool(msg.retain)}

    def on_ws(self, event: dict) -> None:
        now = time.time()
        if event.get("type") != "rover_message":
            return
        message, key = event["message"], event["topic"]
        with self.lock:
            self.ws[message["message_id"]] = {"topic": key, "t": now, "msg": message}
            self.ws_order.append((key, now))
            if key == "mission_status":
                data = message["data"]
                self.mission_seen.setdefault(data["mission_id"], []).append((now, data["state"]))
                self.answer.notify_all()

    def wait_state(self, mission_id: str, states: tuple[str, ...] | None, timeout: float) -> float | None:
        """Arrival time of the first mission_status for mission_id (in `states`, if given)."""
        deadline = time.time() + timeout
        with self.lock:
            while True:
                for t, state in self.mission_seen.get(mission_id, []):
                    if states is None or state in states:
                        return t
                left = deadline - time.time()
                if left <= 0:
                    return None
                self.answer.wait(left)


def http(base: str, method: str, path: str, body: dict | None = None) -> tuple[int, object]:
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5.0) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"null")


def local_position(base: str) -> tuple[float, float]:
    _, snap = http(base, "GET", "/api/rover")
    entry = (snap or {}).get("pose", {}).get("local_map")
    if not entry:
        raise SystemExit("No local_map pose from the rover yet. Is the rover running?")
    pose = entry["message"]["data"]["pose"]
    return pose["x_m"], pose["y_m"]


def command_cycles(base: str, rec: Recorder, count: int, pause: float) -> list[dict]:
    cycles = []
    for i in range(count):
        x, y = local_position(base)
        dx = 0.5 if i % 2 == 0 else -0.5      # back and forth, the rover stays put
        t0 = time.time()
        code, reply = http(base, "POST", "/api/missions/navigate", {
            "coordinate_system": "local_map", "target": {"x_m": x + dx, "y_m": y, "yaw_rad": 0.0}})
        t_http = time.time()
        cycle = {"i": i + 1, "navigate_http": code}
        if code != 202:
            cycle["error"] = reply
            cycles.append(cycle)
            continue
        mission_id = reply["mission_id"]
        t_ack = rec.wait_state(mission_id, None, ANSWER_TIMEOUT_S)
        with rec.lock:
            t_cmd = rec.commands.get(mission_id)
        cycle.update(mission_id=mission_id, http_s=t_http - t0,
                     to_mqtt_s=None if t_cmd is None else t_cmd - t0,
                     to_ack_s=None if t_ack is None else t_ack - t0)
        rec.wait_state(mission_id, ("running",), ANSWER_TIMEOUT_S)
        t1 = time.time()
        code, _ = http(base, "POST", f"/api/missions/{mission_id}/stop", {"reason": "operator_request"})
        t_cancel = rec.wait_state(mission_id, ("cancelled", "completed", "failed"), ANSWER_TIMEOUT_S)
        with rec.lock:
            final = rec.mission_seen.get(mission_id, [(0, None)])[-1][1]
        cycle.update(stop_http=code, final_state=final,
                     stop_to_end_s=None if t_cancel is None else t_cancel - t1)
        cycles.append(cycle)
        time.sleep(pause)
    return cycles


# Topics the backend deliberately keeps off the WebSocket (and out of the snapshot):
# the live 3D map is big, the screen fetches the newest one from GET /api/map/live
# (MQTT 1.2.0, GS-LIVE-MAP-001). They are counted apart, not as missing.
HTTP_ONLY_TOPICS = ("mapping_cloud",)


def analyse(rec: Recorder, contract: Contract, t_start: float, t_end: float,
            rejected_before: dict, rejected_after: dict) -> dict:
    with rec.lock:
        mqtt_msgs = {k: v for k, v in rec.mqtt.items()
                     if not v["retained"] and t_start <= v["t"] <= t_end - GRACE_S}
        ws_msgs = dict(rec.ws)
        ws_order = list(rec.ws_order)
    missing, mismatch, per_topic = [], [], {}
    not_on_ws = {k: v for k, v in mqtt_msgs.items() if v["topic"] in HTTP_ONLY_TOPICS}
    mqtt_msgs = {k: v for k, v in mqtt_msgs.items() if v["topic"] not in HTTP_ONLY_TOPICS}
    for mid, m in mqtt_msgs.items():
        topic = per_topic.setdefault(m["topic"], {"rover_to_mqtt": [], "rover_to_ws": [], "backend": []})
        w = ws_msgs.get(mid)
        rover_t = parse_ts(m["msg"]["timestamp"])
        topic["rover_to_mqtt"].append(m["t"] - rover_t)
        if w is None:
            missing.append({"topic": m["topic"], "message_id": mid})
            continue
        if w["msg"] != m["msg"]:
            mismatch.append({"topic": m["topic"], "message_id": mid})
        topic["rover_to_ws"].append(w["t"] - rover_t)
        topic["backend"].append(w["t"] - m["t"])
    all_mqtt_ids = set(rec.mqtt)
    extra = [mid for mid, w in ws_msgs.items()
             if mid not in all_mqtt_ids and t_start <= w["t"] <= t_end]

    continuity = {}
    for key in sorted({k for k, _ in ws_order}):
        times = [t for k, t in ws_order if k == key and t_start <= t <= t_end]
        gaps = [b - a for a, b in zip(times, times[1:])]
        stale = contract[key].stale_after_seconds
        continuity[key] = {
            "messages": len(times),
            "rate_hz": round(len(times) / (t_end - t_start), 2) if t_end > t_start else None,
            "max_gap_s": round(max(gaps), 2) if gaps else None,
            "stale_after_s": stale,
            "gaps_over_stale": sum(g > stale for g in gaps) if stale else 0,
        }

    latency = {key: {name: stats_ms(vals) for name, vals in v.items()} for key, v in sorted(per_topic.items())}
    every = {name: stats_ms([x for v in per_topic.values() for x in v[name]])
             for name in ("rover_to_mqtt", "rover_to_ws", "backend")}
    rejected_delta = {k: rejected_after.get(k, 0) - rejected_before.get(k, 0)
                      for k in set(rejected_after) | set(rejected_before)}
    return {"compared": len(mqtt_msgs), "http_only": {t: sum(v["topic"] == t for v in not_on_ws.values())
                                                      for t in HTTP_ONLY_TOPICS},
            "missing_on_ws": missing, "json_mismatch": mismatch,
            "extra_on_ws": extra, "rejected_by_backend": rejected_delta,
            "latency_ms": latency, "latency_ms_all_topics": every, "continuity": continuity}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", help="backend address (default from .env GS_HTTP_HOST/PORT)")
    parser.add_argument("--listen", type=float, default=60.0, help="quiet listening seconds")
    parser.add_argument("--commands", type=int, default=20, help="navigate + stop pairs (0 = none)")
    parser.add_argument("--survey", metavar="X,Y X,Y ...",
                        help="start a survey of this local_map polygon when listening starts "
                             "(more traffic); it is stopped before the command pairs")
    parser.add_argument("--pause", type=float, default=1.0, help="seconds between command pairs")
    parser.add_argument("--label", default="fake", help="free text saved with the result, e.g. fake, gazebo")
    parser.add_argument("--out", type=Path, help="write the JSON result here as well")
    args = parser.parse_args()

    settings = load_settings()
    contract = Contract(settings.repo_root, settings.rover_id)
    base = (args.base or f"http://{settings.http_host}:{settings.http_port}").rstrip("/")
    try:
        code, health = http(base, "GET", "/api/health")
    except OSError as exc:
        print(f"Backend not reachable at {base}: {exc}. Start gs-backend first.", file=sys.stderr)
        return 2
    if code != 200 or not health.get("broker_connected"):
        print(f"Backend at {base} is not connected to the broker: {health}", file=sys.stderr)
        return 2

    rec = Recorder(contract)
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"gcs-latency-{int(time.time())}")
    if settings.mqtt_username:
        client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
    client.on_message = rec.on_mqtt
    client.connect(settings.mqtt_host, settings.mqtt_port, keepalive=30)
    for topic in contract.topics.values():
        client.subscribe(topic.path, qos=1)
    client.loop_start()

    ws_url = base.replace("http", "ws", 1) + "/ws"
    stop = threading.Event()

    def ws_loop():
        with ws_connect(ws_url, max_size=None) as ws:
            while not stop.is_set():
                try:
                    raw = ws.recv(timeout=0.5)
                except TimeoutError:
                    continue
                rec.on_ws(json.loads(raw))

    ws_thread = threading.Thread(target=ws_loop, daemon=True)
    ws_thread.start()
    time.sleep(1.5)                       # both listeners ready, retained burst over
    _, snap = http(base, "GET", "/api/rover")
    rejected_before = snap.get("rejected", {})
    t_start = time.time()
    print(f"Listening {args.listen:.0f} s on MQTT {settings.mqtt_host}:{settings.mqtt_port} and {ws_url} ...",
          file=sys.stderr)
    survey_id = None
    if args.survey:
        corners = [{"x_m": float(x), "y_m": float(y)} for x, y in (p.split(",") for p in args.survey.split())]
        code, reply = http(base, "POST", "/api/missions/survey", {"boundary": corners})
        if code != 202:
            print(f"Survey not accepted ({code}): {reply}", file=sys.stderr)
            return 2
        survey_id = reply["mission_id"]
    time.sleep(args.listen)
    if survey_id:
        with rec.lock:
            ended = any(s in ("completed", "failed", "cancelled") for _, s in rec.mission_seen.get(survey_id, []))
        if not ended:
            http(base, "POST", f"/api/missions/{survey_id}/stop", {"reason": "operator_request"})
            rec.wait_state(survey_id, ("cancelled", "completed", "failed"), ANSWER_TIMEOUT_S)
    cycles = []
    if args.commands:
        print(f"Sending {args.commands} navigate + stop pairs ...", file=sys.stderr)
        cycles = command_cycles(base, rec, args.commands, args.pause)
    time.sleep(GRACE_S + 0.5)
    t_end = time.time()
    _, snap = http(base, "GET", "/api/rover")
    stop.set()
    ws_thread.join(timeout=2)
    client.loop_stop()
    client.disconnect()

    result = {"label": args.label, "base": base, "survey": args.survey, "mqtt": f"{settings.mqtt_host}:{settings.mqtt_port}",
              "rover_id": settings.rover_id, "started": datetime.fromtimestamp(t_start).isoformat(timespec="seconds"),
              "duration_s": round(t_end - t_start, 1)}
    result.update(analyse(rec, contract, t_start, t_end, rejected_before, snap.get("rejected", {})))
    ok_cycles = [c for c in cycles if c.get("to_ack_s") is not None]
    result["commands"] = {
        "sent": len(cycles),
        "answered": len(ok_cycles),
        "cancelled": sum(c.get("final_state") == "cancelled" for c in cycles),
        "http_ms": stats_ms([c["http_s"] for c in ok_cycles]),
        "post_to_mqtt_ms": stats_ms([c["to_mqtt_s"] for c in ok_cycles if c.get("to_mqtt_s") is not None]),
        "post_to_ack_ms": stats_ms([c["to_ack_s"] for c in ok_cycles]),
        "stop_to_cancelled_ms": stats_ms([c["stop_to_end_s"] for c in cycles if c.get("stop_to_end_s") is not None]),
        "cycles": cycles,
    }

    failures, warnings = [], []
    if result["compared"] == 0:
        failures.append("no rover messages compared (is the rover publishing?)")
    if result["missing_on_ws"]:
        explained = sum(v for v in result["rejected_by_backend"].values() if v > 0)
        if len(result["missing_on_ws"]) > explained:
            failures.append(f"{len(result['missing_on_ws'])} rover messages never reached the WebSocket")
    if result["json_mismatch"]:
        failures.append(f"{len(result['json_mismatch'])} messages changed on the way to the WebSocket")
    if result["extra_on_ws"]:
        failures.append(f"{len(result['extra_on_ws'])} WebSocket messages the rover never sent")
    every = result["latency_ms_all_topics"]
    if every["rover_to_mqtt"].get("min", 0) < -5 or every["rover_to_mqtt"].get("p50", 0) > 1000:
        warnings.append("rover clock differs from this computer: rover-based latency is not reliable here; "
                        "use the backend share and the command round trip")
    elif every["rover_to_ws"].get("p95", 0) > MAX_ROVER_TO_WS_P95_MS:
        failures.append(f"rover -> WebSocket p95 {every['rover_to_ws']['p95']} ms > {MAX_ROVER_TO_WS_P95_MS}")
    if every["backend"].get("p95", 0) > MAX_BACKEND_P95_MS:
        failures.append(f"backend share p95 {every['backend']['p95']} ms > {MAX_BACKEND_P95_MS}")
    for key, c in result["continuity"].items():
        if c["gaps_over_stale"]:
            failures.append(f"{key}: {c['gaps_over_stale']} gaps longer than stale_after ({c['stale_after_s']} s)")
    cmd = result["commands"]
    if args.commands:
        if cmd["answered"] < cmd["sent"]:
            failures.append(f"{cmd['sent'] - cmd['answered']} of {cmd['sent']} commands got no answer")
        if cmd["cancelled"] < cmd["sent"]:
            failures.append(f"{cmd['sent'] - cmd['cancelled']} of {cmd['sent']} stops did not end in cancelled")
        if cmd["post_to_ack_ms"].get("p95", 0) > MAX_COMMAND_ACK_P95_MS:
            failures.append(f"command -> answer p95 {cmd['post_to_ack_ms']['p95']} ms > {MAX_COMMAND_ACK_P95_MS}")
        if cmd["stop_to_cancelled_ms"].get("p95", 0) > MAX_STOP_P95_MS:
            failures.append(f"stop -> cancelled p95 {cmd['stop_to_cancelled_ms']['p95']} ms > {MAX_STOP_P95_MS}")
    result["criteria"] = {"rover_to_ws_p95_ms": MAX_ROVER_TO_WS_P95_MS, "backend_p95_ms": MAX_BACKEND_P95_MS,
                          "command_ack_p95_ms": MAX_COMMAND_ACK_P95_MS, "stop_p95_ms": MAX_STOP_P95_MS}
    result["warnings"], result["failures"] = warnings, failures
    result["verdict"] = "PASSED" if not failures else "FAILED"

    text = json.dumps(result, ensure_ascii=False, indent=1)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    print(summary_lines(result), file=sys.stderr)
    return 0 if not failures else 1


def summary_lines(r: dict) -> str:
    a, c = r["latency_ms_all_topics"], r["commands"]
    lines = [
        "",
        f"== {r['verdict']} ({r['label']}, {r['duration_s']} s) ==",
        f"Parity: {r['compared']} rover messages compared, missing {len(r['missing_on_ws'])}, "
        f"changed {len(r['json_mismatch'])}, extra {len(r['extra_on_ws'])}"
        + "".join(f"; {t} {n} (HTTP only, not on WebSocket)" for t, n in r.get("http_only", {}).items() if n),
        f"Rover -> screen side (WebSocket): p50 {a['rover_to_ws'].get('p50')} ms, p95 {a['rover_to_ws'].get('p95')} ms, "
        f"max {a['rover_to_ws'].get('max')} ms",
        f"Backend share: p50 {a['backend'].get('p50')} ms, p95 {a['backend'].get('p95')} ms",
    ]
    if c["sent"]:
        lines.append(f"Commands: {c['answered']}/{c['sent']} answered, command -> answer p50 "
                     f"{c['post_to_ack_ms'].get('p50')} ms p95 {c['post_to_ack_ms'].get('p95')} ms; "
                     f"stop -> cancelled p95 {c['stop_to_cancelled_ms'].get('p95')} ms")
    lines += [f"WARNING: {w}" for w in r["warnings"]] + [f"FAIL: {f}" for f in r["failures"]]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
