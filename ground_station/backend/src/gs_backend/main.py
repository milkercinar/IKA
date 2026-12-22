"""FastAPI application: HTTP routes + one WebSocket, all on top of one RoverTransport.

HTTP (JSON):
  GET  /api/health                         backend + broker connection
  GET  /api/rover                          latest rover snapshot (pose, status, battery, ...)
  GET  /api/missions                       missions sent/seen, also from earlier runs (store.py)
  POST /api/missions/navigate              -> rover/{id}/command/navigate
  POST /api/missions/survey                -> rover/{id}/command/survey_area
  POST /api/missions/{mission_id}/stop     -> rover/{id}/command/stop
  POST /api/missions/return_home           -> rover/{id}/command/return_home
  GET  /api/missions/{mission_id}/report.csv   mission report as CSV (report.py, GS-REPORT-EXPORT-001)
  GET  /api/missions/{mission_id}/report.pdf   the same report as PDF (A4, Turkish)
  GET  /api/cloud                          colored 3D cloud files on offer (sample, simulated)
  GET  /api/cloud/{name}                   one .ply file (only names listed in cloud.py)
  GET  /api/map/live?known=<message_id>    MQTT 1.2.0 live 3D map (live_map.py): newest map's
                                           facts (age, stale, counts); the packed points only
                                           when `known` is not the newest message_id
  GET  /api/events?limit=200               event log, oldest first (events.py)
  GET  /api/bags                           recorded rosbags in GS_BAGS_DIR (~/ika_bags)
  GET  /api/bags/{name}/files/{filename}   download one CSV/Excel export of a bag
  GET  /api/hardware                       hardware delivery status from bom.yaml (hardware.py)
  GET  /api/gnss                           low-GNSS-fix guard: may a WGS84 position be used (gnss.py)
  GET  /api/video                          where the browser plays the front camera (video.py);
                                           the video itself never passes through the backend
  GET  /api/gateway                        W10: which Gateway endpoint (GS_GATEWAY), broker
                                           host:port, TLS, video address, physical motion lock
  POST /api/drafts                         operator request text (voice/typed) -> high-level
                                           mission DRAFT (drafts.py). Sends NOTHING.
  GET  /api/drafts                         last drafts (memory only)
  POST /api/drafts/{draft_id}/approve      operator approves -> the draft's command is sent once
  POST /api/drafts/{draft_id}/reject       operator discards the draft (logged, nothing sent)
WebSocket:
  /ws  first a {"type": "snapshot", "snapshot": ..., "events": [...]} message, then
       live messages: rover_message, command_sent, broker, event.
       After a reconnect the browser gets a fresh snapshot + event list again.

Request bodies reuse the canonical schema field names; the backend only adds
mission_id / frame_id and the envelope, then validates against the schema.
"""

from __future__ import annotations

import asyncio
import logging
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from .bags import default_bags_dir, export_file, list_bags
from .cloud import cloud_file, cloud_info
from .config import Settings, load_settings
from .contract import Contract, ContractError
from .drafts import COMMAND_KEYS, DraftError, DraftStore
from .events import EventLog, data_source
from .gateway import endpoint_kind, gateway_info, motion_block
from .gnss import gnss_guard
from .hardware import hardware_status
from .live_map import TOPIC_KEY as LIVE_MAP_KEY
from .polygon import polygon_problem
from .report import CONTEXT_CATEGORIES, build_report, file_stem, report_csv, report_meta, report_pdf, report_window
from .state import FINISHED_STATES, RoverState
from .store import MissionStore
from .transport import BrokerUnavailable, RoverTransport
from .video import video_info

log = logging.getLogger("gs_backend")

# W09: a mission command with no mission_status after this many seconds gets a
# "no answer" warning (rover off, wrong rover_id, wrong broker).
NO_ANSWER_AFTER_S = 10.0  # default; H2: GS_NO_ANSWER_S (Settings.no_answer_after_s) changes it
ORPHANED_AFTER_S = 5.0  # H1 (W14): rover idle this long and silent about a running mission -> not active

