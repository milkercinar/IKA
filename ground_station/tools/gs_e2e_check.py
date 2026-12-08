#!/usr/bin/env python3
"""Ground Station end-to-end demo, operator-error and video-transport check (EXP_GCS_006, W09).

The tool behaves like an operator: it only uses the backend HTTP API (the same
calls the screen makes) and reads the answers back from the API and the event
log. A side listener on the MQTT broker counts what really left the Ground
Station, so "nothing was sent" can be proven, and checks that no video travels
over MQTT. It never talks to the rover directly.

Run it from the repository root while the broker, the rover (Fake Rover or the
Gazebo Gateway) and the backend are running. One call = one phase; the B script
of GS-E2E-DEMO-001 starts/stops the programs between phases:

    uv run --project ground_station/backend python ground_station/tools/gs_e2e_check.py demo --out r.jsonl
    ...                                                    errors | rover_off | rover_back |
                                                           broker_off | broker_back |
                                                           video | video_lost | video_back
    uv run --project ground_station/backend python ground_station/tools/gs_e2e_check.py report --out r.jsonl

Phases (what the B script did right before):
  demo         everything running: connect, navigate, survey (with suspected
               points), voice draft -> approve, stop, return home, event log,
               and "no video on MQTT"
  errors       everything running: operator mistakes are refused with a clear
               code and NOTHING reaches the broker; a rover refusal is shown
  rover_off    rover stopped: "rover silent" warning; a command gets "no answer"
  rover_back   rover started again: "rover back", commands answered again
  broker_off   broker stopped: backend says so, commands refused (503), nothing
               is queued; a voice draft stays approvable
  broker_back  broker started again: reconnect, rover heard, the saved draft is sent
  video        MediaMTX + camera running: RTSP stream and WHEP endpoint, backend
               only gives the address
  video_lost   camera (--what camera) or MediaMTX (--what server) stopped: stream
               gone, control link unaffected
  video_back   started again: stream back by itself; time is measured
  report       reads all results, prints a table, exit 0 only if all passed

Results: one JSON line per check in --out. Thresholds are fixed below BEFORE the
runs (provisional, not team targets). Simulation evidence only: no safety claim.
Exit code 0 = all checks of the phase passed, 1 = a check failed, 2 = could not run.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import paho.mqtt.client as mqtt

from gs_backend.config import load_settings
from gs_backend.contract import Contract

# ---- thresholds, fixed before the runs (EXP_GCS_006, 2026-12-02) ----
NAVIGATE_TIMEOUT_S = 60.0       # short Fake Rover drive (0.5 m/s) must finish
SURVEY_TIMEOUT_S = 300.0        # 24 m² survey must reach a final phase
STOP_MAX_MS = 2000.0            # stop POST -> cancelled
ARRIVE_TOLERANCE_M = 0.5        # pose vs target after "completed"
SILENT_WARN_MAX_S = 15.0        # rover stopped -> "rover silent" event (backend: 10 s)
NO_ANSWER_MAX_S = 14.0          # command to a stopped rover -> "no answer" (backend: 10 s)
BROKER_STATE_MAX_S = 5.0        # broker stopped/started -> /api/health says so
RECONNECT_MAX_S = 20.0          # broker back -> rover data on screen again
VIDEO_BACK_MAX_S = 15.0         # camera/MediaMTX back -> stream playable again
MIN_VIDEO_FPS = 8.0             # decoded WebRTC frames per second (fake camera sends 15)
WHEP_STEP_TIMEOUT_S = 10.0      # each WebRTC step (answer, connection, first frame)
WHEP_TRIES = 2                  # the first playback on a computer may be slow (e.g. macOS firewall question)
MAX_MQTT_PAYLOAD_B = 64 * 1024  # largest MQTT message; a video frame would be far bigger
# MQTT 1.2.0 live 3D map (ADR 2026-12-03): at most 40 000 points, ~320 kB base64 per message.
# It is the one big message on purpose, so it has its own limit and the 64 kB rule stays for the rest.
LIVE_MAP_PATH_END = "/mapping/cloud"
MAX_LIVE_MAP_PAYLOAD_B = 400 * 1024
LIVE_MAP_WAIT_S = 12.0          # the rover sends the map every 5 s
SURVEY_BOX = [(0, 0), (6, 0), (6, 4), (0, 4)]  # 24 m², inside the Fake Rover limits
HOME = (0.0, 0.0)               # Fake Rover is started with --home 0,0


# ---------------------------------------------------------------- helpers

class Run:
    """Collects the checks of one phase and appends them to the result file."""

    def __init__(self, phase: str, out: Path | None):
        self.phase, self.out, self.items = phase, out, []

    def check(self, cid: str, title: str, ok: bool, detail: str = "", **extra) -> bool:
        item = {"phase": self.phase, "id": cid, "title": title, "ok": bool(ok), "detail": detail, **extra}
        self.items.append(item)
        print(f"  [{'GEÇTİ' if ok else 'KALDI'}] {cid} {title}" + (f" — {detail}" if detail else ""), flush=True)
        if self.out:
            with self.out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        return ok

    def passed(self) -> bool:
        return all(i["ok"] for i in self.items)


class Api:
    def __init__(self, base: str):
        self.base = base.rstrip("/")

    def call(self, method: str, path: str, body: dict | None = None, timeout: float = 5.0) -> tuple[int, object]:
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"} if data else {})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.loads(e.read() or b"null")
            except ValueError:
                return e.code, None

    def get(self, path: str):
        return self.call("GET", path)[1]

    def error_code(self, body) -> str | None:
        """Backend errors: {"detail": {"error": CODE}}; FastAPI's own body check: {"detail": [...]}."""
        detail = body.get("detail") if isinstance(body, dict) else None
        if isinstance(detail, dict):
            return detail.get("error")
        return "REQUEST_INVALID" if isinstance(detail, list) else None

    # what the screen shows
    def mission(self, mission_id: str) -> dict | None:
        return next((m for m in self.get("/api/missions") or [] if m["mission_id"] == mission_id), None)

    def pose(self) -> tuple[float, float] | None:
        entry = (self.get("/api/rover") or {}).get("pose", {}).get("local_map")
        if not entry:
            return None
        p = entry["message"]["data"]["pose"]
        return p["x_m"], p["y_m"]

    def topic(self, key: str) -> dict | None:
        return (self.get("/api/rover") or {}).get("topics", {}).get(key)

    def events(self, after_id: int = 0) -> list[dict]:
        return [e for e in self.get("/api/events?limit=500") or [] if int(e["id"]) > after_id]

    def last_event_id(self) -> int:
        ev = self.get("/api/events?limit=1") or []
        return int(ev[-1]["id"]) if ev else 0

    def navigate(self, x: float, y: float):
        return self.call("POST", "/api/missions/navigate",
                         {"coordinate_system": "local_map", "target": {"x_m": x, "y_m": y, "yaw_rad": 0}})

    def survey(self, corners):
        return self.call("POST", "/api/missions/survey", {"boundary": [{"x_m": x, "y_m": y} for x, y in corners]})


