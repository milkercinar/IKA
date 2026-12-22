"""ground_station/tools/gcs_latency.py: parity and latency bookkeeping (no broker)."""

from __future__ import annotations

import copy
import importlib.util
import json
import time
from types import SimpleNamespace

import pytest

from gs_backend.config import find_repo_root
from gs_backend.contract import Contract

from conftest import ROVER_ID, local_pose_data, message, status_data

TOOL = find_repo_root() / "ground_station" / "tools" / "gcs_latency.py"
spec = importlib.util.spec_from_file_location("gcs_latency", TOOL)
gcs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gcs)


@pytest.fixture
def contract():
    return Contract(find_repo_root(), ROVER_ID)


def mqtt_msg(contract, key, msg, retain=False):
    return SimpleNamespace(topic=contract[key].path, payload=json.dumps(msg).encode(), retain=retain)


def feed(rec, contract, key, msg, *, to_ws=True, ws_msg=None):
    rec.on_mqtt(None, None, mqtt_msg(contract, key, msg))
    if to_ws:
        rec.on_ws({"type": "rover_message", "topic": key, "message": ws_msg or msg})


def test_percentiles():
    assert gcs.pct([1, 2, 3, 4, 5], 0.5) == 3
    assert gcs.pct([], 0.5) is None
    assert gcs.stats_ms([0.001, 0.003]) == {"n": 2, "p50": 2.0, "p95": 2.9, "max": 3.0, "min": 1.0}


def test_parity_finds_missing_changed_and_extra(contract):
    rec = gcs.Recorder(contract)
    t0 = time.time() - 1
    ok = message(local_pose_data())
    lost = message(status_data())
    changed = message(status_data())
    edited = copy.deepcopy(changed)
    edited["data"]["health"] = "warning"
    feed(rec, contract, "telemetry_pose", ok)
    feed(rec, contract, "telemetry_status", lost, to_ws=False)
    feed(rec, contract, "telemetry_status", changed, ws_msg=edited)
    rec.on_ws({"type": "rover_message", "topic": "telemetry_status", "message": message(status_data())})
    result = gcs.analyse(rec, contract, t0, time.time() + gcs.GRACE_S, {}, {})
    assert result["compared"] == 3
    assert [m["message_id"] for m in result["missing_on_ws"]] == [lost["message_id"]]
    assert [m["message_id"] for m in result["json_mismatch"]] == [changed["message_id"]]
    assert len(result["extra_on_ws"]) == 1
    pose = result["latency_ms"]["telemetry_pose"]
    assert pose["backend"]["n"] == 1 and pose["backend"]["p50"] >= 0


def test_live_map_is_counted_apart_not_missing(contract):
    """mapping_cloud never goes on the WebSocket by design (GET /api/map/live)."""
    rec = gcs.Recorder(contract)
    t0 = time.time() - 1
    cloud = message({"frame_id": "map", "resolution_m": 0.2, "point_count": 1, "points": [[0.0, 0.0, 0.0]]})
    rec.on_mqtt(None, None, mqtt_msg(contract, "mapping_cloud", cloud))
    feed(rec, contract, "telemetry_pose", message(local_pose_data()))
    result = gcs.analyse(rec, contract, t0, time.time() + gcs.GRACE_S, {}, {})
    assert result["compared"] == 1
    assert result["missing_on_ws"] == []
    assert result["http_only"] == {"mapping_cloud": 1}


def test_retained_and_command_messages_are_not_compared(contract):
    rec = gcs.Recorder(contract)
    t0 = time.time() - 1
    rec.on_mqtt(None, None, mqtt_msg(contract, "telemetry_status", message(status_data()), retain=True))
    rec.on_mqtt(None, None, mqtt_msg(contract, "command_stop",
                                     message({"mission_id": "m-1", "reason": "operator_request"})))
    result = gcs.analyse(rec, contract, t0, time.time() + gcs.GRACE_S, {}, {})
    assert result["compared"] == 0
    assert "m-1" in rec.commands


def test_continuity_counts_gaps_over_stale(contract):
    rec = gcs.Recorder(contract)
    now = time.time()
    rec.ws_order = [("telemetry_status", now - 30), ("telemetry_status", now - 15), ("telemetry_status", now - 14)]
    result = gcs.analyse(rec, contract, now - 31, now, {}, {})
    status = result["continuity"]["telemetry_status"]
    assert status["messages"] == 3 and status["gaps_over_stale"] == 1   # 15 s gap > 10 s


def test_wait_state_returns_first_matching_arrival(contract):
    rec = gcs.Recorder(contract)
    for state in ("accepted", "running", "cancelled"):
        rec.on_ws({"type": "rover_message", "topic": "mission_status",
                   "message": message({"mission_id": "m-2", "state": state, "progress_percent": 0,
                                       "detail": "", "error_code": None})})
    assert rec.wait_state("m-2", ("cancelled",), 0.1) is not None
    assert rec.wait_state("m-3", None, 0.05) is None
