"""MQTT 1.2.0 live 3D map (mapping_cloud, ADR 2026-12-03): kept apart, served by GET /api/map/live."""

from __future__ import annotations

import base64
import copy
import json
import struct
import time

from fastapi.testclient import TestClient

from conftest import ROVER_ID, iso, message, raw, status_data
from test_api import RecordingTransport, client, transport  # noqa: F401  (pytest fixtures)

from gs_backend.live_map import STALE_AFTER_S, LiveMapStore, points_problem
from gs_backend.main import create_app
from gs_backend.state import RoverState, Verdict


def cloud_data(points=((0, 0, 0), (100, 50, 20), (300, 0, 10)), stamp_ago=0.0) -> dict:
    packed = b"".join(struct.pack("<HHH", *p) for p in points)
    return {
        "frame_id": "map", "map_stamp": iso(stamp_ago), "voxel_size_m": 0.2,
        "source_point_count": len(points), "point_count": len(points), "truncated": False,
        "encoding": "uint16le_xyz_cm", "scale_m": 0.01,
        "origin": {"x_m": 1.0, "y_m": -2.0, "z_m": 0.1},
        "points_b64": base64.b64encode(packed).decode(),
    }


def deliver(transport, key, data, seconds_ago=0.0):
    return transport.handle_incoming(transport.contract[key].path, raw(message(data, seconds_ago)), False)


def test_canonical_example_is_accepted(contract, repo_root):
    state = RoverState(contract)
    example = json.loads((repo_root / "interfaces/examples/mapping_cloud.json").read_text())
    example["rover_id"] = ROVER_ID
    example["timestamp"] = iso()
    verdict, _ = state.ingest(contract["mapping_cloud"], json.dumps(example).encode(), False)
    assert verdict == Verdict.ACCEPTED
    assert state.live_map.info(True)["point_count"] == 4


def test_map_stays_out_of_snapshot_websocket_and_events(settings, contract):
    transport = RecordingTransport(settings, contract, RoverState(contract))
    pushed = []
    transport.listeners.append(pushed.append)
    assert deliver(transport, "mapping_cloud", cloud_data()) == Verdict.ACCEPTED
    assert "mapping_cloud" not in transport.state.snapshot()["topics"]
    assert not [e for e in pushed if e.get("type") == "rover_message"]
    # One short event for the first map only (no 320 kB in the log, no event per map).
    deliver(transport, "mapping_cloud", cloud_data())
    kinds = [e["kind"] for e in transport.events.recent(50)]
    assert kinds.count("live_map_first") == 1
    assert all(len(json.dumps(e)) < 1000 for e in transport.events.recent(50))


def test_points_must_match_point_count(contract):
    state = RoverState(contract)
    bad = cloud_data()
    bad["point_count"] = 5  # says 5, carries 3
    verdict, _ = state.ingest(contract["mapping_cloud"], raw(message(bad)), False)
    assert verdict == Verdict.SCHEMA_INVALID
    assert points_problem(cloud_data()) is None
    broken = cloud_data()
    broken["points_b64"] = "%%%"
    assert points_problem(broken) == "points_b64 is not base64"
    assert not state.live_map.info(True)["available"]


def test_schema_invalid_map_is_rejected(contract):
    state = RoverState(contract)
    bad = cloud_data()
    bad["encoding"] = "float32"
    verdict, _ = state.ingest(contract["mapping_cloud"], raw(message(bad)), False)
    assert verdict == Verdict.SCHEMA_INVALID


def test_route_sends_points_only_when_the_map_changed(client, transport):
    assert client.get("/api/map/live").json() == {
        "in_contract": True, "available": False, "stale_after_s": STALE_AFTER_S, "received_count": 0,
    }
    deliver(transport, "mapping_cloud", cloud_data())
    first = client.get("/api/map/live").json()
    assert first["available"] and not first["stale"] and first["points_b64"]
    assert first["point_count"] == 3 and first["origin"] == {"x_m": 1.0, "y_m": -2.0, "z_m": 0.1}
    same = client.get("/api/map/live", params={"known": first["message_id"]}).json()
    assert same["points_b64"] is None and same["message_id"] == first["message_id"]
    deliver(transport, "mapping_cloud", cloud_data(points=((1, 1, 1),)))
    newer = client.get("/api/map/live", params={"known": first["message_id"]}).json()
    assert newer["message_id"] != first["message_id"] and newer["points_b64"] and newer["point_count"] == 1


def test_old_map_is_stale():
    now = [time.time()]
    store = LiveMapStore(clock=lambda: now[0])
    store.put(message(cloud_data(stamp_ago=0.0)))
    assert not store.info(True)["stale"]
    now[0] += STALE_AFTER_S + 1
    info = store.info(True)
    assert info["stale"] and info["age_s"] > STALE_AFTER_S and info["received_age_s"] > STALE_AFTER_S


def test_contract_without_the_topic_says_so(settings, contract):
    trimmed = copy.copy(contract)
    trimmed.topics = {k: v for k, v in contract.topics.items() if k != "mapping_cloud"}
    transport = RecordingTransport(settings, trimmed, RoverState(trimmed))
    with TestClient(create_app(transport=transport)) as c:
        body = c.get("/api/map/live").json()
    assert body["in_contract"] is False and body["available"] is False


def test_status_still_counts_as_rover_data_after_a_map(settings, contract):
    # The map is rover data too: it keeps the "rover silent" watch fed like every other topic.
    transport = RecordingTransport(settings, contract, RoverState(contract))
    deliver(transport, "mapping_cloud", cloud_data())
    assert deliver(transport, "telemetry_status", status_data()) == Verdict.ACCEPTED
    kinds = [e["kind"] for e in transport.events.recent(50)]
    assert "rover_heard" in kinds
