"""ADR 2026-12-03 live 3D map: thinning, packing and the round trip (pure functions)."""

import json
from pathlib import Path

import jsonschema
import numpy as np

from rover_gateway import map_cloud

ROOT = Path(__file__).resolve().parents[4]
SCHEMA = ROOT / "interfaces" / "schemas" / "mapping_cloud.schema.json"
EXAMPLE = ROOT / "interfaces" / "examples" / "mapping_cloud.json"


def test_round_trip_is_within_half_a_centimetre():
    rng = np.random.default_rng(1)
    xyz = rng.uniform([-30, -30, -3], [30, 30, 5], size=(5000, 3))
    data = map_cloud.cloud_data(xyz, "2026-12-03T12:00:00Z", 0.0, 10000)
    back = map_cloud.decode_points(data)
    assert data["point_count"] == 5000 and not data["truncated"]
    assert np.abs(back - xyz).max() <= 0.005 + 1e-9


def test_one_point_per_voxel_and_cap():
    xyz = np.array([[0.01, 0.01, 0.01], [0.05, 0.02, 0.03], [0.5, 0.0, 0.0], [np.nan, 0.0, 0.0]])
    points, truncated = map_cloud.thin(xyz, 0.2, 10)
    assert len(points) == 2 and not truncated
    grid = np.stack(np.meshgrid(np.arange(100), np.arange(100), [0.0]), axis=-1).reshape(-1, 3)
    points, truncated = map_cloud.thin(grid, 0.5, 1000)
    assert len(points) == 1000 and truncated


def test_span_beyond_the_encoding_is_dropped_and_flagged():
    data = map_cloud.cloud_data(np.array([[0.0, 0.0, 0.0], [700.0, 0.0, 0.0]]), "2026-12-03T12:00:00Z", 0.0, 10)
    assert data["point_count"] == 1 and data["truncated"]


def test_empty_cloud_is_valid():
    data = map_cloud.cloud_data(np.zeros((0, 3)), "2026-12-03T12:00:00Z", 0.2, 10)
    assert data["point_count"] == 0 and data["points_b64"] == ""


def test_data_and_example_match_the_schema():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    data = map_cloud.cloud_data(np.array([[1.0, 2.0, 0.1], [1.5, 2.0, 0.3]]), "2026-12-03T12:00:00Z", 0.2, 10)
    message = {"schema_version": "1.0.0", "message_id": "5b0c7a9e-9f8e-4a4b-8f43-3f6f4a2d9e10",
               "rover_id": "ika-dev-01", "timestamp": "2026-12-03T12:00:00Z", "data": data}
    jsonschema.validate(message, schema)
    example = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    jsonschema.validate(example, schema)
    assert len(map_cloud.decode_points(example["data"])) == example["data"]["point_count"]
