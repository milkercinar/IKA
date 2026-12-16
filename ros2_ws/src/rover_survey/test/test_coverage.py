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


def test_lane_end_turns_stay_outside_the_polygon():
    """R13 acceptance 3: with turn clearance, the pivot at each lane end sweeps no polygon cell."""
    radius = BODY.turn_radius_m + 0.1
    grid = EvidenceGrid(FIELD, POLICY)
    for (x0, y0, _), (x1, y1, _) in coverage.plan_lanes(FIELD, POLICY, (0.0, 0.0), turn_clearance_m=radius):
        for x, y in ((x0, y0), (x1, y1)):
            assert not grid._disc(x, y, BODY.turn_radius_m).any(), (x, y)
    plain = coverage.plan_lanes(FIELD, POLICY, (0.0, 0.0))
    assert len(plain) == len(coverage.plan_lanes(FIELD, POLICY, (0.0, 0.0), turn_clearance_m=radius))


def test_an_extended_lane_end_at_an_obstacle_falls_back_to_its_plain_end_only():
    """EXP_HAZARD_001 run 1: a box just beyond the boundary reversed a whole extended lane."""
    radius = BODY.turn_radius_m + 0.1
    plain = coverage.plan_lanes(SQUARE, POLICY, (0.0, 0.0))
    extended = coverage.plan_lanes(SQUARE, POLICY, (0.0, 0.0), turn_clearance_m=radius)
    # Beyond the x = 4 edge: inside the turn check of every extended east end (4.97 + 1.32 m),
    # outside that of the plain ends (westbound start 4.75).
    lethal = boxes_lethal((6.15, 7.0, -1.0, 4.0))
    segments = lambda lane: coverage.lane_segments(lane, POLICY, BODY, lethal)  # noqa: E731
    for p, e in zip(plain, extended):
        lane, pieces = coverage.choose_lane(p, e, segments)
        assert len(pieces) == 1 and pieces[0].probe_m == 0.0
        east, west = (1, 0) if lane[1][0] > lane[0][0] else (0, 1)
        assert lane[east] == p[east] and lane[west] == e[west]  # only the blocked end is plain
        assert abs(lane[0][2] - p[0][2]) < 1e-9  # driving direction kept
    free = boxes_lethal()
    p, e = plain[0], extended[0]
    assert coverage.choose_lane(p, e, lambda lane: coverage.lane_segments(lane, POLICY, BODY, free))[0] == e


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


def footprint_touches(pose, lethal, margin, outline=False):
    """Footprint grown by margin at pose hits a lethal point (rectangle, or the real outline)."""
    x, y, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)
    if outline:
        local = coverage.footprint_shape_points(BODY, margin, 0.05)
        u, v = local[:, 0], local[:, 1]
    else:
        u, v = np.meshgrid(np.arange(-BODY.rear_m - margin, BODY.front_m + margin + 1e-9, 0.05),
                           np.arange(-BODY.half_width_m - margin, BODY.half_width_m + margin + 1e-9, 0.05))
    return bool(lethal(x + c * u - s * v, y + s * u + c * v).any())


def track(pose, length, step=0.1):
    """Poses every step straight ahead of pose for length."""
    x, y, yaw = pose
    n = max(int(round(length / step)), 1)
    return [(x + math.cos(yaw) * length * k / n, y + math.sin(yaw) * length * k / n, yaw) for k in range(n + 1)]


def sample_along(poses, grid):
    """Valid no-indication detector samples (detector ahead of base_link) at each pose."""
    for x, y, yaw in poses:
        off = POLICY.detector_offset_m
        grid.add_sample(x + math.cos(yaw) * off, y + math.sin(yaw) * off, valid=True, indication=False)


def drive_piece(piece, grid):
    """Nav2 start -> end, then the straight probe and the back-out; returns whether reversing was allowed."""
    (x0, y0, yaw), (x1, y1, _) = piece.start, piece.end
    sample_along(track(piece.start, math.hypot(x1 - x0, y1 - y0)), grid)
    if piece.probe_m <= 0 or not grid.scanned_behind(piece.end, BODY):
        return True  # no probe (the node skips it the same way; the hole pass covers the rest)
    ahead = track(piece.end, piece.probe_m)
    sample_along(ahead, grid)
    return grid.reverse_allowed(ahead[-1], piece.end, BODY)


def simulate_survey(polygon, boxes, start=(0.0, 0.0), rounds=2, budget_share=0.5):
    """Lanes, then hole-pass rounds, with perfect execution. Returns (grid, probes, reverse refusals)."""
    lethal = boxes_lethal(*boxes)
    grid = EvidenceGrid(polygon, POLICY)
    refused = 0
    for lane in coverage.plan_lanes(polygon, POLICY, start_xy=start):
        grid.set_unreachable_from(lethal)
        for piece in coverage.lane_segments(lane, POLICY, BODY, lethal):
            refused += not drive_piece(piece, grid)
    grid.set_unreachable_from(lethal)
    probes_run = []
    for _ in range(rounds):
        cells = int(budget_share * 0.02 * grid.areas()["reachable"] / POLICY.cell_m ** 2)
        grid.inaccessible[:] = False  # re-judged every round, as in survey_node
        probes, inaccessible, _ = coverage.plan_probes(grid, POLICY, BODY, lethal, start, skip_budget_cells=cells)
        grid.inaccessible |= inaccessible
        for probe in probes:
            ahead = track(probe.approach, probe.run_in_m + probe.length_m)
            sample_along(ahead, grid)
            refused += not grid.reverse_allowed(ahead[-1], probe.origin, BODY)
        probes_run += probes
        if not probes:
            break
    return grid, probes_run, refused


def test_body_from_navigation_footprint():
    assert BODY.front_m == 0.85 and BODY.rear_m == 0.65 and BODY.half_width_m == 0.386
    assert BODY.turn_radius_m == pytest.approx(math.hypot(0.85, 0.2))  # front module corner


def test_goal_margin_covers_the_precise_nav2_goal_tolerance():
    nav2 = yaml.safe_load((PKG.parent / "rover_navigation" / "config" / "nav2_simulation.yaml").read_text())
    params = nav2["controller_server"]["ros__parameters"]
    assert "precise_goal_checker" in params["goal_checker_plugins"]
    assert POLICY.goal_tolerance_margin_m >= params["precise_goal_checker"]["xy_goal_tolerance"]
    tree = (PKG / "behavior_trees" / "survey_navigate_to_pose.xml").read_text()
    assert 'goal_checker_id="precise_goal_checker"' in tree and "<Spin" not in tree
    # Survey addendum to ADR 2026-12-10: every backup in the survey tree is the escape one.
    assert tree.count("<BackUp ") == tree.count('<BackUp server_name="escape_backup"') == 1
    assert "escape_backup" in nav2["behavior_server"]["ros__parameters"]["behavior_plugins"]


def test_keepout_is_a_global_planning_constraint_only():
    """R14: zones are lethal in the global costmap (plans go around them) but not in the
    local costmap that backup/RPP collision checks use, so a rover whose front module is
    in a just-created zone can still back out of it."""
    nav2 = yaml.safe_load((PKG.parent / "rover_navigation" / "config" / "nav2_simulation.yaml").read_text())
    glob = nav2["global_costmap"]["global_costmap"]["ros__parameters"]
    local = nav2["local_costmap"]["local_costmap"]["ros__parameters"]
    assert glob["filters"] == ["keepout_filter", "transit_filter"]
    assert glob["keepout_filter"]["plugin"] == "nav2_costmap_2d::KeepoutFilter"
    assert glob["keepout_filter"]["filter_info_topic"].startswith("/rover_hazard/")
    assert glob["transit_filter"]["filter_info_topic"].startswith("/rover_survey/")
    assert "filters" not in local
    behaviors = nav2["behavior_server"]["ros__parameters"]
    assert behaviors["costmap_topic"].startswith("local_costmap/")