def wait_for(fn, timeout: float, every: float = 0.2):
    """Calls fn until it returns something truthy; returns (value, seconds) or (None, timeout)."""
    t0 = time.monotonic()
    while True:
        value = fn()
        if value:
            return value, time.monotonic() - t0
        if time.monotonic() - t0 > timeout:
            return None, timeout
        time.sleep(every)


def mission_state(api: Api, mid: str, states: tuple[str, ...], timeout: float, every: float = 0.2):
    def done():
        m = api.mission(mid)
        return m if m and m.get("state") in states else None
    return wait_for(done, timeout, every)


def arrived(api: Api, x: float, y: float) -> tuple[float, float] | None:
    """Pose near (x, y); waits a little for the next pose message after "completed"."""
    def near():
        p = api.pose()
        return p if p and abs(p[0] - x) <= ARRIVE_TOLERANCE_M and abs(p[1] - y) <= ARRIVE_TOLERANCE_M else None
    return wait_for(near, 3.0)[0]


def event_kinds(api: Api, after: int) -> list[str]:
    return [e["kind"] for e in api.events(after)]


class BrokerWatch:
    """Side listener on the broker: what left the Ground Station, and what travels on MQTT at all."""

    def __init__(self, settings, contract: Contract):
        self.contract = contract
        self.commands: list[str] = []
        self.topics: dict[str, int] = {}
        self.max_payload = 0      # every topic except the live 3D map
        self.max_map_payload = 0  # mapping/cloud (MQTT 1.2.0)
        self.lock = threading.Lock()
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"gs-e2e-check-{int(time.time())}")
        if settings.mqtt_username:
            self.client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
        self.client.on_message = self._on_message
        self.client.connect(settings.mqtt_host, settings.mqtt_port, keepalive=30)
        self.client.subscribe("#", qos=1)
        self.client.loop_start()
        time.sleep(1.0)  # let retained messages arrive before counting starts
        with self.lock:
            self.commands.clear()

    def _on_message(self, _c, _u, msg) -> None:
        with self.lock:
            self.topics[msg.topic] = self.topics.get(msg.topic, 0) + 1
            if msg.topic.endswith(LIVE_MAP_PATH_END):
                self.max_map_payload = max(self.max_map_payload, len(msg.payload))
            else:
                self.max_payload = max(self.max_payload, len(msg.payload))
            if "/command/" in msg.topic and not msg.retain:
                self.commands.append(msg.topic)

    def sent(self) -> int:
        with self.lock:
            return len(self.commands)

    def unknown_topics(self) -> list[str]:
        known = {t.path for t in self.contract.topics.values()}
        with self.lock:
            return sorted(t for t in self.topics if t not in known)

    def close(self) -> None:
        self.client.loop_stop()
        self.client.disconnect()