# Survey policy name sent with every survey_area command (same default as rover-mock-send).
DEFAULT_SURVEY_POLICY = "survey-policy-v0.1"


class NavigateRequest(BaseModel):
    coordinate_system: Literal["local_map", "wgs84"]
    target: dict


class SurveyRequest(BaseModel):
    # Polygon corners in local_map metres, e.g. [{"x_m": 0, "y_m": 0}, ...].
    # The schema checks "at least 3 corners"; the rover checks the shape itself.
    boundary: list[dict]
    policy_version: str = DEFAULT_SURVEY_POLICY


class StopRequest(BaseModel):
    reason: Literal["operator_request", "safety_request", "mission_cancel"] = "operator_request"


class ReturnHomeRequest(BaseModel):
    reason: Literal["operator_request", "mission_complete", "low_battery", "safety_request"] = (
        "operator_request"
    )


class DraftRequest(BaseModel):
    # Speech is turned into text in the browser; only the text comes here.
    text: str = Field(min_length=1, max_length=300)
    source: Literal["voice", "typed"] = "typed"


class WebSocketHub:
    """Keeps the open WebSocket connections and sends every event to all of them."""

    def __init__(self) -> None:
        self.clients: set[WebSocket] = set()
        self.loop: asyncio.AbstractEventLoop | None = None

    async def broadcast(self, event: dict) -> None:
        for ws in list(self.clients):
            try:
                await ws.send_json(event)
            except Exception:
                self.clients.discard(ws)

    def publish_from_thread(self, event: dict) -> None:
        """Called from paho's thread; hands the event to FastAPI's event loop."""
        if self.loop is not None:
            asyncio.run_coroutine_threadsafe(self.broadcast(event), self.loop)


