"""R13 coverage core: polygon validation, lanes, evidence rules, terminology (no ROS graph)."""

import math
from pathlib import Path
import re

import numpy as np
import pytest
import yaml

from rover_survey import coverage
from rover_survey.coverage import (DEGRADED_SCAN, SCANNED_NO_INDICATION, SUSPECTED_HAZARD, UNKNOWN, Body,
                                   EvidenceGrid, Policy, Sample)

PKG = Path(__file__).resolve().parents[1]
POLICY = Policy.from_dict(yaml.safe_load((PKG / "config" / "survey_simulation.yaml").read_text()))
DIMENSIONS = yaml.safe_load((PKG.parents[2] / "config" / "simulation" / "sandbox_dimensions.yaml").read_text())
BODY = Body.from_footprint(DIMENSIONS["base_envelope"]["navigation_footprint_xy_m"])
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


# ---------- obstacle-aware lanes (R13 slice 2) ----------

FIELD = [(0.0, 0.0), (8.0, 0.0), (8.0, 4.0), (0.0, 4.0)]
BOX = (3.5, 4.5, 1.5, 2.5)  # xmin, xmax, ymin, ymax


def boxes_lethal(*boxes):
    def lethal(xs, ys):
        xs, ys = np.asarray(xs), np.asarray(ys)
        out = np.zeros(xs.shape, dtype=bool)
        for x0, x1, y0, y1 in boxes:
            out |= (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1)
        return out
    return lethal


def footprint_touches(pose, lethal, margin):
    """Footprint rectangle grown by margin at pose hits a lethal point."""
    x, y, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)
    u, v = np.meshgrid(np.arange(-BODY.rear_m - margin, BODY.front_m + margin + 1e-9, 0.05),
                       np.arange(-BODY.half_width_m - margin, BODY.half_width_m + margin + 1e-9, 0.05))
    return bool(lethal(x + c * u - s * v, y + s * u + c * v).any())


def drive(segments, grid):
    """Detector samples every 0.1 m along driven pieces (the detector is ahead of base_link)."""
    for (x0, y0, yaw), (x1, y1, _) in segments:
        dx, dy = math.cos(yaw) * POLICY.detector_offset_m, math.sin(yaw) * POLICY.detector_offset_m
        n = int(math.hypot(x1 - x0, y1 - y0) / 0.1) + 1
        for k in range(n + 1):
            grid.add_sample(x0 + (x1 - x0) * k / n + dx, y0 + (y1 - y0) * k / n + dy, valid=True, indication=False)


def test_body_from_navigation_footprint():
    assert BODY.front_m == 0.85 and BODY.rear_m == 0.65 and BODY.half_width_m == 0.386
    assert BODY.turn_radius_m == pytest.approx(math.hypot(0.85, 0.2))  # front module corner


def test_goal_margin_covers_the_nav2_goal_tolerance():
    nav2 = yaml.safe_load((PKG.parent / "rover_navigation" / "config" / "nav2_simulation.yaml").read_text())
    checker = nav2["controller_server"]["ros__parameters"]["general_goal_checker"]
    assert POLICY.goal_tolerance_margin_m >= checker["xy_goal_tolerance"]


def test_unobstructed_lane_is_unchanged():
    no_obstacle = boxes_lethal()
    for lane in coverage.plan_lanes(SQUARE, POLICY, start_xy=(0.0, 0.0)):
        segments = coverage.lane_segments(lane, POLICY, BODY, no_obstacle)
        assert len(segments) == 1 and np.allclose(segments[0], lane)


def test_lane_through_obstacle_is_split_and_far_side_driven_towards_it():
    lethal = boxes_lethal(BOX)
    lanes = coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0))
    through = [lane for lane in lanes if BOX[2] < lane[0][1] < BOX[3]]
    assert len(through) == 1
    lane = through[0]
    near, far = coverage.lane_segments(lane, POLICY, BODY, lethal)
    assert near[0][2] == pytest.approx(lane[0][2])            # planned heading up to the obstacle
    assert abs(abs(far[0][2] - lane[0][2]) - math.pi) < 1e-9  # reversed: from the far end towards it
    assert near[0] == pytest.approx(lane[0])                  # starts where the lane starts
    # The far piece starts beyond the far polygon edge so its detector reaches that edge.
    edge_x = FIELD[1][0] if lane[0][2] == pytest.approx(0.0) else FIELD[0][0]
    det_x = far[0][0] + math.cos(far[0][2]) * POLICY.detector_offset_m
    assert det_x == pytest.approx(edge_x, abs=0.11)