def test_transit_cost_mask_marks_only_reachable_polygon_ground_without_valid_evidence():
    """R13 acceptance 3 transit cost: pending reachable polygon cells get the cost, every
    other cell is -1 (Humble KeepoutFilter leaves those costmap cells unchanged; 0 would
    turn unobserved cells into free space)."""
    raw = yaml.safe_load((PKG / "config" / "survey_simulation.yaml").read_text())
    value = raw["transit"]["unscanned_cost"]
    assert 0 < value < 100  # passable, never lethal
    grid = EvidenceGrid(SQUARE, POLICY)
    grid.add_sample(0.5, 1.5, valid=True, indication=False)  # one scanned disc on the left
    grid.obstacle |= grid.inside & (grid.cx > 3.5)  # a lethal strip on the right
    mask = grid.transit_cost_mask(value)
    assert mask.shape == grid.state.shape and mask.dtype == np.int8
    pending = grid.inside & grid.pending() & ~grid.unreachable
    assert np.all(mask[pending] == value)
    assert np.all(mask[~pending] == -1)
    assert np.any(grid.inside & ~grid.pending())  # the scanned disc is not costed
    assert set(np.unique(mask)) == {-1, value}


def test_unobstructed_lane_is_unchanged():
    no_obstacle = boxes_lethal()
    for lane in coverage.plan_lanes(SQUARE, POLICY, start_xy=(0.0, 0.0)):
        pieces = coverage.lane_segments(lane, POLICY, BODY, no_obstacle)
        assert len(pieces) == 1 and np.allclose(pieces[0].start, lane[0]) and np.allclose(pieces[0].end, lane[1])
        assert pieces[0].probe_m == 0.0


def test_lane_through_obstacle_is_split_and_probes_reach_both_sides():
    lethal = boxes_lethal(BOX)
    lanes = coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0))
    through = [lane for lane in lanes if BOX[2] < lane[0][1] < BOX[3]]
    assert len(through) == 1
    lane = through[0]
    near, far = coverage.lane_segments(lane, POLICY, BODY, lethal)
    assert near.start == pytest.approx(lane[0])                           # starts where the lane starts
    assert near.start[2] == pytest.approx(lane[0][2])                     # planned heading towards the box
    assert abs(abs(far.start[2] - lane[0][2]) - math.pi) < 1e-9           # far side reversed, towards the box
    edge_x = FIELD[1][0] if lane[0][2] == pytest.approx(0.0) else FIELD[0][0]
    assert far.start[0] + math.cos(far.start[2]) * POLICY.detector_offset_m == pytest.approx(edge_x, abs=0.11)
    for piece in (near, far):
        assert piece.probe_m > 0.0
        tip = track(piece.end, piece.probe_m)[-1]
        front = (tip[0] + math.cos(tip[2]) * BODY.front_m, tip[1] + math.sin(tip[2]) * BODY.front_m)
        gap = max(BOX[0] - front[0], front[0] - BOX[1])
        assert POLICY.obstacle_clearance_m - 0.01 <= gap <= POLICY.obstacle_clearance_m + 0.25


def test_split_pieces_and_probes_keep_the_footprint_off_obstacles():
    boxes = [BOX, (6.6, 7.0, 0.0, 0.6), (1.0, 1.3, 3.2, 3.5)]
    lethal = boxes_lethal(*boxes)
    clearance = POLICY.obstacle_clearance_m - 0.01  # float tolerance
    pieces = 0
    for lane in coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0)):
        for piece in coverage.lane_segments(lane, POLICY, BODY, lethal):
            pieces += 1
            (x0, y0, _), (x1, y1, _) = piece.start, piece.end
            poses = track(piece.start, math.hypot(x1 - x0, y1 - y0)) + track(piece.end, piece.probe_m)
            assert math.hypot(x1 - x0, y1 - y0) + piece.probe_m >= POLICY.min_segment_m - 1e-9
            for pose in poses:
                assert not footprint_touches(pose, lethal, clearance), (piece, pose)
    assert pieces > len(coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0)))


def test_nav2_goals_leave_room_to_turn_in_place():
    """EXP_SURVEY_002 run 1: a piece ended between obstacle_box_large and a rock behind it; the
    rover could neither spin nor back up and Nav2 looped in recovery until the stuck limit."""
    world_box, rock = (5.5, 6.5, 1.5, 2.5), (8.0, 8.4, 1.9, 2.3)
    lethal = boxes_lethal(world_box, rock)
    polygon = [(4.0, 0.0), (8.0, 0.0), (8.0, 4.0), (4.0, 4.0)]
    radius = coverage.turn_radius_for(POLICY, BODY) - 0.11
    angles = np.linspace(0.0, 2 * math.pi, 73)
    rr, aa = np.meshgrid(np.linspace(0.0, radius, 12), angles)
    goals = []
    for lane in coverage.plan_lanes(polygon, POLICY, start_xy=(3.0, -1.0)):
        for piece in coverage.lane_segments(lane, POLICY, BODY, lethal):
            goals += [piece.start, piece.end]
    grid, probes, _ = simulate_survey(polygon, [world_box, rock], start=(3.0, -1.0))
    goals += [probe.approach for probe in probes] + [probe.origin for probe in probes]
    for x, y, _ in goals:
        assert not lethal(x + rr * np.cos(aa), y + rr * np.sin(aa)).any(), (x, y)


def test_lane_blocked_along_its_whole_length_is_skipped():
    lane = coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0))[0]
    wall = boxes_lethal((-2.0, 10.0, lane[0][1] - 0.05, lane[0][1] + 0.05))
    assert coverage.lane_segments(lane, POLICY, BODY, wall) == []


def test_footprint_outline_follows_the_narrow_front_module():
    pts = coverage.footprint_shape_points(BODY, 0.0, 0.05)
    front = pts[pts[:, 0] > 0.80]
    assert front.size and np.abs(front[:, 1]).max() <= 0.2 + 0.06       # module, not the hull width
    assert np.abs(pts[:, 1]).max() == pytest.approx(BODY.half_width_m, abs=0.06)
    grown = coverage.footprint_shape_points(BODY, 0.25, 0.05)
    assert grown[:, 0].max() == pytest.approx(BODY.front_m + 0.25, abs=0.06)


def test_probe_tracks_keep_the_real_footprint_off_obstacles():
    pillar = lambda xs, ys: (np.asarray(xs) - 4.0) ** 2 + (np.asarray(ys) + 5.0) ** 2 <= 0.45 ** 2  # noqa: E731
    polygon = [(2.5, -6.5), (5.5, -6.5), (5.5, -3.5), (2.5, -3.5)]
    grid = EvidenceGrid(polygon, POLICY)
    for lane in coverage.plan_lanes(polygon, POLICY, start_xy=(2.0, -3.0)):
        for piece in coverage.lane_segments(lane, POLICY, BODY, pillar):
            drive_piece(piece, grid)
    grid.set_unreachable_from(pillar)
    probes, _, _ = coverage.plan_probes(grid, POLICY, BODY, pillar, (2.0, -3.0))
    assert probes
    for probe in probes:
        for pose in track(probe.approach, probe.run_in_m + probe.length_m):
            assert not footprint_touches(pose, pillar, POLICY.obstacle_clearance_m - 0.01, outline=True)