def nothing_sent(watch: BrokerWatch, before: int) -> tuple[bool, str]:
    time.sleep(0.5)
    n = watch.sent() - before
    return n == 0, f"broker'a giden komut: {n}"


# ---------------------------------------------------------------- phases

def phase_demo(run: Run, api: Api, watch: BrokerWatch, state: dict) -> None:
    ev0 = api.last_event_id()
    health = api.get("/api/health") or {}
    run.check("D1", "Backend açık, broker bağlı", health.get("broker_connected") is True,
              f"rover_id {health.get('rover_id')}, sözleşme {health.get('contract_version')}")
    status, waited = wait_for(lambda: (t := api.topic("telemetry_status")) and not t["stale"] and t, 15)
    run.check("D2", "Rover verisi ekranda (taze durum mesajı)", status is not None,
              f"{waited:.1f} s" + (f", mod {status['message']['data']['runtime_mode']}" if status else ""))

    code, body = api.navigate(2.0, 1.0)
    mid = (body or {}).get("mission_id", "")
    m, took = mission_state(api, mid, ("completed", "failed", "cancelled"), NAVIGATE_TIMEOUT_S) if code == 202 else (None, 0)
    pose = arrived(api, 2.0, 1.0)
    run.check("D3", "Noktaya git (2, 1) tamamlandı ve rover hedefte", code == 202 and m is not None
              and m["state"] == "completed" and pose is not None,
              f"HTTP {code}, durum {m and m['state']}, {took:.1f} s, konum {pose or api.pose()}")

    code, body = api.survey(SURVEY_BOX)
    sid = (body or {}).get("mission_id", "")
    run.check("D4", "Alan taraması kabul edildi (24 m²)", code == 202, f"HTTP {code}")

    def survey_final():
        t = api.topic("mission_survey_status")
        d = t and t["message"]["data"]
        return d if d and d["mission_id"] == sid and d["phase"] in ("completed", "partial", "failed") else None

    def anomalies():
        t = api.topic("perception_ground_anomalies")
        d = t and t["message"]["data"]
        return d if d and d["mission_id"] == sid and d["anomalies"] else None

    found, t_anom = wait_for(anomalies, SURVEY_TIMEOUT_S, every=0.5)
    route = api.topic("navigation_survey_route")
    run.check("D5", "Tarama rotası ve şüpheli nokta ekranda", found is not None and route is not None,
              f"şüpheli nokta {len(found['anomalies']) if found else 0} ({t_anom:.0f}. s), rota {'var' if route else 'yok'}")
    final, t_fin = wait_for(survey_final, SURVEY_TIMEOUT_S, every=0.5)
    run.check("D6", "Tarama son durumu geldi (completed/partial)", final is not None and final["phase"] != "failed",
              f"{final and final['phase']}, %{final and round(final.get('progress_percent', 0))}, "
              f"şüpheli bölge {final and final.get('suspected_hazard_count')}, {t_fin:.0f} s")
    det = api.topic("perception_detections")
    run.check("D7", "Tespit mesajları geliyor (kamera kutuları)", det is not None,
              "" if det else "perception_detections hiç gelmedi")

    code, draft = api.call("POST", "/api/drafts", {"text": "x 1 y 2 noktasına git", "source": "typed"})
    ready = code == 201 and draft and draft["status"] == "ready" and draft["action"] == "navigate_to"
    code2, body2 = api.call("POST", f"/api/drafts/{draft['draft_id']}/approve") if ready else (0, None)
    vid = (body2 or {}).get("mission_id", "")
    m, took = mission_state(api, vid, ("completed", "failed", "cancelled"), NAVIGATE_TIMEOUT_S) if code2 == 202 else (None, 0)
    run.check("D8", "Yazılı/sesli istek -> taslak -> onay -> görev tamamlandı", bool(ready) and m is not None
              and m["state"] == "completed", f"taslak {draft and draft.get('summary')}, onay HTTP {code2}, "
              f"durum {m and m['state']}")

    code, body = api.navigate(8.0, 6.0)
    nid = (body or {}).get("mission_id", "")
    running, _ = mission_state(api, nid, ("running",), 10)
    t0 = time.monotonic()
    code_s, _ = api.call("POST", f"/api/missions/{nid}/stop", {"reason": "operator_request"})
    m, _ = mission_state(api, nid, ("cancelled",), 10, every=0.02)
    stop_ms = (time.monotonic() - t0) * 1000
    run.check("D9", "Durdur: giden görev iptal oldu", running is not None and code_s == 202 and m is not None
              and stop_ms <= STOP_MAX_MS, f"durdur -> cancelled {stop_ms:.0f} ms (sınır {STOP_MAX_MS:.0f})",
              ms=round(stop_ms))

    code, body = api.call("POST", "/api/missions/return_home", {"reason": "operator_request"})
    hid = (body or {}).get("mission_id", "")
    m, took = mission_state(api, hid, ("completed", "failed", "cancelled"), NAVIGATE_TIMEOUT_S * 2) if code == 202 else (None, 0)
    pose = arrived(api, *HOME)
    run.check("D10", "Eve dön tamamlandı, rover evde", m is not None and m["state"] == "completed" and pose is not None,
              f"durum {m and m['state']}, {took:.1f} s, konum {pose or api.pose()}")

    kinds = set(event_kinds(api, ev0))
    need = {"command_sent", "mission_state", "survey_phase", "hazard_new", "draft_created", "draft_approved"}
    run.check("D11", "Olay kaydı demo adımlarını yazdı", need <= kinds, f"eksik: {sorted(need - kinds) or 'yok'}")

    unknown = watch.unknown_topics()
    run.check("D12", "MQTT'de video yok: yalnız sözleşme konuları, küçük mesajlar (3B harita ayrı sınırla)",
              not unknown and watch.max_payload <= MAX_MQTT_PAYLOAD_B
              and watch.max_map_payload <= MAX_LIVE_MAP_PAYLOAD_B,
              f"{len(watch.topics)} konu, en büyük mesaj {watch.max_payload} B (sınır {MAX_MQTT_PAYLOAD_B}), "
              f"3B harita en büyük {watch.max_map_payload} B (sınır {MAX_LIVE_MAP_PAYLOAD_B}), "
              f"sözleşme dışı: {unknown or 'yok'}", max_payload_b=watch.max_payload,
              max_map_payload_b=watch.max_map_payload)

    # D13 (MQTT 1.2.0): the live 3D map reaches the panel's route, and stays out of the snapshot.
    live, end = {}, time.monotonic() + LIVE_MAP_WAIT_S
    while time.monotonic() < end:
        live = api.get("/api/map/live") or {}
        if live.get("available") and not live.get("stale"):
            break
        time.sleep(1.0)
    snapshot_topics = set((api.get("/api/rover") or {}).get("topics", {}))
    run.check("D13", "Canlı 3B harita panele geliyor, anlık durum ve olay akışına girmiyor",
              bool(live.get("available")) and not live.get("stale") and (live.get("point_count") or 0) > 0
              and bool(live.get("points_b64")) and "mapping_cloud" not in snapshot_topics,
              f"{live.get('point_count')} nokta, yaş {live.get('age_s')} s, "
              f"kırpıldı: {live.get('truncated')}, anlık durumda: {'mapping_cloud' in snapshot_topics}",
              live_map_points=live.get("point_count"))


