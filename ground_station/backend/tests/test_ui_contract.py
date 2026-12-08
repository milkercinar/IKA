"""UI contract freeze (W10, GS-GATEWAY-ENDPOINT-001): what the screen relies on stays fixed.

deadlines.pdf W10: "Fiziksel Gateway'e geçiş için endpoint konfigürasyonu; UI contract
değişmesin" and "31 Aralık'a kadar UI/backend/broker şemalarını, demo ve testleri dondur".
The routes, WebSocket message types and top-level response fields below are the frozen
UI contract (ground_station/UI_CONTRACT_FREEZE.md). Changing one makes this test fail on
purpose: update the freeze document in the same PR and say why.
Switching the Gateway endpoint (fake / gazebo / physical) must never change any of it.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from test_api import RecordingTransport

from gs_backend.main import create_app
from gs_backend.state import RoverState

FROZEN_ROUTES = {
    ("GET", "/api/health"), ("GET", "/api/rover"), ("GET", "/api/missions"),
    ("POST", "/api/missions/navigate"), ("POST", "/api/missions/survey"),
    ("POST", "/api/missions/{mission_id}/stop"), ("POST", "/api/missions/return_home"),
    ("GET", "/api/missions/{mission_id}/report.csv"), ("GET", "/api/missions/{mission_id}/report.pdf"),
    ("GET", "/api/cloud"), ("GET", "/api/cloud/{name}"), ("GET", "/api/map/live"),
    ("GET", "/api/bags"), ("GET", "/api/bags/{bag_name}/files/{filename}"),
    ("GET", "/api/hardware"), ("GET", "/api/gnss"), ("GET", "/api/video"), ("GET", "/api/gateway"),
    ("POST", "/api/drafts"), ("GET", "/api/drafts"),
    ("POST", "/api/drafts/{draft_id}/approve"), ("POST", "/api/drafts/{draft_id}/reject"),
    ("GET", "/api/events"), ("WS", "/ws"),
}
FROZEN_FIELDS = {
    "/api/health": {"status", "rover_id", "broker_connected", "contract_version"},
    "/api/rover": {"rover_id", "contract_version", "broker_connected", "generated_at", "pose", "topics", "rejected"},
    "/api/gateway": {"name", "kind", "file", "rover_id", "mqtt", "video", "rover_runtime_mode",
                     "expected_runtime_mode", "mismatch", "physical", "physical_motion"},
}


def routes(app) -> set[tuple[str, str]]:
    found = set()
    for route in app.routes:
        if not route.path.startswith(("/api", "/ws")):
            continue  # FastAPI's own /docs, /openapi.json
        methods = getattr(route, "methods", None)
        found |= {(m, route.path) for m in methods - {"HEAD"}} if methods else {("WS", route.path)}
    return found


@pytest.mark.parametrize("gateway", ["", "fake", "gazebo", "physical"])
def test_routes_and_fields_are_frozen_for_every_gateway(settings, contract, gateway):
    transport = RecordingTransport(replace(settings, gateway=gateway), contract, RoverState(contract))
    app = create_app(transport=transport)
    assert routes(app) == FROZEN_ROUTES
    with TestClient(app) as client:
        for path, fields in FROZEN_FIELDS.items():
            assert set(client.get(path).json()) == fields, path
        with client.websocket_connect("/ws") as ws:
            first = ws.receive_json()
        assert first["type"] == "snapshot" and set(first) == {"type", "snapshot", "events"}