def test_obstacle_interior_counts_as_obstacle():
    """A box seen as lethal edges with a flat top in the 2.5D map (EXP_SURVEY_003 diagnosis)."""
    ring = lambda xs, ys: (boxes_lethal((7.0, 9.0, -4.0, -2.0))(xs, ys)  # noqa: E731
                           & ~boxes_lethal((7.25, 8.75, -3.75, -2.25))(xs, ys))
    grid = EvidenceGrid([(6.0, -5.0), (10.0, -5.0), (10.0, -1.0), (6.0, -1.0)], POLICY)
    grid.set_unreachable_from(ring)
    iy, ix, _ = grid.cell_index(8.0, -3.0)
    assert grid.obstacle[iy, ix]                                   # the flat top is part of the obstacle
    iy, ix, _ = grid.cell_index(6.5, -1.5)
    assert not grid.obstacle[iy, ix]                               # open ground stays reachable
    assert grid.areas()["obstacle"] == pytest.approx(4.0, abs=0.5)


def test_clear_run_stops_short_of_an_obstacle():
    rock = boxes_lethal((4.0, 4.3, 1.9, 2.1))
    run = coverage.clear_run((1.0, 2.0, 0.0), 3.0, POLICY, BODY, rock)
    front = 1.0 + run + BODY.front_m
    assert 4.0 - front >= POLICY.obstacle_clearance_m - 1e-9           # clearance kept
    assert 4.0 - front <= POLICY.obstacle_clearance_m + 0.21          # but not much more
    assert coverage.clear_run((1.0, 0.0, 0.0), 3.0, POLICY, BODY, rock) == 3.0  # beside it: full length


def test_body_on_unscanned_ground_is_accounted():
    grid = EvidenceGrid(FIELD, POLICY)
    sample_along(track((0.5, 2.0, 0.0), 3.0), grid)           # a scanned strip along y = 2
    assert grid.body_entered((2.0, 2.0, 0.0), BODY) == 0       # first pose: body inside the strip
    assert grid.body_entered((2.5, 2.0, 0.0), BODY) == 0       # forward along the strip
    turned = grid.body_entered((2.5, 2.0, math.pi / 2), BODY)  # pivot: corners leave the strip
    assert turned > 0
    assert grid.areas()["body_unscanned"] == pytest.approx(turned * POLICY.cell_m ** 2)
    assert grid.body_entered((2.5, 2.0, math.pi / 2), BODY) == 0   # standing still adds nothing


def test_degraded_ground_is_revisited_and_blocks_completion():
    grid = EvidenceGrid(SQUARE, POLICY)
    for x in np.arange(-0.75, 3.3, 0.1):
        for y in np.arange(0.1, 3.0, 0.3):
            grid.add_sample(x + POLICY.detector_offset_m, y, valid=x < 1.5, indication=False)  # sensor fails mid-way
    a = grid.areas()
    assert a["degraded"] > 0.25 * a["reachable"]
    assert coverage.completion(a, 0.02)[0] == "partial"          # degraded is not coverage
    assert np.any(grid.holes() & (grid.state == DEGRADED_SCAN))    # the hole pass goes back to it
    probes, _, _ = coverage.plan_probes(grid, POLICY, BODY, boxes_lethal(), (0.0, 0.0))
    assert probes
    for probe in probes:                                           # healthy again: valid samples
        sample_along(track(probe.approach, probe.run_in_m + probe.length_m), grid)
    assert coverage.completion(grid.areas(), 0.02)[0] == "completed"


def test_probe_turns_only_over_scanned_ground():
    """R13 acceptance 3: the rover turns at a probe's approach and origin; those discs hold valid evidence."""
    grid, probes, _ = None, None, None
    lethal = boxes_lethal(BOX)
    grid = EvidenceGrid(FIELD, POLICY)
    for lane in coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0)):
        for piece in coverage.lane_segments(lane, POLICY, BODY, lethal):
            drive_piece(piece, grid)
    grid.set_unreachable_from(lethal)
    probes, _, _ = coverage.plan_probes(grid, POLICY, BODY, lethal, (0.0, 0.0))
    assert probes
    for probe in probes:
        x, y, _ = probe.approach
        assert grid.turn_over_scanned(x, y, BODY.turn_radius_m)


def test_reverse_only_over_scanned_ground():
    grid = EvidenceGrid(FIELD, POLICY)
    here, back = (3.0, 2.0, 0.0), (2.0, 2.0, 0.0)
    assert not grid.reverse_allowed(here, back, BODY)        # nothing scanned behind
    sample_along(track((0.5, 2.0, 0.0), 2.5), grid)          # drove in from x 0.5
    assert grid.reverse_allowed(here, back, BODY)
    grid.add_sample(1.6, 2.0, valid=True, indication=True)   # an indication behind: never reverse over it
    assert not grid.reverse_allowed(here, back, BODY)


def test_reverse_may_retrace_the_bodys_own_track_but_never_an_indication_or_zone():
    """EXP_SURVEY_003 R14 regression zr2: a zone found during a probe approach outside the
    polygon left the rover facing it with unscanned approach ground behind; backing along
    the track it had just driven adds no ground it has not already been on."""
    grid = EvidenceGrid(FIELD, POLICY)
    here, back = (3.0, 2.0, 0.0), (2.0, 2.0, 0.0)
    assert not grid.reverse_allowed(here, back, BODY)
    for x in np.arange(1.0, 3.01, 0.1):                  # drove in, nothing scanned
        grid.track_body((float(x), 2.0, 0.0), BODY)
    assert grid.reverse_allowed(here, back, BODY)
    assert not grid.reverse_allowed(here, (2.0, 2.6, 0.0), BODY)  # off the track sideways
    grid.add_sample(1.6, 2.0, valid=True, indication=True)
    assert not grid.reverse_allowed(here, back, BODY)
    grid2 = EvidenceGrid(FIELD, POLICY)
    for x in np.arange(1.0, 3.01, 0.1):
        grid2.track_body((float(x), 2.0, 0.0), BODY)
    grid2.mark_zone_time(zone_at(1.4, 2.0, 0.3), 5.0)
    assert not grid2.reverse_allowed(here, back, BODY)


def test_reverse_refusal_names_the_blocking_cell():
    """EXP_RELEASE_006 survey run 2: a probe ended 10-15 deg off its line after 'collision
    ahead'; backing along that heading swings a rear corner over one cell that is neither
    scanned nor the own track. The diagnosis text names it; reverse_allowed is unchanged."""
    box_small = [(6.5, -4.5), (9.5, -4.5), (9.5, -1.5), (6.5, -1.5)]
    grid = EvidenceGrid(box_small, POLICY)
    for k in range(61):                                  # probe from x 4.75 along yaw 0, nothing scanned
        grid.track_body((4.75 + 3.41 * k / 60, -1.60 + 0.10 * k / 60, 0.0), BODY)
    straight = (8.16, -1.50, 0.0)
    assert grid.reverse_allowed(straight, (8.06, -1.50, 0.0), BODY)
    assert grid.reverse_refusal(straight, (8.06, -1.50, 0.0), BODY) == "no blocking cell"
    yaw = math.radians(15.0)
    turned = (8.16, -1.50, yaw)
    behind = (8.16 - 0.1 * math.cos(yaw), -1.50 - 0.1 * math.sin(yaw), yaw)
    assert not grid.reverse_allowed(turned, behind, BODY)
    why = grid.reverse_refusal(turned, behind, BODY)
    assert why.startswith("1 of ") and "neither scanned nor own track 1" in why and "body frame u -0.6" in why
    assert grid.reverse_refusal((-50.0, -1.5, 0.0), (-50.1, -1.5, 0.0), BODY) == "footprint leaves the grid"


