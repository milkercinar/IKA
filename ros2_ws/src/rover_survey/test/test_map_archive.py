"""R13 per-mission map archive: save/load round trip and integrity (no ROS graph)."""

import numpy as np
import pytest
import yaml

from rover_survey import map_archive
from rover_survey.map_archive import ArchiveError, Grid, Points

MISSION = {"mission_id": "r13 survey/01", "phase": "completed", "completion_code": "ALL_REACHABLE_CELLS_VISITED",
           "detail": "Reachable cells visited under policy (not a safety certification)"}


def layers():
    rng = np.random.default_rng(3)
    grids = {
        "map": Grid("/mapping/map", "nav_msgs/msg/OccupancyGrid", "map", 12.5, 0.2, (-3.0, -2.0),
                    rng.integers(-1, 101, size=(40, 60)).astype(np.int8)),
        "traversability": Grid("/mapping/traversability", "nav_msgs/msg/OccupancyGrid", "map", 12.5, 0.2, (-3.0, -2.0),
                               rng.integers(-1, 101, size=(40, 60)).astype(np.int8)),
        "survey_state": Grid("/mapping/survey_state", "rover_interfaces/msg/SurveyGrid", "map", 12.4, 0.2, (0.0, 0.0),
                             rng.integers(0, 4, size=(20, 25)).astype(np.int8), {"policy_version": "survey-policy-v0.1"}),
    }
    points = Points("/mapping/points", "sensor_msgs/msg/PointCloud2", "map", 12.3,
                    rng.normal(size=(500, 3)).astype(np.float32))
    zones = [{"zone_id": "zone-anomaly-001", "classification": 1, "boundary_xy_m": [[3.6, 1.4], [3.0, 2.0], [2.4, 1.4]],
              "confidence": 0.7, "source_anomaly_id": "anomaly-001"}]
    return grids, points, zones


def test_round_trip_keeps_every_layer_and_its_metadata(tmp_path):
    grids, points, zones = layers()
    path = map_archive.save_archive(tmp_path, MISSION, grids, points, zones, now_utc=1795300000.0)
    assert path.parent.name == "r13_survey_01"  # unsafe characters replaced
    manifest, g, p, z = map_archive.load_archive(path)
    assert manifest["format"] == map_archive.FORMAT and manifest["mission_id"] == MISSION["mission_id"]
    assert manifest["outcome"]["phase"] == "completed" and manifest["missing"] == []
    assert manifest["frame_id"] == "map" and "not a clearance certificate" in manifest["semantics"]
    for name, grid in grids.items():
        assert np.array_equal(g[name].data, grid.data)
        assert (g[name].frame_id, g[name].resolution, g[name].origin_xy) == ("map", 0.2, grid.origin_xy)
        assert (g[name].topic, g[name].msg_type, g[name].stamp_s) == (grid.topic, grid.msg_type, grid.stamp_s)
    assert g["survey_state"].extra == {"policy_version": "survey-policy-v0.1"}
    assert np.array_equal(p.xyz, points.xyz) and z == zones


def test_missing_layers_are_recorded_not_invented(tmp_path):
    grids, _, _ = layers()
    path = map_archive.save_archive(tmp_path, MISSION, {"survey_state": grids["survey_state"]}, None, None)
    manifest, g, p, z = map_archive.load_archive(path)
    assert set(g) == {"survey_state"} and p is None and z is None
    assert manifest["missing"] == ["hazard_zones", "map", "points", "traversability"]


def test_a_changed_or_missing_file_is_refused(tmp_path):
    grids, points, zones = layers()
    path = map_archive.save_archive(tmp_path, MISSION, grids, points, zones)
    blob = bytearray((path / "traversability.npz").read_bytes())
    blob[-10] ^= 0xFF
    (path / "traversability.npz").write_bytes(bytes(blob))
    with pytest.raises(ArchiveError, match="checksum"):
        map_archive.load_archive(path)
    path2 = map_archive.save_archive(tmp_path, MISSION, grids, points, zones)
    (path2 / "points.npz").unlink()
    with pytest.raises(ArchiveError, match="missing"):
        map_archive.load_archive(path2)
    manifest = yaml.safe_load((path2 / "manifest.yaml").read_text())
    manifest["format"] = "other"
    (path2 / "manifest.yaml").write_text(yaml.safe_dump(manifest))
    with pytest.raises(ArchiveError, match="format"):
        map_archive.load_archive(path2)


def test_same_second_saves_do_not_overwrite_and_latest_is_found(tmp_path):
    grids, points, zones = layers()
    first = map_archive.save_archive(tmp_path, MISSION, grids, points, zones, now_utc=1795300000.0)
    second = map_archive.save_archive(tmp_path, MISSION, grids, points, zones, now_utc=1795300000.0)
    third = map_archive.save_archive(tmp_path, dict(MISSION, mission_id="other"), grids, None, None,
                                     now_utc=1795300100.0)
    assert len({first, second, third}) == 3
    assert map_archive.latest_archive(tmp_path, MISSION["mission_id"]) == second
    assert map_archive.latest_archive(tmp_path) == third
    assert map_archive.latest_archive(tmp_path, "none") is None


def test_bad_grid_data_is_rejected(tmp_path):
    grids, _, _ = layers()
    bad = Grid("/mapping/map", "nav_msgs/msg/OccupancyGrid", "map", 0.0, 0.2, (0, 0), np.zeros((3, 3), dtype=float))
    with pytest.raises(ArchiveError):
        map_archive.save_archive(tmp_path, MISSION, {"map": bad}, None, None)
    with pytest.raises(ArchiveError):
        map_archive.save_archive(tmp_path, MISSION, {"elevation": grids["map"]}, None, None)