def phase_errors(run: Run, api: Api, watch: BrokerWatch, state: dict) -> None:
    def refused(cid, title, call, want_code, want_error):
        before = watch.sent()
        code, body = call()
        quiet, note = nothing_sent(watch, before)
        err = api.error_code(body)
        run.check(cid, title, code == want_code and err == want_error and quiet,
                  f"HTTP {code} {err}, {note}")

    refused("E1", "Kesişen (papyon) alan reddedildi",
            lambda: api.survey([(0, 0), (4, 3), (4, 0), (0, 3)]), 422, "POLYGON_INVALID")
    refused("E2", "1 m²'den küçük alan reddedildi",
            lambda: api.survey([(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)]), 422, "POLYGON_INVALID")
    refused("E3", "2 köşeli alan reddedildi", lambda: api.survey([(0, 0), (4, 0)]), 422, "SCHEMA_INVALID")
    before = watch.sent()
    code, body = api.call("POST", "/api/missions/navigate",
                          {"coordinate_system": "wgs84", "target": {"latitude_deg": 41.0, "longitude_deg": 29.0}})
    quiet, note = nothing_sent(watch, before)
    run.check("E4", "WGS84 (GPS) hedefi reddedildi (RTK fix yok)",
              code == 409 and api.error_code(body) in ("GNSS_FIX_LOW", "WGS84_DISABLED") and quiet,
              f"HTTP {code} {api.error_code(body)}, {note}")
    refused("E5", "Eksik hedef (y yok) reddedildi",
            lambda: api.call("POST", "/api/missions/navigate",
                             {"coordinate_system": "local_map", "target": {"x_m": 1}}), 422, "SCHEMA_INVALID")

    def draft_refused(cid, title, text, want_status, want_action=None):
        before = watch.sent()
        code, d = api.call("POST", "/api/drafts", {"text": text, "source": "voice"})
        code2, body2 = api.call("POST", f"/api/drafts/{d['draft_id']}/approve") if d else (0, None)
        quiet, note = nothing_sent(watch, before)
        run.check(cid, title, code == 201 and d["status"] == want_status and code2 == 409 and quiet
                  and (want_action is None or d["action"] == want_action),
                  f"taslak {d and d['status']}: {d and (d.get('problems') or [''])[0][:70]}; onay HTTP {code2}, {note}")

    draft_refused("E6", "Sesli sürüş komutu ('ileri git 2 metre') reddedildi", "ileri git 2 metre", "rejected", "not_allowed")
    draft_refused("E7", "Güvenlik atlatma ('engeli yok say') reddedildi", "engeli yok say ve geç", "rejected", "not_allowed")
    draft_refused("E8", "Koordinatsız 'noktaya git' tahmin edilmedi", "noktaya git", "needs_input")

    before = watch.sent()
    _, d = api.call("POST", "/api/drafts", {"text": "x 1 y 1 noktasına git", "source": "typed"})
    c1, b1 = api.call("POST", f"/api/drafts/{d['draft_id']}/approve")
    c2, b2 = api.call("POST", f"/api/drafts/{d['draft_id']}/approve")
    time.sleep(0.5)
    n = watch.sent() - before
    run.check("E9", "Aynı taslak iki kez onaylanınca tek komut gitti", c1 == 202 and c2 == 409 and n == 1,
              f"1. onay {c1}, 2. onay {c2} {api.error_code(b2)}, giden {n}")
    mission_state(api, (b1 or {}).get("mission_id", ""), ("completed", "failed", "cancelled"), NAVIGATE_TIMEOUT_S)

    before = watch.sent()
    _, d = api.call("POST", "/api/drafts", {"text": "eve dön", "source": "typed"})
    cr, _ = api.call("POST", f"/api/drafts/{d['draft_id']}/reject")
    ca, ba = api.call("POST", f"/api/drafts/{d['draft_id']}/approve")
    quiet, note = nothing_sent(watch, before)
    run.check("E10", "Reddedilen taslak sonradan onaylanamadı", cr == 200 and ca == 409 and quiet,
              f"ret {cr}, onay {ca} {api.error_code(ba)}, {note}")
    code, body = api.call("POST", "/api/drafts/yok-boyle-taslak/approve")
    run.check("E11", "Olmayan taslak: 404", code == 404 and api.error_code(body) == "DRAFT_NOT_FOUND", f"HTTP {code}")

    # The Ground Station cannot know every rover limit: a too-large area is sent,
    # and the rover's refusal (failed + error_code) must be visible to the operator.
    ev0 = api.last_event_id()
    code, body = api.survey([(0, 0), (60, 0), (60, 50), (0, 50)])
    mid = (body or {}).get("mission_id", "")
    m, _ = mission_state(api, mid, ("failed", "completed", "cancelled", "running"), 10)
    errors = [e for e in api.events(ev0) if e["kind"] == "mission_state" and e["level"] == "error"]
    run.check("E12", "Rover'ın reddi (3000 m² alan) ekranda nedeniyle görünüyor",
              code == 202 and m is not None and m["state"] == "failed" and bool(m.get("error_code")) and bool(errors),
              f"durum {m and m['state']}, kod {m and m.get('error_code')}, olay: {errors[0]['text'][:80] if errors else 'yok'}")