def probe_strip(grid, start, length):
    """A straight probe from start: the detector scans its swath, the body leaves its track."""
    poses = track(start, length)
    sample_along(poses, grid)
    for pose in poses:
        grid.track_body(pose, BODY)


def test_back_out_turns_back_onto_the_probe_line_first():
    """EXP_SURVEY_003 R14 acceptance r14k1: the probe ended 10 deg off its line, backing
    straight would leave the scanned strip, so the back-out was cut 1.94 -> 0.94 m and the
    rover stopped next to the box where it could not turn."""
    grid = EvidenceGrid(FIELD, POLICY)
    probe_strip(grid, (1.0, 2.0, 0.0), 3.5)
    here = (4.5, 2.0, math.radians(10.0))
    reverse_ok = lambda pose, target: grid.reverse_allowed(pose, target, BODY)  # noqa: E731
    spin_ok = lambda pose, yaw: grid.spin_allowed(pose, yaw, BODY)  # noqa: E731
    assert not reverse_ok(here, (here[0] - 2.0 * math.cos(here[2]), here[1] - 2.0 * math.sin(here[2]), here[2]))
    assert grid.spin_allowed(here, 0.0, BODY)
    yaw, d = coverage.back_out_plan(here, 0.0, 2.0, reverse_ok, spin_ok)
    assert yaw == 0.0 and d == pytest.approx(2.0)
    # Without the turn: the old, shortened back-out.
    no_yaw, short = coverage.back_out_plan(here, 0.0, 2.0, reverse_ok, lambda pose, yaw: False)
    assert no_yaw is None and 0.0 < short < 2.0 - 0.2
    # On the line already: no turn. Far off it: no turn either (not a small correction).
    assert coverage.back_out_plan((4.5, 2.0, 0.0), 0.0, 2.0, reverse_ok, spin_ok) == (None, pytest.approx(2.0))
    assert coverage.back_out_plan((4.5, 2.0, 0.6), 0.0, 2.0, reverse_ok, spin_ok)[0] is None


def test_short_back_out_still_turns_back_onto_the_line():
    """EXP_TERRAIN_NAT_022 B (test_sim_survey r13-pillar): a 0.15 m probe ended 7.5 deg off
    its line and the straight 0.15 m back-out left the strip with the rear corner. The turn
    back onto the line had to gain 0.2 m, more than the whole back-out, so it was never
    tried and the probe ended 'reverse_refused'. Reaching the full back-out is enough."""
    grid = EvidenceGrid(FIELD, POLICY)
    probe_strip(grid, (1.0, 2.0, 0.0), 3.5)
    here = (4.5, 2.0, math.radians(-12.0))
    reverse_ok = lambda pose, target: grid.reverse_allowed(pose, target, BODY)  # noqa: E731
    spin_ok = lambda pose, yaw: grid.spin_allowed(pose, yaw, BODY)  # noqa: E731
    assert not reverse_ok(here, (here[0] - 0.15 * math.cos(here[2]), here[1] - 0.15 * math.sin(here[2]), here[2]))
    yaw, d = coverage.back_out_plan(here, 0.0, 0.15, reverse_ok, spin_ok)
    assert yaw == 0.0 and d == pytest.approx(0.15)
    # The turn is never taken when it gains nothing.
    blocked = lambda pose, target: False  # noqa: E731
    assert coverage.back_out_plan(here, 0.0, 0.15, blocked, spin_ok) == (None, 0.0)


def test_back_out_tries_whole_steps_from_zero():
    """EXP_SURVEY_009 C run 2 (r13-box-small): a 2.05 m back-out was tried at 2.05, 1.95 ...
    0.15, 0.05 m; 0.10 m fitted (the refusal diagnosis found no blocking cell for it) but
    was never tried, and 0.05 m is no back-out, so the probe ended 'reverse_refused'."""
    here = (4.5, 2.0, 0.0)
    fits = lambda limit: (lambda pose, target: math.hypot(target[0] - pose[0], target[1] - pose[1]) <= limit + 1e-9)  # noqa: E731
    never = lambda pose, yaw: False  # noqa: E731
    assert coverage.back_out_plan(here, 0.0, 2.05, fits(0.12), never) == (None, pytest.approx(0.10))
    assert coverage.back_out_plan(here, 0.0, 2.05, fits(1.0), never) == (None, pytest.approx(1.0))
    assert coverage.back_out_plan(here, 0.0, 2.05, fits(3.0), never) == (None, pytest.approx(2.05))
    assert coverage.back_out_plan(here, 0.0, 0.15, fits(0.12), never) == (None, pytest.approx(0.10))
    assert coverage.back_out_plan(here, 0.0, 2.05, fits(0.05), never) == (None, 0.0)


def test_in_place_turn_only_sweeps_scanned_ground_or_the_track():
    grid = EvidenceGrid(FIELD, POLICY)
    probe_strip(grid, (1.0, 2.0, 0.0), 3.5)
    here = (4.5, 2.0, 0.0)
    assert grid.spin_allowed(here, math.radians(8.0), BODY)          # inside the swath margin
    assert not grid.spin_allowed(here, math.radians(20.0), BODY)     # a corner leaves the strip
    for y in (1.6, 2.4):                                             # neighbouring lanes scanned
        sample_along(track((1.0, y, 0.0), 3.5), grid)
    assert grid.spin_allowed(here, math.radians(20.0), BODY)
    assert not grid.spin_allowed(here, math.radians(90.0), BODY)     # sweeps unscanned ground
    grid.add_sample(5.1, 2.6, valid=True, indication=True)           # an indication at a front corner
    assert not grid.spin_allowed(here, math.radians(20.0), BODY)


def test_leaving_a_keep_out_margin_may_back_over_approach_ground_outside_the_polygon_only():
    """EXP_SURVEY_003 R14 acceptance r14k1: a zone found while pivoting at a probe approach
    outside the polygon, unscanned approach ground behind: the rover held and Nav2
    recoveries backed it out blindly after 90 s in the zone."""
    grid = EvidenceGrid(FIELD, POLICY)
    outside = (9.0, 2.0, math.pi)          # facing the polygon edge x = 8 from outside
    back = (9.7, 2.0, math.pi)
    assert not grid.reverse_allowed(outside, back, BODY)
    assert grid.reverse_allowed(outside, back, BODY, approach_ground=True)
    inside = (6.0, 2.0, 0.0)               # polygon ground behind is not approach ground
    assert not grid.reverse_allowed(inside, (5.0, 2.0, 0.0), BODY, approach_ground=True)
    edge = (10.5, 2.0, math.pi)            # off the grid behind (polygon + 3 m pad): approach ground
    assert not grid.reverse_allowed(edge, (11.5, 2.0, math.pi), BODY)
    assert grid.reverse_allowed(edge, (11.5, 2.0, math.pi), BODY, approach_ground=True)
    grid.mark_zone_time(zone_at(10.2, 2.0, 0.2), 5.0)   # never into a zone
    assert not grid.reverse_allowed(outside, back, BODY, approach_ground=True)


def test_zone_escape_never_backs_deeper_into_a_zone():
    pose = (3.25, 1.2, 0.0)
    behind = zone_at(2.2, 1.2, 0.6)                       # touches the rear, deeper further back
    assert coverage.zone_escape(pose, POLICY, BODY, behind, boxes_lethal((4.0, 9.0, 0.0, 3.0)),
                                lambda target: True) is None


