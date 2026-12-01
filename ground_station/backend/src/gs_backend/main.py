"""FastAPI application: HTTP routes + one WebSocket, all on top of one RoverTransport.

HTTP (JSON):
  GET  /api/health                         backend + broker connection
  GET  /api/rover                          latest rover snapshot (pose, status, battery, ...)
  GET  /api/missions                       missions sent/seen in this run (memory only)
  POST /api/missions/navigate              -> rover/{id}/command/navigate
  POST /api/missions/survey                -> rover/{id}/command/survey_area
  POST /api/missions/{mission_id}/stop     -> rover/{id}/command/stop
  POST /api/missions/return_home           -> rover/{id}/command/return_home
  GET  /api/cloud                          colored 3D cloud files on offer (sample, simulated)
  GET  /api/cloud/{name}                   one .ply file (only names listed in cloud.py)
  GET  /api/events?limit=200               event log, oldest first (events.py)
  GET  /api/bags                           recorded rosbags in GS_BAGS_DIR (~/ika_bags)
  GET  /api/bags/{name}/files/{filename}   download one CSV/Excel export of a bag
  GET  /api/hardware                       hardware delivery status from bom.yaml (hardware.py)
  GET  /api/gnss                           low-GNSS-fix guard: may a WGS84 position be used (gnss.py)
  GET  /api/video                          where the browser plays the front camera (video.py);
                                           the video itself never passes through the backend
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
from typing import Literal

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .bags import default_bags_dir, export_file, list_bags
from .cloud import cloud_file, cloud_info
from .config import Settings, load_settings
from .contract import Contract, ContractError
from .events import EventLog
from .gnss import gnss_guard
from .hardware import hardware_status
from .state import RoverState
from .transport import BrokerUnavailable, RoverTransport
from .video import video_info

log = logging.getLogger("gs_backend")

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
        events = EventLog(path=settings.event_log)
        transport = RoverTransport(settings, contract, RoverState(contract), events)
    hub = WebSocketHub()
    transport.listeners.append(hub.publish_from_thread)

    async def watch_clock() -> None:
        # Once a second: notice when the rover has gone quiet (RoverWatch.tick).
        while True:
            await asyncio.sleep(1)
            transport.watch.tick()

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

    def send(key: str, data: dict) -> dict:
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

    def wgs84_data() -> dict | None:
        entry = state.snapshot()["pose"]["wgs84"]
        return entry["message"]["data"] if entry else None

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
        data = {
            "mission_id": str(uuid.uuid4()),
            "coordinate_system": "local_map",
            "frame_id": "map",
            "target": body.target,
        }
        return send("command_navigate", data)

    @app.post("/api/missions/survey", status_code=202)
    def survey(body: SurveyRequest) -> dict:
        data = {
            "mission_id": str(uuid.uuid4()),
            "coordinate_system": "local_map",
            "frame_id": "map",
            "boundary": body.boundary,
            "policy_version": body.policy_version,
        }
        return send("command_survey_area", data)

    @app.post("/api/missions/{mission_id}/stop", status_code=202)
    def stop(mission_id: str, body: StopRequest | None = None) -> dict:
        reason = (body or StopRequest()).reason
        return send("command_stop", {"mission_id": mission_id, "reason": reason})

    @app.post("/api/missions/return_home", status_code=202)
    def return_home(body: ReturnHomeRequest | None = None) -> dict:
        data = {
            "mission_id": str(uuid.uuid4()),
            "home_reference": "configured_home",
            "reason": (body or ReturnHomeRequest()).reason,
        }
        return send("command_return_home", data)

    @app.get("/api/cloud")
    def cloud() -> dict:
        return cloud_info(cloud_dir)

    @app.get("/api/cloud/{name}")
    def cloud_download(name: str) -> FileResponse:
        path = cloud_file(cloud_dir, name)
        if path is None:
            raise HTTPException(404, {"error": "CLOUD_FILE_NOT_FOUND"})
        return FileResponse(path, media_type="application/octet-stream")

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
        return gnss_guard(wgs84_data())

    @app.get("/api/video")
    def video() -> dict:
        return video_info(transport.settings.video_transport, transport.settings.video_url)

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