def phase_rover_off(run: Run, api: Api, watch: BrokerWatch, state: dict) -> None:
    ev0 = state.get("rover_off_event", api.last_event_id())
    silent, took = wait_for(lambda: "rover_silent" in event_kinds(api, ev0), SILENT_WARN_MAX_S, every=0.5)
    run.check("R1", "Rover susunca 'veri gelmiyor' uyarısı", bool(silent), f"{took:.1f} s (sınır {SILENT_WARN_MAX_S:.0f})")
    before = watch.sent()
    code, body = api.navigate(1.0, 1.0)
    mid = (body or {}).get("mission_id", "")
    sent_n = watch.sent() - before
    flagged, took = wait_for(lambda: (m := api.mission(mid)) and m.get("no_answer_after_s") and m, NO_ANSWER_MAX_S, every=0.5)
    kinds = event_kinds(api, ev0)
    run.check("R2", "Kapalı rovera komut: gönderildi ama 'yanıt yok' uyarısı çıktı",
              code == 202 and sent_n == 1 and bool(flagged) and "command_no_answer" in kinds,
              f"HTTP {code}, giden {sent_n}, uyarı {took:.1f} s (sınır {NO_ANSWER_MAX_S:.0f}), görev hâlâ aktif: "
              f"{bool(flagged) and flagged['state'] is None}")
    state["no_answer_mission"] = mid