def test_split_pieces_keep_the_footprint_off_obstacles():
    boxes = [BOX, (6.6, 7.0, 0.0, 0.6), (1.0, 1.3, 3.2, 3.5)]
    lethal = boxes_lethal(*boxes)
    clearance = POLICY.obstacle_clearance_m - 0.01  # float tolerance
    pieces = 0
    for lane in coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0)):
        for start, end in coverage.lane_segments(lane, POLICY, BODY, lethal):
            pieces += 1
            assert math.hypot(end[0] - start[0], end[1] - start[1]) >= POLICY.min_segment_m - 1e-9
            for k in np.linspace(0.0, 1.0, 21):
                pose = (start[0] + (end[0] - start[0]) * k, start[1] + (end[1] - start[1]) * k, start[2])
                assert not footprint_touches(pose, lethal, clearance), (start, end, k)
    assert pieces > len(coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0)))


def test_piece_ends_leave_room_to_turn_in_place():
    """EXP_SURVEY_002 run 1: a piece ended between obstacle_box_large and a rock behind it; the
    rover could neither spin nor back up and Nav2 looped in recovery until the stuck limit."""
    world_box, rock = (5.5, 6.5, 1.5, 2.5), (8.0, 8.4, 1.9, 2.3)
    lethal = boxes_lethal(world_box, rock)
    polygon = [(4.0, 0.0), (8.0, 0.0), (8.0, 4.0), (4.0, 4.0)]
    radius = BODY.turn_radius_m + POLICY.obstacle_clearance_m + POLICY.goal_tolerance_margin_m - 0.01
    angles = np.linspace(0.0, 2 * math.pi, 73)
    radii = np.linspace(0.0, radius, 12)
    rr, aa = np.meshgrid(radii, angles)
    for lane in coverage.plan_lanes(polygon, POLICY, start_xy=(3.0, -1.0)):
        for piece in coverage.lane_segments(lane, POLICY, BODY, lethal):
            for x, y, _ in piece:
                assert not lethal(x + rr * np.cos(aa), y + rr * np.sin(aa)).any(), (lane, piece)


def test_lane_blocked_along_its_whole_length_is_skipped():
    lane = coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0))[0]
    wall = boxes_lethal((-2.0, 10.0, lane[0][1] - 0.05, lane[0][1] + 0.05))
    assert coverage.lane_segments(lane, POLICY, BODY, wall) == []


def test_unknown_after_split_lanes_stays_next_to_the_obstacle():
    lethal = boxes_lethal(BOX)
    grid = EvidenceGrid(FIELD, POLICY)
    for lane in coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0)):
        drive(coverage.lane_segments(lane, POLICY, BODY, lethal), grid)
    grid.set_unreachable_from(lethal)
    unknown = grid.inside & (grid.state == UNKNOWN) & ~grid.unreachable
    gap_x = np.maximum(np.maximum(BOX[0] - grid.cx, grid.cx - BOX[1]), 0.0)
    gap_y = np.maximum(np.maximum(BOX[2] - grid.cy, grid.cy - BOX[3]), 0.0)
    # Piece ends keep turn radius + clearance + goal margin (1.52 m) from it.
    assert np.all(np.hypot(gap_x, gap_y)[unknown] <= 1.0)
    areas = grid.areas()
    assert 1.0 <= areas["unreachable"] <= 1.44 + 1e-9  # the obstacle: 6 x 6 cell centres of 0.2 m in 1 m
    assert areas["unknown"] <= 3.0  # bands around the obstacle (footprint, clearance, turning room)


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
