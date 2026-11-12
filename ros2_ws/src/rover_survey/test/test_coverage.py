"""R13 coverage core: polygon validation, lanes, evidence rules, terminology (no ROS graph)."""

import math
from pathlib import Path
import re

import numpy as np
import pytest
import yaml

from rover_survey import coverage
from rover_survey.coverage import (DEGRADED_SCAN, SCANNED_NO_INDICATION, SUSPECTED_HAZARD, UNKNOWN, EvidenceGrid,
                                   Policy, Sample)

PKG = Path(__file__).resolve().parents[1]
POLICY = Policy.from_dict(yaml.safe_load((PKG / "config" / "survey_simulation.yaml").read_text()))
SQUARE = [(0.0, 0.0), (4.0, 0.0), (4.0, 3.0), (0.0, 3.0)]


def good_sample(**overrides):
    values = dict(quality=0.95, health_ok=True, age_s=0.05, speed_mps=0.3, height_m=0.14, pose_ok=True, signal=0.0)
    values.update(overrides)
    return Sample(**values)


# ---------- polygon (acceptance 1) ----------

def test_valid_local_map_polygon_is_accepted():
    assert coverage.validate_polygon(SQUARE, "map", POLICY) is None
    assert coverage.polygon_area(SQUARE) == pytest.approx(12.0)


@pytest.mark.parametrize("poly,frame,code", [
    ([(0, 0), (4, 3), (4, 0), (0, 3)], "map", coverage.ERR_INVALID_POLYGON),        # bow tie
    ([(0, 0), (4, 0), (4, 0), (0, 3)], "map", coverage.ERR_INVALID_POLYGON),        # repeated vertex
    ([(0, 0), (4, 0)], "map", coverage.ERR_INVALID_POLYGON),                        # too few vertices
    ([(0, 0), (math.nan, 0), (0, 3)], "map", coverage.ERR_INVALID_POLYGON),         # not finite
    ([(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)], "map", coverage.ERR_AREA_LIMIT),     # too small
    ([(0, 0), (60, 0), (60, 60), (0, 60)], "map", coverage.ERR_AREA_LIMIT),         # too large
    (SQUARE, "wgs84", coverage.ERR_WRONG_FRAME),                                   # global survey disabled
    (SQUARE, "odom", coverage.ERR_WRONG_FRAME),
])
def test_invalid_polygons_are_rejected(poly, frame, code):
    problem = coverage.validate_polygon(poly, frame, POLICY)
    assert problem is not None and problem[0] == code


# ---------- lanes ----------

def test_lanes_cover_the_polygon_at_policy_spacing():
    lanes = coverage.plan_lanes(SQUARE, POLICY, start_xy=(-1.0, -1.0))
    count = math.ceil(3.0 / POLICY.lane_spacing_m)
    spacing = 3.0 / count
    assert len(lanes) == count and spacing <= POLICY.lane_spacing_m
    ys = [lane[0][1] for lane in lanes]
    assert ys[0] == pytest.approx(spacing / 2) and np.allclose(np.diff(ys), spacing)
    assert ys[-1] == pytest.approx(3.0 - spacing / 2)
    # The swath reaches both side edges.
    assert ys[0] - POLICY.swath_m / 2 <= 0.0 and ys[-1] + POLICY.swath_m / 2 >= 3.0
    # Boustrophedon: alternate directions, detector (not body) reaches each edge.
    first, second = lanes[0], lanes[1]
    assert first[0][2] == pytest.approx(0.0) and abs(abs(second[0][2]) - math.pi) < 1e-9
    assert first[0][0] == pytest.approx(0.0 - POLICY.detector_offset_m)
    assert first[1][0] == pytest.approx(4.0 - POLICY.detector_offset_m)
    assert second[1][0] == pytest.approx(0.0 + POLICY.detector_offset_m)


def test_simulated_lane_drive_covers_the_polygon():
    """Detector samples every 0.1 m along the planned lanes leave no unknown cell."""
    grid = EvidenceGrid(SQUARE, POLICY)
    for (x0, y0, yaw), (x1, y1, _) in coverage.plan_lanes(SQUARE, POLICY, start_xy=(0.0, 0.0)):
        dx, dy = math.cos(yaw) * POLICY.detector_offset_m, math.sin(yaw) * POLICY.detector_offset_m
        n = int(math.hypot(x1 - x0, y1 - y0) / 0.1) + 1
        for k in range(n + 1):
            grid.add_sample(x0 + (x1 - x0) * k / n + dx, y0 + (y1 - y0) * k / n + dy, valid=True, indication=False)
    assert grid.areas()["unknown"] == pytest.approx(0.0, abs=0.05)