def test_probe_order_keeps_the_set_and_shortens_the_transit():
    raw = []
    for k, (x, y, yaw) in enumerate([(9.5, 1.0, math.pi), (-1.5, 3.0, 0.0), (9.5, 3.0, math.pi), (-1.5, 1.0, 0.0),
                                     (5.0, -1.5, math.pi / 2), (3.0, 5.5, -math.pi / 2)]):
        raw.append(coverage.Probe((x, y, yaw), 0.5, 1.0, ((k, k),)))
    start = (0.0, 0.0)
    ordered = coverage.order_probes(raw, start)
    assert sorted(p.targets for p in ordered) == sorted(p.targets for p in raw)
    assert coverage.probe_route_s(ordered, start) < 0.7 * coverage.probe_route_s(raw, start)
    assert coverage.order_probes([], start) == []
    assert coverage.order_probes(raw[:1], start) == raw[:1]


def test_unreachable_causes_and_completion():
    grid = EvidenceGrid(SQUARE, POLICY)
    sample_along([(x, y, 0.0) for x in np.arange(-0.75, 3.3, 0.1) for y in np.arange(0.1, 3.0, 0.3)], grid)
    grid.set_unreachable_from(boxes_lethal((1.8, 2.2, 1.3, 1.7)))
    a = grid.areas()
    assert a["unreachable"] == pytest.approx(a["obstacle"] + a["inaccessible"] + a["route_unreachable"])
    # An obstacle alone (here already scanned around) does not make the survey partial.
    assert coverage.completion(a, 0.02) == ("completed", coverage.CODE_ALL_REACHABLE)
    fresh = EvidenceGrid(SQUARE, POLICY)
    sample_along([(x, y, 0.0) for x in np.arange(-0.75, 3.3, 0.1) for y in np.arange(0.1, 3.0, 0.3)], fresh)
    fresh.state[fresh.inside & (fresh.cx > 3.6)] = UNKNOWN
    fresh.mark_unreachable_around(3.8, 1.5, 0.6)              # the rover tried and failed there
    assert fresh.areas()["route_unreachable"] > 0
    assert coverage.completion(fresh.areas(), 0.02) == ("partial", coverage.CODE_PARTIAL)


@pytest.mark.parametrize("polygon,boxes,start", [
    (FIELD, [BOX], (0.0, 0.0)),
    # EXP_SURVEY_002 world: obstacle_box_large and the rock found behind it in the traversability map.
    ([(4.0, 0.0), (8.0, 0.0), (8.0, 4.0), (4.0, 4.0)], [(5.5, 6.5, 1.5, 2.5), (8.0, 8.4, 1.9, 2.3)], (3.0, -1.0)),
    (FIELD, [BOX, (6.6, 7.0, 0.0, 0.6), (1.0, 1.3, 3.2, 3.5)], (0.0, 0.0)),
])
def test_hole_pass_completes_reachable_ground(polygon, boxes, start):
    grid, probes, refused = simulate_survey(polygon, boxes, start)
    a = grid.areas()
    assert refused == 0                                           # every back-out stayed on scanned ground
    assert a["unknown"] <= 0.02 * a["reachable"], a               # completed under the policy
    assert coverage.completion(a, 0.02)[0] == "completed"
    # Unreachable is the obstacles plus a thin band the detector cannot reach with the clearance.
    obstacle_area = sum((x1 - x0) * (y1 - y0) for x0, x1, y0, y1 in boxes)
    assert a["inaccessible"] <= 1.5 * len(boxes) and a["obstacle"] <= obstacle_area + 0.6 * len(boxes)
    assert a["valid_scanned"] >= 0.85 * a["requested"] - a["obstacle"]


# ---------- evidence (acceptance 2) ----------