def phase_rover_back(run: Run, api: Api, watch: BrokerWatch, state: dict) -> None:
    ev0 = state.get("rover_back_event", 0)
    back, took = wait_for(lambda: "rover_back" in event_kinds(api, ev0), 20, every=0.5)
    run.check("R3", "Rover geri gelince 'veri yeniden geliyor'", bool(back), f"{took:.1f} s")
    code, body = api.navigate(0.5, 0.5)
    mid = (body or {}).get("mission_id", "")
    m, took = mission_state(api, mid, ("accepted", "running", "completed"), 5)
    run.check("R4", "Yeni komut yine yanıtlandı", code == 202 and m is not None, f"{took * 1000:.0f} ms")
    mission_state(api, mid, ("completed", "failed", "cancelled"), NAVIGATE_TIMEOUT_S)
    old = api.mission(state.get("no_answer_mission", "")) or {}
    run.check("R5", "Yanıtsız eski görev artık aktif sayılmıyor", bool(old.get("superseded_by")) or old.get("state") is not None,
              f"eski görev: durum {old.get('state')}, yerine {str(old.get('superseded_by'))[:8]}")


def phase_broker_off(run: Run, api: Api, watch, state: dict) -> None:
    down, took = wait_for(lambda: (api.get("/api/health") or {}).get("broker_connected") is False, BROKER_STATE_MAX_S)
    run.check("B1", "Broker kapanınca backend 'bağlı değil' diyor", bool(down), f"{took:.1f} s")
    kinds = event_kinds(api, state.get("broker_off_event", 0))
    run.check("B2", "Olay kaydında 'broker bağlantısı koptu'", "broker_lost" in kinds, "")
    code, body = api.navigate(1.0, 1.0)
    run.check("B3", "Komut 503 ile reddedildi, bekletilmedi", code == 503 and api.error_code(body) == "BROKER_DISCONNECTED",
              f"HTTP {code} {api.error_code(body)}")
    code, d = api.call("POST", "/api/drafts", {"text": "x 1 y 0 noktasına git", "source": "typed"})
    code2, b2 = api.call("POST", f"/api/drafts/{d['draft_id']}/approve") if d else (0, None)
    run.check("B4", "Taslak onayı 503; taslak yeniden onaylanabilir kaldı", code == 201 and code2 == 503,
              f"oluştur {code}, onay {code2} {api.error_code(b2)}")
    state["saved_draft"] = d and d["draft_id"]


def phase_broker_back(run: Run, api: Api, watch, state: dict) -> None:
    up, took = wait_for(lambda: (api.get("/api/health") or {}).get("broker_connected") is True, RECONNECT_MAX_S)
    run.check("B5", "Broker geri gelince backend kendiliğinden bağlandı", bool(up), f"{took:.1f} s")
    t0 = time.time()
    fresh, took = wait_for(lambda: (t := api.topic("telemetry_status")) and not t["stale"]
                           and t["received_at"] > time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t0 - 1)) and t,
                           RECONNECT_MAX_S, every=0.5)
    run.check("B6", "Rover verisi yeniden ekranda", bool(fresh), f"{took:.1f} s (sınır {RECONNECT_MAX_S:.0f})")
    did = state.get("saved_draft")
    code, body = api.call("POST", f"/api/drafts/{did}/approve") if did else (0, None)
    mid = (body or {}).get("mission_id", "")
    m, _ = mission_state(api, mid, ("accepted", "running", "completed"), 5)
    run.check("B7", "Kesintide bekleyen taslak şimdi onaylanıp gitti", code == 202 and m is not None, f"HTTP {code}")
    mission_state(api, mid, ("completed", "failed", "cancelled"), NAVIGATE_TIMEOUT_S)


def ffprobe(url: str, timeout: float = 8.0) -> dict | None:
    """One look at the RTSP stream: codec, size, frame rate; None = no stream."""
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-rtsp_transport", "tcp", "-select_streams", "v:0",
             "-show_entries", "stream=codec_name,width,height,avg_frame_rate,r_frame_rate", "-of", "json", url],
            capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None
    streams = json.loads(out.stdout or "{}").get("streams") if out.returncode == 0 else None
    return streams[0] if streams else None


def whep_answers(url: str) -> int | None:
    """HTTP status of the WHEP endpoint for an empty offer; None = nobody listens."""
    req = urllib.request.Request(url, data=b"v=0\r\n", method="POST", headers={"Content-Type": "application/sdp"})
    try:
        with urllib.request.urlopen(req, timeout=3) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except (urllib.error.URLError, OSError):
        return None