def create_app(
    settings: Settings | None = None,
    transport: RoverTransport | None = None,
    bags_dir: Path | None = None,
) -> FastAPI:
    bags_dir = bags_dir or default_bags_dir()
    if transport is None:
        settings = settings or load_settings()
        contract = Contract(settings.repo_root, settings.rover_id)
        store = MissionStore(settings.database)  # GS_DB=off -> memory only
        events = EventLog(path=settings.event_log, store=store)
        transport = RoverTransport(settings, contract, RoverState(contract, store=store), events)
    hub = WebSocketHub()
    transport.listeners.append(hub.publish_from_thread)
    # W14: events say which source (fake / gazebo / physical) they came from.
    transport.events.gateway_kind = endpoint_kind(getattr(transport.settings, "gateway", ""))

    no_answer_s = getattr(transport.settings, "no_answer_after_s", NO_ANSWER_AFTER_S)

    def check_unanswered() -> None:
        for mission in transport.state.flag_unanswered(no_answer_s):
            transport.events.add(
                "command_no_answer",
                f"Görev {mission['mission_id'][:8]}: {round(no_answer_s)} sn'dir rover yanıt vermedi "
                "(rover açık mı, rover_id ve broker doğru mu?)",
                category="command",
                level="warn",
                mission_id=mission["mission_id"],
            )

    def check_orphaned() -> None:
        # H1 (W14): the rover restarted and forgot the mission (state.flag_orphaned).
        for mission in transport.state.flag_orphaned(ORPHANED_AFTER_S):
            transport.events.add(
                "mission_orphaned",
                f"Görev {mission['mission_id'][:8]}: rover {round(ORPHANED_AFTER_S)} sn'dir boşta (idle) ve bu "
                "görevden söz etmiyor; rover yeniden başlamış olabilir. Görev artık aktif sayılmıyor, sonucu gelmedi.",
                category="mission",
                level="warn",
                mission_id=mission["mission_id"],
            )

    async def watch_clock() -> None:
        # Once a second: notice when the rover has gone quiet (RoverWatch.tick).
        while True:
            await asyncio.sleep(1)
            transport.watch.tick()
            check_unanswered()
            check_orphaned()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        hub.loop = asyncio.get_running_loop()
        transport.start()
        ticker = asyncio.create_task(watch_clock())
        yield
        ticker.cancel()
        transport.stop()

    app = FastAPI(title="IKA Ground Station backend", version="0.1.0", lifespan=lifespan)
    app.state.transport = transport
    state = transport.state
    cloud_dir = transport.settings.cloud_dir
    drafts = DraftStore()

    def runtime_mode() -> str | None:
        entry = state.snapshot()["topics"].get("telemetry_status")
        return (entry or {}).get("message", {}).get("data", {}).get("runtime_mode")

    def send(key: str, data: dict) -> dict:
        # W10: physical motion lock (gateway.py). Stop is never blocked.
        blocked = motion_block(transport.settings, key, runtime_mode())
        if blocked:
            transport.events.add("command_refused", blocked, category="command", level="warn",
                                 mission_id=data.get("mission_id"))
            raise HTTPException(409, {"error": "PHYSICAL_MOTION_BLOCKED", "reason": blocked})
        try:
            message = transport.send_command(key, data)
        except ContractError as exc:
            raise HTTPException(422, {"error": "SCHEMA_INVALID", "details": exc.errors})
        except BrokerUnavailable:
            raise HTTPException(503, {"error": "BROKER_DISCONNECTED"})
        return {
            "mission_id": data["mission_id"],
            "message_id": message["message_id"],
            "topic": transport.contract[key].path,
        }

    # The same builders serve the mission buttons and approved drafts.
    def navigate_data(target: dict) -> dict:
        return {
            "mission_id": str(uuid.uuid4()),
            "coordinate_system": "local_map",
            "frame_id": "map",
            "target": target,
        }

    def survey_data(boundary: list[dict], policy_version: str = DEFAULT_SURVEY_POLICY) -> dict:
        # W09: the screen's polygon rule, also for API calls and approved drafts.
        # Fewer than 3 corners is left to the schema (SCHEMA_INVALID), as before.
        problem = polygon_problem(boundary) if len(boundary) >= 3 else None
        if problem:
            transport.events.add(
                "command_refused", f"Tarama alanı gönderilmedi: {problem}", category="command", level="warn"
            )
            raise HTTPException(422, {"error": "POLYGON_INVALID", "reason": problem})
        return {
            "mission_id": str(uuid.uuid4()),
            "coordinate_system": "local_map",
            "frame_id": "map",
            "boundary": boundary,
            "policy_version": policy_version,
        }

    def return_home_data(reason: str) -> dict:
        return {"mission_id": str(uuid.uuid4()), "home_reference": "configured_home", "reason": reason}

    def active_mission_id() -> str | None:
        """Newest mission that is not finished and not replaced by a newer one."""
        for mission in state.mission_list():
            if mission.get("state") not in FINISHED_STATES and not mission.get("superseded_by"):
                return mission["mission_id"]
        return None

    def draft_command(draft: dict) -> tuple[str, dict]:
        params = draft["params"]
        action = draft["action"]
        if action == "navigate_to":
            return COMMAND_KEYS[action], navigate_data(params["target"])
        if action == "survey_area":
            return COMMAND_KEYS[action], survey_data(params["boundary"])
        if action == "stop":
            return COMMAND_KEYS[action], {"mission_id": params["mission_id"], "reason": params["reason"]}
        if action == "return_home":
            return COMMAND_KEYS[action], return_home_data(params["reason"])
        raise DraftError("DRAFT_NOT_READY", 409)

    def wgs84_data() -> dict | None:
        entry = state.snapshot()["pose"]["wgs84"]
        return entry["message"]["data"] if entry else None

    def gnss_now() -> dict:
        """Fix guard + W12 overlap from the newest WGS84 pose, map pose and georeference."""
        snap = state.snapshot()
        wgs = snap["pose"]["wgs84"]
        local = snap["pose"]["local_map"]
        geo = snap["topics"].get("navigation_georeference")
        return gnss_guard(
            wgs["message"]["data"] if wgs else None,
            georef=geo["message"]["data"] if geo else None,
            local_pose=local["message"]["data"] if local else None,
            georef_stale=bool(geo and geo.get("stale")),
        )

    @app.get("/api/health")
    def health() -> dict:
        return {
            "status": "ok",
            "rover_id": transport.contract.rover_id,
            "broker_connected": state.broker_connected,
            "contract_version": transport.contract.contract_version,
        }

    @app.get("/api/rover")
    def rover_snapshot() -> dict:
        return state.snapshot()

    @app.get("/api/missions")
    def missions() -> list[dict]:
        return state.mission_list()

    @app.post("/api/missions/navigate", status_code=202)
    def navigate(body: NavigateRequest) -> dict:
        if body.coordinate_system == "wgs84":
            # 1) Low-GNSS-fix guard: no absolute target without an RTK fixed solution.
            guard = gnss_guard(wgs84_data())
            if not guard["absolute_allowed"]:
                raise HTTPException(409, {"error": "GNSS_FIX_LOW", "fix": guard["fix"]})
            # 2) Schema-reserved, but disabled until the georeference policy is accepted.
            raise HTTPException(409, {"error": "WGS84_DISABLED"})
        return send("command_navigate", navigate_data(body.target))

    @app.post("/api/missions/survey", status_code=202)
    def survey(body: SurveyRequest) -> dict:
        return send("command_survey_area", survey_data(body.boundary, body.policy_version))

    @app.post("/api/missions/{mission_id}/stop", status_code=202)
    def stop(mission_id: str, body: StopRequest | None = None) -> dict:
        reason = (body or StopRequest()).reason
        return send("command_stop", {"mission_id": mission_id, "reason": reason})

    @app.post("/api/missions/return_home", status_code=202)
    def return_home(body: ReturnHomeRequest | None = None) -> dict:
        return send("command_return_home", return_home_data((body or ReturnHomeRequest()).reason))

    def mission_report(mission_id: str) -> dict:
        record = state.mission_record(mission_id)
        if record is None:
            raise HTTPException(404, {"error": "MISSION_NOT_FOUND"})
        events = report_events(record["mission"])
        meta = report_meta(
            generated_at=datetime.now(timezone.utc),
            rover_id=transport.contract.rover_id,
            source=mission_source(mission_id, events),
            gateway=getattr(transport.settings, "gateway", ""),
            contract_version=transport.contract.contract_version,
            payload_schema_version=transport.contract.payload_schema_version,
            georef=gnss_now(),
            repo_root=getattr(transport.settings, "repo_root", None),
        )
        return build_report(record, events, meta)

    def mission_source(mission_id: str, events: list[dict]) -> str:
        """Where the mission's data came from: the source written on its own events (so an
        old Fake mission stays "fake" after a restart or a switch to Gazebo); the current
        source only if none of its events say."""
        for event in reversed(events):
            if event.get("mission_id") == mission_id and event.get("source") not in (None, "unknown"):
                return event["source"]
        return data_source(runtime_mode(), transport.events.gateway_kind)

    def report_events(mission: dict) -> list[dict]:
        """With a database: the mission's events from the whole history (not only the last
        500 in memory), so an old mission's report is complete after a restart."""
        store = state.store
        if store is None or not store.ok:
            return transport.events.recent(500)
        start, end = report_window(mission)
        return store.mission_events(mission["mission_id"], start, end, CONTEXT_CATEGORIES)

    def attachment(name: str) -> dict:
        return {"Content-Disposition": f'attachment; filename="{name}"'}

    @app.get("/api/missions/{mission_id}/report.csv")
    def mission_report_csv(mission_id: str) -> Response:
        report = mission_report(mission_id)
        return Response(report_csv(report).encode("utf-8"), media_type="text/csv; charset=utf-8",
                        headers=attachment(f"{file_stem(report)}.csv"))

    @app.get("/api/missions/{mission_id}/report.pdf")
    def mission_report_pdf(mission_id: str) -> Response:
        report = mission_report(mission_id)
        return Response(report_pdf(report), media_type="application/pdf",
                        headers=attachment(f"{file_stem(report)}.pdf"))

    @app.get("/api/cloud")
    def cloud() -> dict:
        return cloud_info(cloud_dir)

    @app.get("/api/cloud/{name}")
    def cloud_download(name: str) -> FileResponse:
        path = cloud_file(cloud_dir, name)
        if path is None:
            raise HTTPException(404, {"error": "CLOUD_FILE_NOT_FOUND"})
        return FileResponse(path, media_type="application/octet-stream")

    @app.get("/api/map/live")
    def live_map(known: str | None = None) -> dict:
        # ADR 2026-12-03: the big map never rides the WebSocket; the panel polls this.
        return state.live_map.info(LIVE_MAP_KEY in transport.contract.topics, known)

    @app.get("/api/bags")
    def bags() -> list[dict]:
        return list_bags(bags_dir)

    @app.get("/api/bags/{bag_name}/files/{filename}")
    def bag_file(bag_name: str, filename: str) -> FileResponse:
        path = export_file(bags_dir, bag_name, filename)
        if path is None:
            raise HTTPException(404, {"error": "BAG_FILE_NOT_FOUND"})
        # Downloaded name says which bag it came from: demo_drive_..._localization_pose.csv
        download = filename if filename.startswith(bag_name) else f"{bag_name}_{filename}"
        return FileResponse(path, filename=download)

    @app.get("/api/hardware")
    def hardware() -> dict:
        return hardware_status(transport.settings.repo_root)

    @app.get("/api/gnss")
    def gnss() -> dict:
        return gnss_now()

    @app.get("/api/video")
    def video() -> dict:
        return video_info(transport.settings.video_transport, transport.settings.video_url)

    @app.get("/api/gateway")
    def gateway() -> dict:
        return gateway_info(transport.settings, runtime_mode(), state.broker_connected)

    @app.post("/api/drafts", status_code=201)
    def create_draft(body: DraftRequest) -> dict:
        draft = drafts.create(body.text, body.source, active_mission_id())
        how = "sesli" if body.source == "voice" else "yazılı"
        transport.events.add(
            "draft_created",
            f"Taslak ({how}): {draft['summary']} İstek: \"{body.text[:80]}\"",
            category="command",
            level="info" if draft["status"] == "ready" else "warn",
        )
        return draft

    @app.get("/api/drafts")
    def list_drafts() -> list[dict]:
        return drafts.recent()

    @app.post("/api/drafts/{draft_id}/approve", status_code=202)
    def approve_draft(draft_id: str) -> dict:
        try:
            draft = drafts.take_for_approval(draft_id)
            key, data = draft_command(draft)
        except DraftError as exc:
            raise HTTPException(exc.status, {"error": exc.code})
        except HTTPException:
            drafts.release(draft_id)  # e.g. POLYGON_INVALID: nothing went out
            raise
        try:
            result = send(key, data)
        except HTTPException:
            drafts.release(draft_id)  # nothing went out; the operator may try again
            raise
        drafts.mark_sent(draft_id, result)
        transport.events.add(
            "draft_approved",
            f"Operatör taslağı onayladı ve gönderdi: {draft['summary']}",
            category="command",
            mission_id=result["mission_id"],
        )
        return {"draft_id": draft_id, "action": draft["action"], **result}

    @app.post("/api/drafts/{draft_id}/reject")
    def reject_draft(draft_id: str) -> dict:
        try:
            draft = drafts.reject(draft_id)
        except DraftError as exc:
            raise HTTPException(exc.status, {"error": exc.code})
        transport.events.add(
            "draft_rejected", f"Operatör taslağı reddetti: {draft['summary']}", category="command"
        )
        return {"draft_id": draft_id, "decision": "rejected"}

    @app.get("/api/events")
    def events(limit: int = 200) -> list[dict]:
        return transport.events.recent(max(0, min(limit, 500)))

    @app.websocket("/ws")
    async def websocket(ws: WebSocket) -> None:
        await ws.accept()
        await ws.send_json(
            {"type": "snapshot", "snapshot": state.snapshot(), "events": transport.events.recent(200)}
        )
        hub.clients.add(ws)
        try:
            while True:
                await ws.receive_text()  # we only push; reading detects disconnects
        except WebSocketDisconnect:
            hub.clients.discard(ws)

    return app


def run() -> None:
    import uvicorn

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = load_settings()
    uvicorn.run(create_app(settings), host=settings.http_host, port=settings.http_port)