@pytest.mark.parametrize("override,reason", [
    ({"health_ok": False}, "health"),
    ({"quality": 0.5}, "quality"),
    ({"pose_ok": False}, "pose"),
    ({"age_s": 2.0}, "stale"),
    ({"speed_mps": 1.0}, "fast"),
    ({"height_m": 0.6}, "height"),
    ({"height_m": None}, "height"),
    ({"localization_ok": False}, "localization"),  # R12: GLIM silent, map -> odom only held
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


def zone_at(x, y, r):
    return lambda xs, ys: (np.asarray(xs) - x) ** 2 + (np.asarray(ys) - y) ** 2 <= r * r


def test_keepout_cells_are_unreachable_not_unknown():
    grid = EvidenceGrid([(0, 0), (4, 0), (4, 3), (0, 3)], POLICY)
    grid.set_keepout_from(zone_at(2.0, 1.5, 0.5))
    a = grid.areas()
    assert a["keepout"] == pytest.approx(math.pi * 0.25, rel=0.15)
    assert a["unknown"] == pytest.approx(a["requested"] - a["keepout"], abs=1e-6)
    assert a["reachable"] + a["unreachable"] == pytest.approx(a["requested"], abs=1e-6)
    # Keep-out ground is never scanned by the rover, and completion reports it as unreachable.
    grid.state[grid.inside & ~grid.keepout] = SCANNED_NO_INDICATION
    phase, _ = coverage.completion(grid.areas(), 0.02)
    assert phase == "completed" and grid.areas()["keepout"] > 0


def test_body_counts_in_keepout_only_after_the_reaction_time():
    grid = EvidenceGrid([(0, 0), (4, 0), (4, 3), (0, 3)], POLICY)
    grid.mark_zone_time(zone_at(2.5, 1.5, 0.5), now=100.0)
    pose = (1.9, 1.5, 0.0)  # front module (x 0.85) over the zone, as when the detector found it
    assert grid.body_in_keepout(pose, BODY, now=110.0, reaction_s=20.0) == 0
    assert grid.areas()["body_keepout"] == 0.0
    assert grid.body_in_keepout(pose, BODY, now=121.0, reaction_s=20.0) > 0
    assert grid.areas()["body_keepout"] > 0.0
    # A zone published later keeps its own (later) time.
    grid.mark_zone_time(zone_at(0.8, 0.8, 0.4), now=200.0)
    assert grid.body_in_keepout((0.8, 0.8, 0.0), BODY, now=210.0, reaction_s=20.0) == 0


def test_zone_found_mid_survey_is_planned_around_and_the_survey_completes():
    """R14 planning chain with perfect execution: the anomaly baseline turns lane samples
    over a target into a zone (uncertainty + 0.3 m margin, as rover_hazard); the lane is
    left there, later lanes and hole probes treat the zone as lethal and the survey still
    completes with the zone reported as keep-out."""
    from rover_survey.anomaly import AnomalyClusterer, AnomalyPolicy
    target, sigma, peak, margin = (5.0, 2.0), 0.25, 0.9, 0.30
    clusterer = AnomalyClusterer(AnomalyPolicy(signal_threshold=POLICY.indication_threshold))
    zone = {}

    def in_zone(xs, ys):
        if not zone:
            return np.zeros(np.shape(xs), dtype=bool)
        return (np.asarray(xs) - zone["x"]) ** 2 + (np.asarray(ys) - zone["y"]) ** 2 <= zone["r"] ** 2

    lethal = lambda xs, ys: boxes_lethal()(xs, ys) | in_zone(xs, ys)  # noqa: E731
    grid = EvidenceGrid(FIELD, POLICY)
    after_zone = []

    def drive(poses) -> bool:
        """Sample along poses; stop at the pose where a (new) zone appears. Returns completed."""
        for pose in poses:
            if zone:
                after_zone.append(pose)
            x, y, yaw = pose
            dx, dy = x + math.cos(yaw) * POLICY.detector_offset_m, y + math.sin(yaw) * POLICY.detector_offset_m
            s = peak * math.exp(-((dx - target[0]) ** 2 + (dy - target[1]) ** 2) / (2 * sigma ** 2))
            grid.add_sample(dx, dy, valid=True, indication=s >= POLICY.indication_threshold)
            a = clusterer.add(dx, dy, s, valid=True)
            if a is not None and not zone:
                zone.update(x=a.x, y=a.y, r=a.uncertainty_m + margin)
                return False
        return True

    for lane in coverage.plan_lanes(FIELD, POLICY, start_xy=(0.0, 0.0)):
        grid.set_unreachable_from(boxes_lethal())
        grid.set_keepout_from(in_zone)
        for piece in coverage.lane_segments(lane, POLICY, BODY, lethal):
            (x0, y0, _), (x1, y1, _) = piece.start, piece.end
            if not drive(track(piece.start, math.hypot(x1 - x0, y1 - y0))):
                after_zone.clear()  # the escape backs out along the scanned track
                break
    assert zone and math.hypot(zone["x"] - target[0], zone["y"] - target[1]) < 0.35
    for _ in range(3):
        grid.set_unreachable_from(boxes_lethal())
        grid.set_keepout_from(in_zone)
        cells = int(0.5 * 0.02 * grid.areas()["reachable"] / POLICY.cell_m ** 2)
        probes, inaccessible, _ = coverage.plan_probes(grid, POLICY, BODY, lethal, (0.0, 0.0), skip_budget_cells=cells)
        grid.inaccessible = inaccessible
        for probe in probes:
            drive(track(probe.approach, probe.run_in_m + probe.length_m))
        if not probes:
            break
    grid.set_keepout_from(in_zone)
    a = grid.areas()
    assert not any(footprint_touches(p, in_zone, 0.0, outline=True) for p in after_zone)
    assert a["keepout"] > 0.0 and a["suspected"] > 0.0
    assert coverage.completion(a, 0.02)[0] == "completed", a
    assert a["valid_scanned"] >= 0.85 * a["requested"] - a["keepout"] - a["suspected"]


def circle(x, y, r, n=16):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def test_zone_growth_is_measured_outside_the_polygons_of_the_last_replan():
    old = [circle(3.0, 1.3, 0.50)]
    assert coverage.polygon_growth_m([circle(3.0, 1.3, 0.51)], old) == pytest.approx(0.01, abs=0.005)
    assert coverage.polygon_growth_m([circle(3.0, 1.3, 0.40)], old) == 0.0  # shrinking never replans
    assert coverage.polygon_growth_m([circle(3.2, 1.3, 0.50)], old) == pytest.approx(0.2, abs=0.02)
    assert coverage.polygon_growth_m([circle(3.0, 1.3, 0.5), circle(6.0, 2.0, 0.5)], old) > 2.0  # a new zone
    assert math.isinf(coverage.polygon_growth_m([circle(3.0, 1.3, 0.5)], []))
    assert coverage.polygon_growth_m([], old) == 0.0


def test_zone_behind_with_unscanned_ground_there_is_left_forward():
    """EXP_SURVEY_003 R14 regression run 1: the zone appeared while the rover pivoted at
    a lane start outside the polygon; behind it only unscanned approach ground."""
    zone = zone_at(2.6, 1.2, 0.85)
    pose = (3.25, 1.2, 0.0)
    move = coverage.zone_escape(pose, POLICY, BODY, zone, boxes_lethal(), lambda target: False)
    assert move is not None and move[0] == "forward"
    end = (pose[0] + move[1], pose[1], 0.0)
    assert not footprint_touches(end, zone, POLICY.obstacle_clearance_m, outline=True)
    # The shortest such move: 0.1 m less still touches the zone.
    assert footprint_touches((pose[0] + move[1] - 0.1, pose[1], 0.0), zone, POLICY.obstacle_clearance_m,
                             outline=True)


def test_zone_escape_prefers_scanned_ground_behind_and_never_goes_deeper():
    ahead = zone_at(4.6, 1.2, 0.6)
    pose = (3.25, 1.2, 0.0)
    assert coverage.zone_escape(pose, POLICY, BODY, ahead, boxes_lethal(), lambda target: True)[0] == "back"
    assert coverage.zone_escape(pose, POLICY, BODY, ahead, boxes_lethal(), lambda target: False) is None
    behind = zone_at(2.6, 1.2, 0.85)
    blocked = boxes_lethal((4.3, 4.6, 0.8, 1.6))  # a rock right ahead
    assert coverage.zone_escape(pose, POLICY, BODY, behind, blocked, lambda target: False) is None
    assert coverage.zone_escape(pose, POLICY, BODY, zone_at(9.0, 9.0, 0.5), boxes_lethal(), lambda t: False) is None


def test_points_near_zone_polygons():
    square = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    xs, ys = np.array([0.5, 1.5, 1.95, 3.0]), np.array([0.5, 0.5, 0.5, 3.0])
    assert coverage.near_polygons(xs, ys, [square], 0.96).tolist() == [True, True, True, False]
    assert coverage.near_polygons(xs, ys, [], 1.0).tolist() == [False] * 4


def test_ground_reachable_only_through_a_zone_is_not_entered_and_makes_the_survey_partial():
    """AREA_SURVEY_AND_HAZARD_ROUTING rule 7: a wall across the field with one gap; a
    suspected-hazard zone sits in the gap. Probes never cross the zone; the ground a
    probe could reach without the zone is reported unreachable (behind keep-out) and the
    survey ends partial; ground no probe reaches anyway stays "beyond detector reach"."""
    field = [(0.0, 0.0), (6.0, 0.0), (6.0, 3.0), (0.0, 3.0)]
    wall = boxes_lethal((3.0, 3.2, -10.0, 0.8), (3.0, 3.2, 2.2, 10.0))  # gap y 0.8..2.2
    zone = zone_at(3.1, 1.5, 0.5)
    lethal = lambda xs, ys: wall(xs, ys) | zone(xs, ys)  # noqa: E731

    def scanned_west():
        grid = EvidenceGrid(field, POLICY)
        west = grid.cx < 2.9  # the rover has validly scanned everything west of the wall
        grid.state[west] = SCANNED_NO_INDICATION
        grid.motion_scanned[west] = True
        grid.set_unreachable_from(wall)
        return grid

    grid = scanned_west()
    grid.set_keepout_from(zone)
    probes, inaccessible, blocked = coverage.plan_probes(grid, POLICY, BODY, lethal, (1.0, 1.5), terrain_fn=wall)
    assert blocked.any() and not (blocked & inaccessible).any()
    # Ground past the gap and next to the zone; the rest past the wall is beyond any
    # straight probe from the scanned side anyway (inaccessible, completion unaffected).
    assert np.any(grid.cx[blocked] > 3.2) and np.all(np.hypot(grid.cx - 3.1, grid.cy - 1.5)[blocked] < 1.5)
    assert np.any(inaccessible & (grid.cx > 3.2))
    for probe in probes:  # nothing planned through the zone
        assert not any(footprint_touches(p, zone, 0.0, outline=True)
                       for p in track(probe.approach, probe.run_in_m + probe.length_m))
    grid.inaccessible, grid.zone_blocked = inaccessible, blocked
    a = grid.areas()
    assert a["zone_blocked"] == pytest.approx(np.count_nonzero(blocked & grid.inside) * POLICY.cell_m ** 2)
    assert a["reachable"] + a["unreachable"] == pytest.approx(a["requested"], abs=1e-6)
    grid.state[grid.inside & ~grid.unreachable] = SCANNED_NO_INDICATION  # everything else scanned
    assert coverage.completion(grid.areas(), 0.02)[0] == "partial"
    grid.zone_blocked[:] = False
    assert coverage.completion(grid.areas(), 0.02)[0] == "completed"  # the same ground without the zone cause

    # Control: the same wall without a zone; nothing is zone-blocked and the cells the
    # zone blocked are reached by probes through the gap.
    grid = scanned_west()
    probes, _, none = coverage.plan_probes(grid, POLICY, BODY, wall, (1.0, 1.5), terrain_fn=wall)
    assert not none.any()
    targets = {cell for probe in probes for cell in probe.targets}
    assert {(int(iy), int(ix)) for iy, ix in zip(*np.nonzero(blocked))} <= targets


# ---------- acceptance r14m revisions ----------

def box_lethal(x0, x1, y0, y1):
    def fn(xs, ys):
        xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
        return (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1)
    return fn


def test_lane_end_that_lost_its_turn_room_resumes_on_the_re_planned_piece():
    # r14m3 hazard: lane 1 ended 1.17 m from a box mapped only while the lane was driven.
    lane = ((0.03, 0.35, 0.0), (5.47, 0.35, 0.0))
    box = box_lethal(5.5, 6.5, 1.5, 2.5)
    assert coverage.lane_segments(lane, POLICY, BODY, lambda xs, ys: np.zeros(np.shape(xs), bool)) == [
        coverage.Piece(lane[0], lane[1], 0.0)]
    pieces = coverage.lane_segments(lane, POLICY, BODY, box)
    turn = coverage.turn_radius_for(POLICY, BODY)
    end = pieces[0].end
    assert end[0] < 5.47 and math.hypot(5.5 - end[0], 1.5 - end[1]) > turn - 0.1
    # Still before the new end: go on forward to it.
    assert coverage.resume_on_lane(pieces, 0.0, (end[0] - 1.0, 0.38, 0.05)) == (0, 0.0)
    # Already past it: back up the difference along the lane first.
    index, past = coverage.resume_on_lane(pieces, 0.0, (end[0] + 0.6, 0.33, 0.0))
    assert index == 0 and past == pytest.approx(0.6, abs=0.03)
    # Beside the lane, or the other way along it: not on any piece.
    assert coverage.resume_on_lane(pieces, 0.0, (end[0] - 1.0, 1.0, 0.0)) is None
    assert coverage.resume_on_lane(pieces, math.pi, (end[0] - 1.0, 0.35, math.pi)) is None


def test_resume_picks_the_piece_the_rover_is_on_when_a_lane_splits():
    pieces = [coverage.Piece((0.0, 0.0, 0.0), (2.0, 0.0, 0.0), 0.5),
              coverage.Piece((6.0, 0.0, math.pi), (4.0, 0.0, math.pi), 0.5),
              coverage.Piece((5.0, 0.0, 0.0), (8.0, 0.0, 0.0), 0.0)]
    assert coverage.resume_on_lane(pieces, 0.0, (1.0, 0.0, 0.0)) == (0, 0.0)
    assert coverage.resume_on_lane(pieces, 0.0, (2.4, 0.1, 0.0))[0] == 0
    assert coverage.resume_on_lane(pieces, 0.0, (5.5, 0.0, 0.0)) == (2, 0.0)


def test_probe_line_projection():
    pose, along, lateral = coverage.onto_line((1.0, 1.0, math.pi / 2), (1.08, 1.5, 1.6))
    assert pose == pytest.approx((1.0, 1.5, math.pi / 2)) and along == pytest.approx(0.5)
    assert lateral == pytest.approx(-0.08)


def test_knife_edge_probe_keeps_its_planned_length_on_the_planned_line():
    # r14m3 box-small: planned along an obstacle edge, re-checked from a pose 0.1 m beside
    # the line it was cut 3.5 -> 2.2 m every round; on the planned line it stays whole.
    clearance = POLICY.obstacle_clearance_m + 0.1
    edge = BODY.half_width_m + clearance + 0.02
    wall = box_lethal(1.5, 6.0, edge, edge + 1.0)
    line = (0.0, 0.0, 0.0)
    assert coverage.clear_run(line, 3.5, POLICY, BODY, wall) == pytest.approx(3.5)
    beside = (0.3, 0.1, 0.0)  # where a precise Nav2 goal may end
    assert coverage.clear_run(beside, 3.2, POLICY, BODY, wall) < 3.0
    start, along, _ = coverage.onto_line(line, beside)
    assert coverage.clear_run(start, 3.5 - along, POLICY, BODY, wall) == pytest.approx(3.5 - along)


def test_seen_costmap_cells_survive_a_resized_costmap():
    old = np.zeros((10, 10), dtype=bool)
    old[2, 3] = old[9, 9] = True  # cells (x 0.35, y 0.25) and (0.95, 0.95) at 0.1 m from (0, 0)
    out = coverage.regrid_mask(old, (0.0, 0.0, 0.1), (-1.0, -0.5, 0.1), (20, 25))
    assert set(zip(*np.nonzero(out))) == {(7, 13), (14, 19)}
    smaller = coverage.regrid_mask(old, (0.0, 0.0, 0.1), (0.5, 0.5, 0.1), (3, 3))
    assert not smaller.any()  # (0.95, 0.95) lies off a grid ending at 0.8
    assert not coverage.regrid_mask(None, None, (0.0, 0.0, 0.1), (4, 4)).any()


def test_every_planned_turn_pose_passes_the_drive_time_turn_room_check():
    # survey_node checks turn room while driving with a disc one step inside the planners'.
    disc = coverage.disc_local_points(coverage.turn_radius_for(POLICY, BODY) - 0.1)
    rng = np.random.default_rng(7)
    for _ in range(6):
        rocks = rng.uniform([-1.0, -1.0], [6.0, 5.0], size=(3, 2))

        def lethal(xs, ys, rocks=rocks):
            xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
            out = np.zeros(xs.shape, dtype=bool)
            for rx, ry in rocks:
                out |= (xs - rx) ** 2 + (ys - ry) ** 2 <= 0.3 ** 2
            return out

        poses = []
        for y in (0.5, 1.5, 2.5, 3.5):
            for piece in coverage.lane_segments(((-0.6, y, 0.0), (5.6, y, 0.0)), POLICY, BODY, lethal):
                poses += [piece.start, piece.end]
        grid = EvidenceGrid([(0.0, 0.0), (5.0, 0.0), (5.0, 4.0), (0.0, 4.0)], POLICY)
        grid.state[grid.inside & ((grid.cy < 1.0) | (grid.cy > 3.0))] = SCANNED_NO_INDICATION
        grid.set_unreachable_from(lethal)
        probes, _, _ = coverage.plan_probes(grid, POLICY, BODY, lethal, (2.5, 0.5))
        poses += [probe.approach for probe in probes]
        assert poses
        for x, y, _ in poses:
            assert not lethal(x + disc[:, 0], y + disc[:, 1]).any(), (x, y, rocks)


# ---------- back-out along the probe's own track (EXP_SURVEY_012) ----------

def curved_probe(grid, final_deg, curve_m, length=3.4, scan=True, step=0.05):
    """A probe from (1, 2) along yaw 0 whose last curve_m bend to final_deg (a closed-loop
    probe that ends off its line); returns the recorded base_link trace, oldest first."""
    trace, (x, y, yaw) = [], (1.0, 2.0, 0.0)
    n, nc = int(round(length / step)), int(round(curve_m / step))
    for k in range(n + 1):
        if k:
            if k > n - nc:
                yaw += math.radians(final_deg) / nc
            x, y = x + step * math.cos(yaw), y + step * math.sin(yaw)
        trace.append((x, y, yaw))
        grid.track_body((x, y, yaw), BODY)
        if scan:
            sample_along([(x, y, yaw)], grid)
    return trace


def test_retrace_poses_walk_back_along_the_track_with_its_headings():
    trace = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, math.pi / 2)]
    poses = coverage.retrace_poses(trace, 1.55)
    assert poses[0] == (1.0, 1.0, math.pi / 2)
    assert coverage.path_length(poses) == pytest.approx(1.55)
    assert all(math.hypot(b[0] - a[0], b[1] - a[1]) <= 0.1 + 1e-9 for a, b in zip(poses, poses[1:]))
    assert poses[5][:2] == pytest.approx((1.0, 0.5)) and poses[5][2] == pytest.approx(math.pi / 2)
    assert poses[-1][:2] == pytest.approx((0.45, 0.0)) and poses[-1][2] == pytest.approx(0.0)
    assert coverage.path_length(coverage.retrace_poses(trace, 5.0)) == pytest.approx(2.0)  # the whole track
    assert coverage.retrace_poses(trace[:1], 1.0) == [] and coverage.retrace_poses(trace, 0.0) == []