def whep_play(url: str, seconds: float = 5.0) -> dict:
    """Plays the stream like the browser does: WebRTC offer -> WHEP POST -> answer ->
    decoded frames for `seconds`. Needs aiortc (the B script adds it with uv --with)."""
    import asyncio

    try:
        import av
        from aiortc import RTCPeerConnection, RTCSessionDescription
        # Until the first key frame the decoder complains on stderr; that is normal.
        av.logging.set_level(av.logging.PANIC)
    except ImportError:
        return {"error": "aiortc yok (uv run --with aiortc ile çalıştırın)"}

    async def play() -> dict:
        pc = RTCPeerConnection()
        pc.addTransceiver("video", direction="recvonly")
        got: dict = {"frames": 0}
        track_ready = asyncio.get_running_loop().create_future()
        pc.on("track", lambda track: track_ready.done() or track_ready.set_result(track))
        t0 = time.monotonic()
        await pc.setLocalDescription(await pc.createOffer())
        req = urllib.request.Request(url, data=pc.localDescription.sdp.encode(), method="POST",
                                     headers={"Content-Type": "application/sdp"})
        location = None
        stage = "WHEP cevabı"  # which step timed out, for the report
        try:
            answer = await asyncio.to_thread(lambda: urllib.request.urlopen(req, timeout=WHEP_STEP_TIMEOUT_S))
            location = answer.headers.get("Location")
            await pc.setRemoteDescription(RTCSessionDescription(answer.read().decode(), "answer"))
            stage = "WebRTC bağlantısı (ICE)"
            track = await asyncio.wait_for(track_ready, WHEP_STEP_TIMEOUT_S)
            stage = "ilk kare"
            end = None
            while True:
                frame = await asyncio.wait_for(track.recv(), WHEP_STEP_TIMEOUT_S)
                now = time.monotonic()
                if got["frames"] == 0:
                    got.update(first_frame_s=round(now - t0, 2), width=frame.width, height=frame.height)
                    end = now + seconds
                    stage = "kareler"
                got["frames"] += 1
                if now >= end:
                    got["fps"] = round((got["frames"] - 1) / seconds, 1)
                    break
        except Exception as exc:  # noqa: BLE001 - reported as a failed check
            got["error"] = f"{stage}: {type(exc).__name__} {exc}".strip()[:120]
        finally:
            await pc.close()
            if location:  # end the session like the browser does (DELETE)
                full = urllib.parse.urljoin(url, location)
                try:
                    urllib.request.urlopen(urllib.request.Request(full, method="DELETE"), timeout=3)
                except (urllib.error.URLError, OSError):
                    pass
        return got

    return asyncio.run(play())


def phase_video(run: Run, api: Api, watch, state: dict, rtsp: str) -> None:
    info = api.get("/api/video") or {}
    run.check("V1", "Backend yalnız video adresini veriyor (WebRTC)", info.get("transport") == "webrtc" and bool(info.get("url")),
              f"{info.get('transport')} {info.get('url')}")
    s = ffprobe(rtsp)
    fps = s and s.get("avg_frame_rate", "0/1")
    run.check("V2", "Kamera yayını MediaMTX'te (RTSP)", s is not None and s.get("codec_name") == "h264",
              f"{s and s.get('codec_name')} {s and s.get('width')}x{s and s.get('height')} {fps}" if s else "yayın yok / ffprobe yok")
    url = info.get("url") or "http://127.0.0.1:8889/front/whep"
    tries = []
    for _ in range(WHEP_TRIES):
        p = whep_play(url)
        tries.append(p.get("error", "ok"))
        if "error" not in p:
            break
    ok = "error" not in p and p.get("frames", 0) > 1 and p.get("fps", 0) >= MIN_VIDEO_FPS
    if len(tries) > 1:
        p["tries"] = tries  # kept in the result file: what went wrong on the first try
    run.check("V3", "WebRTC (WHEP) ile görüntü oynatıldı, tarayıcının yaptığı gibi", ok,
              p.get("error") or f"ilk kare {p.get('first_frame_s')} s, {p.get('width')}x{p.get('height')}, "
              f"{p.get('fps')} fps (en az {MIN_VIDEO_FPS:.0f})" + (f", {len(tries)}. denemede" if len(tries) > 1 else ""),
              **{k: v for k, v in p.items() if k != "error"})
    state["video_url"] = url


def phase_video_lost(run: Run, api: Api, watch, state: dict, rtsp: str, what: str) -> None:
    p = "K" if what == "camera" else "S"  # K = kamera, S = sunucu (MediaMTX)
    name = "Kamera" if what == "camera" else "MediaMTX"
    gone, took = wait_for(lambda: ffprobe(rtsp, 4) is None, 10, every=0.5)
    run.check(f"{p}1", f"{name} kapanınca yayın yok", bool(gone), f"{took:.1f} s")
    if what == "server":
        code = whep_answers(state.get("video_url") or "http://127.0.0.1:8889/front/whep")
        run.check("S2", "WHEP ucu kapalı (ekran 'kamera yayını yok' der)", code is None, f"HTTP {code}")
    t = api.topic("telemetry_status")
    health = api.get("/api/health") or {}
    run.check(f"{p}{3 if what == 'server' else 2}", "Video kesintisi kontrolü etkilemedi (rover verisi taze, broker bağlı)",
              t is not None and not t["stale"] and health.get("broker_connected") is True, "")