def test_lanes_start_near_the_rover():
    far_corner = coverage.plan_lanes(SQUARE, POLICY, start_xy=(5.0, 4.0))
    assert far_corner[0][0][1] > 2.0  # top lane first
    assert far_corner[0][0][2] == pytest.approx(math.pi) or far_corner[0][0][2] == pytest.approx(-math.pi)


# ---------- evidence (acceptance 2) ----------

@pytest.mark.parametrize("override,reason", [
    ({"health_ok": False}, "health"),
    ({"quality": 0.5}, "quality"),
    ({"pose_ok": False}, "pose"),
    ({"age_s": 2.0}, "stale"),
    ({"speed_mps": 1.0}, "fast"),
    ({"height_m": 0.6}, "height"),
    ({"height_m": None}, "height"),
])
def test_only_fully_valid_samples_count(override, reason):
    valid, why = coverage.sample_validity(good_sample(**override), POLICY)
    assert not valid and reason in why
    assert coverage.sample_validity(good_sample(), POLICY) == (True, "valid")


def test_invalid_samples_never_make_scanned_evidence():
    grid = EvidenceGrid(SQUARE, POLICY)
    grid.add_sample(2.0, 1.5, valid=False, indication=False)
    assert np.any(grid.state == DEGRADED_SCAN) and not np.any(grid.state == SCANNED_NO_INDICATION)
    grid.add_sample(2.0, 1.5, valid=True, indication=False)
    assert not np.any(grid.state == DEGRADED_SCAN)  # a later valid sample upgrades degraded
    grid.add_sample(2.0, 1.5, valid=False, indication=False)
    assert not np.any(grid.state == DEGRADED_SCAN)  # but an invalid one never downgrades scanned


def test_indication_is_suspected_and_never_overwritten():
    grid = EvidenceGrid(SQUARE, POLICY)
    grid.add_sample(1.0, 1.0, valid=True, indication=True)
    suspected = grid.state == SUSPECTED_HAZARD
    grid.add_sample(1.0, 1.0, valid=True, indication=False)
    grid.add_sample(1.0, 1.0, valid=False, indication=False)
    assert np.array_equal(grid.state == SUSPECTED_HAZARD, suspected)
    grid.add_sample(3.2, 2.2, valid=True, indication=True)
    assert grid.suspected_clusters() == 2


def test_areas_and_unreachable():
    grid = EvidenceGrid(SQUARE, POLICY)
    a = grid.areas()
    assert a["requested"] == pytest.approx(12.0)
    assert a["unknown"] == pytest.approx(a["reachable"]) and a["valid_scanned"] == 0.0
    grid.set_unreachable_from(lambda cx, cy: (cx > 3.0))  # a wall along the east edge
    a = grid.areas()
    assert a["unreachable"] == pytest.approx(3.0, abs=0.3)
    assert a["reachable"] + a["unreachable"] == pytest.approx(np.count_nonzero(grid.inside) * POLICY.cell_m ** 2)
    for x in np.arange(0.2, 3.0, 0.3):
        for y in np.arange(0.2, 3.0, 0.3):
            grid.add_sample(x, y, valid=True, indication=False)
    assert grid.progress() > 95.0
    assert grid.areas()["unknown"] < 0.05 * grid.areas()["reachable"]


def test_cells_outside_polygon_stay_unknown():
    triangle = [(0.0, 0.0), (4.0, 0.0), (0.0, 4.0)]
    grid = EvidenceGrid(triangle, POLICY)
    for x in np.arange(0.0, 4.0, 0.3):
        for y in np.arange(0.0, 4.0, 0.3):
            grid.add_sample(x, y, valid=True, indication=False)
    assert np.all(grid.state[~grid.inside] == UNKNOWN)
    assert set(np.unique(grid.cells_for_message())) <= set(coverage.ROVER_ASSIGNABLE)


# ---------- terminology ----------

FORBIDDEN = re.compile(r"\b(safe|cleared|mine[- ]free|demined|clear)\b", re.IGNORECASE)


def test_no_safe_or_cleared_inference_in_outputs():
    """Detail/completion strings and evidence names never claim safety/clearance."""
    source = (PKG / "rover_survey" / "survey_node.py").read_text() + (PKG / "rover_survey" / "coverage.py").read_text()
    strings = re.findall(r'"([^"\n]*)"', source)
    offending = [s for s in strings if FORBIDDEN.search(s) and "not a safety certification" not in s]
    assert offending == [], offending
    assert coverage.CODE_ALL_REACHABLE == "ALL_REACHABLE_CELLS_VISITED"