def test_reversing_follower_model_converges_onto_the_track():
    """The precheck models RetreatPath: reversing, it turns the heading back onto the
    track's within a lookahead or so and ends at the track's far end."""
    trace = [(1.0 + 0.05 * k, 2.0, 0.0) for k in range(69)]
    here = (trace[-1][0], 2.0, math.radians(-27.0))
    poses = coverage.retrace_poses(trace, 1.85)
    sim = coverage.reverse_pursuit(poses, here)
    assert math.hypot(sim[-1][0] - poses[-1][0], sim[-1][1] - poses[-1][1]) <= 0.06
    assert abs(math.degrees(sim[-1][2])) < 3.0
    assert max(abs(p[1] - 2.0) for p in sim) < 0.1
    assert all(b[0] <= a[0] + 1e-9 for a, b in zip(sim, sim[1:]))  # only backwards


def test_back_out_retraces_a_probe_that_ended_off_its_line():
    """EXP_SURVEY_010 run 6 (r13-pillar): a probe ended 26.7 deg off its line; backing
    straight swung the rear corner off the strip and the turn back onto the line swept
    unscanned ground: 'reverse_refused'. Along the probe's own track the back-out fits."""
    for final_deg, curve_m in ((-27.0, 0.6), (-45.0, 0.6), (-45.0, 0.3)):
        grid = EvidenceGrid(FIELD, POLICY)
        trace = curved_probe(grid, final_deg, curve_m)
        here = trace[-1]
        reverse_ok = lambda pose, target: grid.reverse_allowed(pose, target, BODY)  # noqa: E731
        spin_ok = lambda pose, yaw: grid.spin_allowed(pose, yaw, BODY)  # noqa: E731
        _, straight = coverage.back_out_plan(here, 0.0, 1.85, reverse_ok, spin_ok)
        assert straight <= 0.5
        assert grid.retrace_allowed(here, coverage.retrace_poses(trace, 1.85), BODY) == pytest.approx(1.85, abs=1e-3)


