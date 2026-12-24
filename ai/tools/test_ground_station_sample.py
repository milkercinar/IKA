"""Tests for the Ground Station sample helpers (host or container; jsonschema optional)."""

import datetime
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ground_station_sample import detection_payload, read_ply, write_ply  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WHEN = datetime.datetime(2026, 11, 25, 12, 0, 0, tzinfo=datetime.timezone.utc)


def test_payload_matches_schema():
    jsonschema = pytest.importorskip("jsonschema")
    payload = detection_payload([("person", 0.951, 640.0, 360.0, 120.0, 280.0), ("backpack", 0.92, 1.0, 2.0, 3.0, 4.0)],
                                1280, 720, "model-x", "dataset_v0.2", "ika-dev-ilker", WHEN)
    schema = json.loads((ROOT / "interfaces/schemas/perception_detections.schema.json").read_text(encoding="utf-8"))
    # jsonschema 3.2 (ROS Humble / ika-dev-sim) has no Draft202012Validator; fall back to Draft 7 as
    # rover_gateway/contract.py does (the schema uses no 2020-12-only keyword).
    validator_class = getattr(jsonschema, "Draft202012Validator", None) or jsonschema.Draft7Validator
    validator = validator_class(schema, format_checker=jsonschema.FormatChecker())
    assert not list(validator.iter_errors(payload))
    assert payload["timestamp"] == "2026-11-25T12:00:00.000Z"
    assert payload["data"]["detections"][0]["bbox_px"] == {"center_x": 640.0, "center_y": 360.0, "width": 120.0, "height": 280.0}


def test_empty_detection_list_is_valid_payload():
    payload = detection_payload([], 1280, 720, "m", "d", "r1", WHEN)
    assert payload["data"]["detections"] == []


def test_ply_roundtrip(tmp_path):
    path = tmp_path / "c.ply"
    assert write_ply(path, [(1.0, 2.0, 3.0), (-1.5, 0.0, 0.25)], [0xFF0000, 0x00FF7F]) == 2
    points, colours, comments = read_ply(path)
    assert points == [(1.0, 2.0, 3.0), (-1.5, 0.0, 0.25)]
    assert colours == [(255, 0, 0), (0, 255, 127)]
    assert any("simulated" in c for c in comments)


def test_ply_rejects_truncated_file(tmp_path):
    path = tmp_path / "c.ply"
    write_ply(path, [(1.0, 2.0, 3.0)], [0])
    path.write_bytes(path.read_bytes()[:-2])
    with pytest.raises(ValueError):
        read_ply(path)