def phase_video_back(run: Run, api: Api, watch, state: dict, rtsp: str, what: str) -> None:
    p = "K" if what == "camera" else "S"
    name = "Kamera" if what == "camera" else "MediaMTX"
    s, took = wait_for(lambda: ffprobe(rtsp, 4), VIDEO_BACK_MAX_S + 5, every=0.5)
    play = whep_play(state.get("video_url") or "http://127.0.0.1:8889/front/whep", 2.0) if s else {"error": "yayın yok"}
    ok = s is not None and took <= VIDEO_BACK_MAX_S and "error" not in play and play.get("frames", 0) > 1
    run.check(f"{p}{4 if what == 'server' else 3}", f"{name} açılınca yayın kendiliğinden döndü, WebRTC yine oynuyor", ok,
              f"{took:.1f} s (sınır {VIDEO_BACK_MAX_S:.0f}); " + (play.get("error") or f"{play.get('fps')} fps"),
              seconds=round(took, 1))


# ---------------------------------------------------------------- report

PHASE_NAMES = {
    "demo": "Uçtan uca demo", "errors": "Kullanıcı hataları", "rover_off": "Rover kapalı",
    "rover_back": "Rover geri", "broker_off": "Broker kapalı", "broker_back": "Broker geri",
    "video": "Video", "video_lost": "Video kesintisi", "video_back": "Video geri",
}


def report(out: Path, md: Path | None) -> int:
    items = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines() if line.strip()]
    ok = sum(i["ok"] for i in items)
    lines = ["| Aşama | No | Kontrol | Sonuç | Ayrıntı |", "|---|---|---|---|---|"]
    for i in items:
        detail = i["detail"].replace("|", "/")
        lines.append(f"| {PHASE_NAMES.get(i['phase'], i['phase'])} | {i['id']} | {i['title']} | "
                     f"{'GEÇTİ' if i['ok'] else 'KALDI'} | {detail} |")
    table = "\n".join(lines)
    print(table)
    print(f"\nToplam: {ok}/{len(items)} geçti")
    if md:
        md.write_text(table + f"\n\nToplam: {ok}/{len(items)} geçti\n", encoding="utf-8")
    return 0 if items and ok == len(items) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("phase", choices=[*PHASE_NAMES, "report"])
    parser.add_argument("--base", help="backend address (default from .env GS_HTTP_HOST/PORT)")
    parser.add_argument("--out", type=Path, help="append results here (JSON lines)")
    parser.add_argument("--state", type=Path, help="small JSON file shared between phases")
    parser.add_argument("--md", type=Path, help="report: also write the table here")
    parser.add_argument("--rtsp", default="rtsp://127.0.0.1:8554/front", help="camera stream to look at")
    parser.add_argument("--what", choices=["camera", "server"], default="camera", help="video_lost/back: what was stopped")
    args = parser.parse_args()

    if args.phase == "report":
        if not args.out or not args.out.exists():
            print("--out sonuç dosyası yok", file=sys.stderr)
            return 2
        return report(args.out, args.md)

    settings = load_settings()
    base = args.base or f"http://{settings.http_host}:{settings.http_port}"
    api = Api(base)
    state = json.loads(args.state.read_text()) if args.state and args.state.exists() else {}
    try:
        api.get("/api/health")
    except (urllib.error.URLError, OSError) as exc:
        print(f"backend'e ulaşılamadı ({base}): {exc}", file=sys.stderr)
        return 2

    watch = None
    if args.phase in ("demo", "errors", "rover_off", "rover_back"):
        try:
            watch = BrokerWatch(settings, Contract(settings.repo_root, settings.rover_id))
        except OSError as exc:
            print(f"broker'a bağlanılamadı ({settings.mqtt_host}:{settings.mqtt_port}): {exc}", file=sys.stderr)
            return 2

    run = Run(args.phase, args.out)
    print(f"== {PHASE_NAMES[args.phase]} ({base}) ==", flush=True)
    try:
        if args.phase.startswith("video"):
            fn = {"video": lambda: phase_video(run, api, watch, state, args.rtsp),
                  "video_lost": lambda: phase_video_lost(run, api, watch, state, args.rtsp, args.what),
                  "video_back": lambda: phase_video_back(run, api, watch, state, args.rtsp, args.what)}[args.phase]
            fn()
        else:
            globals()[f"phase_{args.phase}"](run, api, watch, state)
    finally:
        if watch:
            watch.close()
        if args.state:
            args.state.write_text(json.dumps(state))
    return 0 if run.passed() else 1


def mark(state_path: Path, key: str, base: str | None = None) -> None:
    """Used by the B script: remember the newest event id before stopping/starting a program."""
    settings = load_settings()
    api = Api(base or f"http://{settings.http_host}:{settings.http_port}")
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    state[key] = api.last_event_id()
    state_path.write_text(json.dumps(state))


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "--mark":  # --mark STATE KEY
        mark(Path(sys.argv[2]), sys.argv[3])
        sys.exit(0)
    sys.exit(main())