def test_retrace_never_over_an_indication_or_a_zone_and_needs_a_track():
    grid = EvidenceGrid(FIELD, POLICY)
    trace = curved_probe(grid, -27.0, 0.6)
    here = trace[-1]
    poses = coverage.retrace_poses(trace, 1.85)
    grid.add_sample(2.9, 2.0, valid=True, indication=True)  # on the track, ~1.4 m behind the rover
    allowed = grid.retrace_allowed(here, poses, BODY)
    assert 0.0 < allowed < 1.85 - 0.3
    grid2 = EvidenceGrid(FIELD, POLICY)
    curved_probe(grid2, -27.0, 0.6)
    grid2.mark_zone_time(zone_at(3.2, 2.0, 0.3), 5.0)
    assert grid2.retrace_allowed(here, poses, BODY) < 1.85 - 0.3
    assert grid.retrace_allowed(here, poses[:1], BODY) == 0.0
    # Unscanned ground the body never covered: the follower would leave the track there.
    grid3 = EvidenceGrid(FIELD, POLICY)
    assert grid3.retrace_allowed(here, poses, BODY) == 0.0


def nose_turned_probe(grid, turn_deg, pivot=(0.85, 0.0)):
    """A straight probe from (1, 2) along yaw 0 whose hull then turns turn_deg about a point
    of its front (stopped at an obstacle, the follower still turning it: EXP_SURVEY_012
    run 4); returns the recorded base_link trace, oldest first."""
    trace = curved_probe(grid, 0.0, 0.0)
    x0, y0, _ = trace[-1]
    cx, cy = x0 + pivot[0], y0 + pivot[1]
    for k in range(1, 21):
        a = math.radians(turn_deg) * k / 20
        dx, dy = x0 - cx, y0 - cy
        pose = (cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a), a)
        trace.append(pose)
        grid.track_body(pose, BODY)
    return trace


def test_a_hull_turned_far_about_its_nose_has_no_back_out_but_a_small_turn_has():
    """EXP_SURVEY_013/014: turned 16 deg or more about its nose the body stands beside its
    own strip and cannot back out along its track ('reverse_refused' in EXP_SURVEY_012
    run 4); a probe ended within 8 deg still fits the whole back-out."""
    for pivot in ((0.85, 0.0), (0.85, 0.2), (0.85, -0.2)):
        for turn_deg, fits in ((-5.0, True), (-8.0, True), (-16.0, False), (-23.0, False)):
            grid = EvidenceGrid(FIELD, POLICY)
            trace = nose_turned_probe(grid, turn_deg, pivot)
            here = trace[-1]
            retrace = grid.retrace_allowed(here, coverage.retrace_poses(trace, 1.85), BODY)
            if fits:
                assert retrace >= 1.8, (pivot, turn_deg, retrace)
            else:
                assert retrace < 0.3, (pivot, turn_deg, retrace)


def test_a_drive_that_turns_in_place_is_stalled_but_a_slow_one_is_not():
    """EXP_SURVEY_014 (survey_node PROBE_STALL_S / PROBE_STALL_M): along its line only."""
    line = (1.0, 2.0, math.radians(30.0))
    c, s = math.cos(line[2]), math.sin(line[2])

    def at(d, yaw=line[2], side=0.0):
        return (line[0] + d * c - side * s, line[1] + d * s + side * c, yaw)

    slow = coverage.LineStall(line, 1.5, 0.05)  # slowest regulated speed, 0.1 m/s
    assert not any(slow.update(at(0.1 * k * 0.1), k * 0.1) for k in range(200))
    turning = coverage.LineStall(line, 1.5, 0.05)  # stopped, the hull turning about its nose
    ended = [k * 0.1 for k in range(60) if turning.update(at(0.5, line[2] + 0.02 * k), k * 0.1)]
    assert ended and 1.5 < ended[0] <= 1.7
    sideways = coverage.LineStall(line, 1.5, 0.05)
    ended = [k * 0.1 for k in range(60) if sideways.update(at(0.5, side=0.02 * k), k * 0.1)]
    assert ended and ended[0] <= 1.7
    backwards = coverage.LineStall(line, 1.5, 0.05)
    ended = [k * 0.1 for k in range(60) if backwards.update(at(1.0 - 0.02 * k), k * 0.1)]
    assert ended and ended[0] <= 1.7
    resumed = coverage.LineStall(line, 1.5, 0.05)  # a 1 s pause, then on again: not stalled
    track = [0.1 * min(t, 1.0) + 0.1 * max(t - 2.0, 0.0) for t in (k * 0.1 for k in range(60))]
    assert not any(resumed.update(at(d), k * 0.1) for k, d in enumerate(track))
