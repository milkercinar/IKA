"""FastAPI application: HTTP routes + one WebSocket, all on top of one RoverTransport.

HTTP (JSON):
  GET  /api/health                         backend + broker connection
  GET  /api/rover                          latest rover snapshot (pose, status, battery, ...)
  GET  /api/missions                       missions sent/seen in this run (memory only)
  POST /api/missions/navigate              -> rover/{id}/command/navigate
  POST /api/missions/survey                -> rover/{id}/command/survey_area
  POST /api/missions/{mission_id}/stop     -> rover/{id}/command/stop
  POST /api/missions/return_home           -> rover/{id}/command/return_home
  GET  /api/bags                           recorded rosbags in GS_BAGS_DIR (~/ika_bags)
  GET  /api/bags/{name}/files/{filename}   download one CSV/Excel export of a bag
WebSocket:
  /ws  first a {"type": "snapshot"} message, then live events.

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
from .config import Settings, load_settings
from .contract import Contract, ContractError
from .state import RoverState
from .transport import BrokerUnavailable, RoverTransport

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
        transport = RoverTransport(settings, contract, RoverState(contract))
    hub = WebSocketHub()
    transport.listeners.append(hub.publish_from_thread)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        hub.loop = asyncio.get_running_loop()
        transport.start()
        yield
        transport.stop()

    app = FastAPI(title="IKA Ground Station backend", version="0.1.0", lifespan=lifespan)
    app.state.transport = transport
    state = transport.state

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
            # Schema-reserved, but disabled until GNSS/RTK + georeference policy are accepted.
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

    @app.websocket("/ws")
    async def websocket(ws: WebSocket) -> None:
        await ws.accept()
        await ws.send_json({"type": "snapshot", "snapshot": state.snapshot()})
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
