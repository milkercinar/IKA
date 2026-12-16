"""Bounded-coverage core for SurveyArea (pure Python + numpy, no ROS).

Evidence vocabulary is the contract's (compatibility/topic_contract.yaml
survey_policy): a cell becomes SCANNED_NO_INDICATION only from a detector sample
that passed every validity check, and that state means "no indication under the
recorded policy" - never safe, cleared or mine-free. Invalid samples can only
make unknown cells DEGRADED_SCAN; nothing here turns unknown into scanned.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import NamedTuple

import numpy as np

# rover_interfaces/msg/SurveyGrid values (rover may assign the first four only).
UNKNOWN = 0
SCANNED_NO_INDICATION = 1
SUSPECTED_HAZARD = 2
DEGRADED_SCAN = 3
ROVER_ASSIGNABLE = (UNKNOWN, SCANNED_NO_INDICATION, SUSPECTED_HAZARD, DEGRADED_SCAN)

ERR_INVALID_POLYGON = "INVALID_SURVEY_POLYGON"
ERR_AREA_LIMIT = "SURVEY_AREA_OUT_OF_LIMITS"
ERR_WRONG_FRAME = "SURVEY_POLYGON_NOT_IN_MAP"
CODE_ALL_REACHABLE = "ALL_REACHABLE_CELLS_VISITED"
CODE_PARTIAL = "PARTIAL_UNSCANNED_OR_UNREACHABLE"
GRID_PAD_M = 3.0  # motion evidence around the polygon (lane ends and probe approaches lie outside it)


@dataclass(frozen=True)
class Policy:
    """config/survey_simulation.yaml; every value is a simulation placeholder."""

    version: str
    cell_m: float
    swath_m: float
    overlap: float
    detector_offset_m: float  # ground_detector_link ahead of base_link
    min_area_m2: float
    max_area_m2: float
    min_quality: float
    max_reading_age_s: float
    max_speed_mps: float
    height_range_m: tuple[float, float]
    indication_threshold: float
    obstacle_clearance_m: float = 0.25  # footprint margin to lethal cells when splitting lanes
    goal_tolerance_margin_m: float = 0.1  # Nav2 may stop this far from a survey goal (precise checker)
    min_segment_m: float = 0.3          # shorter obstacle-free lane pieces are not driven
    probe_max_m: float = 2.0            # longest straight probe (ahead and back) from a turn-free pose
    probe_headings: int = 16            # approach directions tried for a hole cell

    @property
    def lane_spacing_m(self) -> float:
        return self.swath_m * (1.0 - self.overlap)

    @staticmethod
    def from_dict(d: dict) -> "Policy":
        return Policy(
            version=str(d["policy_version"]),
            cell_m=float(d["cell_m"]),
            swath_m=float(d["detector"]["swath_m"]),
            overlap=float(d["lanes"]["overlap"]),
            detector_offset_m=float(d["detector"]["offset_ahead_m"]),
            min_area_m2=float(d["limits"]["min_area_m2"]),
            max_area_m2=float(d["limits"]["max_area_m2"]),
            min_quality=float(d["sample_validity"]["min_quality"]),
            max_reading_age_s=float(d["sample_validity"]["max_reading_age_s"]),
            max_speed_mps=float(d["sample_validity"]["max_speed_mps"]),
            height_range_m=(float(d["sample_validity"]["height_range_m"][0]),
                            float(d["sample_validity"]["height_range_m"][1])),
            indication_threshold=float(d["indication_threshold"]),
            obstacle_clearance_m=float(d["lanes"]["obstacle_clearance_m"]),
            min_segment_m=float(d["lanes"]["min_segment_m"]),
            goal_tolerance_margin_m=float(d["lanes"]["goal_tolerance_margin_m"]),
            probe_max_m=float(d["lanes"]["probe_max_m"]),
            probe_headings=int(d["holes"]["probe_headings"]),
        )


@dataclass(frozen=True)
class Body:
    """Navigation footprint extents around base_link (sandbox_dimensions.yaml)."""

    front_m: float
    rear_m: float
    half_width_m: float
    turn_radius_m: float  # farthest footprint vertex: the disc an in-place turn sweeps
    polygon: tuple = ()   # convex footprint vertices (x, y) in base_link; () = the extents rectangle

    @staticmethod
    def from_footprint(points) -> "Body":
        xs = [float(p[0]) for p in points]
        return Body(front_m=max(xs), rear_m=-min(xs), half_width_m=max(abs(float(p[1])) for p in points),
                    turn_radius_m=max(math.hypot(float(p[0]), float(p[1])) for p in points),
                    polygon=tuple((float(p[0]), float(p[1])) for p in points))


# ---------- polygon ----------

def polygon_area(poly) -> float:
    total = 0.0
    for (x1, y1), (x2, y2) in zip(poly, list(poly[1:]) + [poly[0]]):
        total += x1 * y2 - x2 * y1
    return abs(total) / 2.0


def _cross(p, q, r) -> float:
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def is_simple(poly) -> bool:
    """No two non-adjacent edges touch or cross; no repeated vertex."""
    n = len(poly)
    edges = [(poly[i], poly[(i + 1) % n]) for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            a, b = edges[i]
            c, d = edges[j]
            d1, d2, d3, d4 = _cross(a, b, c), _cross(a, b, d), _cross(c, d, a), _cross(c, d, b)
            if d1 * d2 <= 0 and d3 * d4 <= 0 and (d1 or d2 or d3 or d4):
                return False
    return len({(round(x, 6), round(y, 6)) for x, y in poly}) == n


def validate_polygon(poly, frame_id: str, policy: Policy) -> tuple[str, str] | None:
    """None if acceptable, else (error_code, detail)."""
    if frame_id != "map":
        return ERR_WRONG_FRAME, f"survey boundary frame '{frame_id}' is not map (WGS84/global survey is disabled)"
    if len(poly) < 3 or not all(math.isfinite(v) for p in poly for v in p):
        return ERR_INVALID_POLYGON, "boundary needs at least 3 finite vertices"
    if not is_simple(poly):
        return ERR_INVALID_POLYGON, "boundary is self-intersecting or repeats a vertex"
    area = polygon_area(poly)
    if not policy.min_area_m2 <= area <= policy.max_area_m2:
        return ERR_AREA_LIMIT, f"area {area:.1f} m2 outside [{policy.min_area_m2}, {policy.max_area_m2}] m2"
    return None


def points_in_polygon(xs: np.ndarray, ys: np.ndarray, poly) -> np.ndarray:
    """Vectorised ray casting."""
    inside = np.zeros(xs.shape, dtype=bool)
    for (x1, y1), (x2, y2) in zip(poly, list(poly[1:]) + [poly[0]]):
        crosses = (y1 > ys) != (y2 > ys)
        with np.errstate(divide="ignore", invalid="ignore"):
            x_cross = x1 + (ys - y1) * (x2 - x1) / (y2 - y1)
        inside ^= crosses & (xs < x_cross)
    return inside


# ---------- lanes ----------

def lane_direction(poly) -> float:
    """Lanes run parallel to the longest boundary edge (fewer turns)."""
    best, angle = -1.0, 0.0
    for (x1, y1), (x2, y2) in zip(poly, list(poly[1:]) + [poly[0]]):
        length = math.hypot(x2 - x1, y2 - y1)
        if length > best:
            best, angle = length, math.atan2(y2 - y1, x2 - x1)
    return angle


def plan_lanes(poly, policy: Policy, start_xy,
               turn_clearance_m: float | None = None) -> list[tuple[tuple[float, float, float], tuple[float, float, float]]]:
    """Boustrophedon lanes as (start pose, end pose) of base_link, (x, y, yaw) in map.

    The fewest lanes whose spacing is at most swath x (1 - overlap), spread
    evenly so the first and last lie half a spacing inside the boundary: the
    swath reaches both edges. base_link targets are shifted back by the
    detector offset so the detector, not the body, reaches each lane's edge.

    turn_clearance_m (R13 acceptance 3): the rover turns in place at each lane
    end; both ends are moved outward along the lane until a disc of this radius
    around base_link lies beyond the boundary, so those turns sweep no polygon
    ground (the lane end runs past the edge, its detector scanning ahead).
    """
    theta = lane_direction(poly)
    c, s = math.cos(theta), math.sin(theta)
    # Polygon in the lane frame (u along lanes, v across).
    local = [(c * x + s * y, -s * x + c * y) for x, y in poly]
    vs = [v for _, v in local]
    span = max(vs) - min(vs)
    count = max(int(math.ceil(span / policy.lane_spacing_m - 1e-9)), 1)
    spacing = span / count
    lanes = []
    for k in range(count):
        v = min(vs) + (k + 0.5) * spacing
        hits = []
        for (u1, v1), (u2, v2) in zip(local, local[1:] + local[:1]):
            if (v1 > v) != (v2 > v):
                hits.append(u1 + (v - v1) * (u2 - u1) / (v2 - v1))
        hits.sort()
        for a, b in zip(hits[0::2], hits[1::2]):  # each inside interval of this scanline
            if b - a > policy.detector_offset_m:
                lanes.append((v, a, b))
    if not lanes:
        return []
    # Start from the lane end nearest the rover, then alternate direction.
    su, sv = c * start_xy[0] + s * start_xy[1], -s * start_xy[0] + c * start_xy[1]
    if abs(lanes[-1][0] - sv) < abs(lanes[0][0] - sv):
        lanes.reverse()
    forward = abs(lanes[0][1] - su) <= abs(lanes[0][2] - su)
    out = []
    off = policy.detector_offset_m
    for v, a, b in lanes:
        u0, u1 = (a - off, b - off) if forward else (b + off, a + off)
        if turn_clearance_m:
            t = turn_clearance_m
            u0, u1 = (min(u0, a - t), max(u1, b + t)) if forward else (max(u0, b + t), min(u1, a - t))
        yaw = theta if forward else theta + math.pi
        yaw = math.atan2(math.sin(yaw), math.cos(yaw))
        to_map = lambda u: (c * u - s * v, s * u + c * v)  # noqa: E731
        out.append(((*to_map(u0), yaw), (*to_map(u1), yaw)))
        forward = not forward
    return out


def choose_lane(plain, extended, segments_fn):
    """Pieces for one lane: extended ends where they are free, plain ends otherwise.

    plain and extended are the same lane from plan_lanes without and with
    turn_clearance_m. An extended end that runs into an obstacle beyond the
    boundary would make lane_segments trim or reverse the whole lane (a lane
    next to a box was driven backwards from 2.5 m outside the polygon,
    EXP_HAZARD_001 run 1), so each end falls back to its plain end on its own;
    if no variant is a single whole piece, the plain lane is split as before
    slice 2d. Returns (lane, pieces).
    """
    for lane in (extended, (extended[0], plain[1]), (plain[0], extended[1])):
        pieces = segments_fn(lane)
        if len(pieces) == 1 and pieces[0] == Piece(lane[0], lane[1], 0.0):
            return lane, pieces
    return plain, segments_fn(plain)


def _runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """Inclusive index ranges of consecutive True values."""
    runs, start = [], None
    for i, value in enumerate(mask):
        if value and start is None:
            start = i
        elif not value and start is not None:
            runs.append((start, i - 1))
            start = None
    if start is not None:
        runs.append((start, len(mask) - 1))
    return runs


class Piece(NamedTuple):
    """One obstacle-free lane piece.

    Nav2 drives base_link from start to end (both leave room to turn in place).
    probe_m > 0: from end the rover then drives straight ahead probe_m towards
    the obstacle and backs out along the same track (reverse only over ground
    its detector just scanned), so the detector reaches ground the turn room
    would otherwise leave unknown.
    """

    start: tuple
    end: tuple
    probe_m: float = 0.0


def lane_segments(lane, policy: Policy, body: Body, lethal_fn, step: float = 0.1) -> list[Piece]:
    """Split one planned lane at lethal traversability cells.

    lane is a (start, end) base_link pose pair from plan_lanes. The detector
    track t in [0, L] runs from the detector's start point along the lane. A
    detector position is drivable with a heading if the footprint plus
    obstacle_clearance_m, placed for that heading, touches no lethal cell
    (lethal_fn(xs, ys) -> bool array; unknown is not lethal). The piece from
    the lane start to the first obstacle keeps the planned heading; the piece
    from the lane end back to the last obstacle is driven reversed, from the
    far end towards it, so the detector (ahead of the body) reaches both sides
    of the obstacle. Between two obstacles the planned heading goes first and
    what it cannot reach is driven reversed. The Nav2 goals of a piece (start
    and end) must leave room to turn in place (no lethal cell within the
    footprint's turn radius + clearance + goal_tolerance_margin_m): a footprint
    on a lethal cell, or a goal wedged between obstacles, kept Nav2 in recovery
    (EXP_SURVEY_002 run 1). The start is trimmed inwards to such a pose; the
    end becomes the last turn-free pose and the rest up to the obstacle (at
    most probe_max_m) is a straight probe (Piece.probe_m). Pieces shorter than
    min_segment_m are skipped and stay unknown (the hole pass may still reach
    them from another side).

    Returns Pieces in driving order along the lane; an unobstructed lane comes
    back as one Piece equal to the lane.
    """
    (x0, y0, yaw), (x1, y1, _) = lane
    ex, ey = math.cos(yaw), math.sin(yaw)
    nx, ny = -ey, ex
    off = policy.detector_offset_m
    dx0, dy0 = x0 + off * ex, y0 + off * ey
    length = (x1 - x0) * ex + (y1 - y0) * ey
    clearance = policy.obstacle_clearance_m
    turn = body.turn_radius_m + clearance + policy.goal_tolerance_margin_m + step
    reach = off + max(body.front_m, body.rear_m, turn) + clearance + step
    half = body.half_width_m + clearance
    span = max(half, turn)
    s = np.arange(-reach, length + reach + step / 2, step)
    # Footprint band sampled edge to edge (its edges matter), turn disc around it.
    w = np.unique(np.concatenate([np.linspace(-half, half, max(int(math.ceil(2 * half / step)), 1) + 1),
                                  np.linspace(-span, span, max(int(math.ceil(2 * span / step)), 1) + 1)]))
    S, W = np.meshgrid(s, w, indexing="ij")
    lethal = np.asarray(lethal_fn(dx0 + S * ex + W * nx, dy0 + S * ey + W * ny), dtype=bool)
    occupied = s[(lethal & (np.abs(W) <= half + 1e-9)).any(axis=1)]
    lethal_s, lethal_w = S[lethal], W[lethal]
    t = np.linspace(0.0, length, max(int(round(length / step)), 1) + 1)

    def turn_free(base: np.ndarray) -> np.ndarray:
        if lethal_s.size == 0:
            return np.ones(base.shape, dtype=bool)
        d2 = (base[:, None] - lethal_s[None, :]) ** 2 + lethal_w[None, :] ** 2
        return np.all(d2 > turn * turn, axis=1)

    def drivable(heading: int) -> np.ndarray:
        # One extra sampling step: an obstacle edge may lie up to a step beyond
        # the nearest sample that found it.
        base = t - heading * off
        lo = base - (body.rear_m if heading > 0 else body.front_m) - clearance - step
        hi = base + (body.front_m if heading > 0 else body.rear_m) + clearance + step
        return np.searchsorted(occupied, hi, side="right") == np.searchsorted(occupied, lo, side="left")

    ahead, back = drivable(1), drivable(-1)
    if ahead.all() and turn_free(np.array([-off, length - off])).all():
        return [Piece(lane[0], lane[1], 0.0)]
    pieces: list[tuple[float, float, float, int]] = []  # (first t, last turn-free t, probe, heading)
    covered = np.zeros(t.shape, dtype=bool)

    def take(i: int, j: int, heading: int):
        free = i + np.nonzero(turn_free(t[i:j + 1] - heading * off))[0]
        if free.size == 0:
            return
        # Driving runs low -> high t for heading +1, high -> low for -1.
        first, last, far = (free[0], free[-1], j) if heading > 0 else (free[-1], free[0], i)
        probe = min(abs(t[far] - t[last]), policy.probe_max_m)
        lo, hi = sorted((t[first], t[last] + heading * probe))
        if hi - lo >= policy.min_segment_m:
            pieces.append((t[first], t[last], probe, heading))
            covered[(t >= lo - 1e-9) & (t <= hi + 1e-9)] = True

    # Lane start up to the first obstacle: planned heading, towards it.
    if ahead[0]:
        take(*_runs(ahead)[0], 1)
    # Lane end back to the last obstacle: reversed heading, towards it.
    rest = back & ~covered
    if rest[-1]:
        take(*_runs(rest)[-1], -1)
    # Between obstacles: planned heading first, the rest reversed.
    for i, j in _runs(ahead & ~covered):
        take(i, j, 1)
    for i, j in _runs(back & ~covered):
        take(i, j, -1)
    pieces.sort(key=lambda p: min(p[0], p[1] + p[3] * p[2]))

    def pose(det_t: float, heading: int):
        base = det_t - heading * off
        h_yaw = yaw if heading > 0 else math.atan2(math.sin(yaw + math.pi), math.cos(yaw + math.pi))
        return (dx0 + base * ex, dy0 + base * ey, h_yaw)

    return [Piece(pose(a, h), pose(b, h), float(probe)) for a, b, probe, h in pieces]


def onto_line(line, here):
    """here projected onto the line through (x, y) with heading yaw: (pose on it, along, lateral).

    along: signed distance from (x, y) along yaw; lateral: signed offset (left +)."""
    x, y, yaw = line
    ux, uy = math.cos(yaw), math.sin(yaw)
    along = (here[0] - x) * ux + (here[1] - y) * uy
    lateral = -(here[0] - x) * uy + (here[1] - y) * ux
    return (x + along * ux, y + along * uy, yaw), along, lateral


def resume_on_lane(pieces, yaw: float, here, lateral_tol: float = 0.35, behind_tol: float = 0.5):
    """Where a rover driving a lane in direction yaw is, among re-planned pieces of it.

    Returns (index, past_m) of the piece driven with heading yaw whose track
    the rover is on (lateral offset <= lateral_tol, at most behind_tol before its
    start), the one with the furthest start if several; past_m > 0 is how far it
    already is beyond that piece's end (it backs up to the end before turning).
    None if it is on no such piece.
    """
    best = None
    for k, piece in enumerate(pieces):
        if abs(float(_wrap(piece.end[2] - yaw))) > 0.1:
            continue
        ux, uy = math.cos(piece.end[2]), math.sin(piece.end[2])
        sx, sy = piece.start[0], piece.start[1]
        s = (here[0] - sx) * ux + (here[1] - sy) * uy
        lateral = abs(-(here[0] - sx) * uy + (here[1] - sy) * ux)
        length = (piece.end[0] - sx) * ux + (piece.end[1] - sy) * uy
        if lateral > lateral_tol or s < -behind_tol:
            continue
        start_along = sx * ux + sy * uy
        if best is None or start_along > best[0]:
            best = (start_along, k, max(s - length, 0.0))
    return None if best is None else (best[1], best[2])


# ---------- footprint geometry ----------

def footprint_local_points(body: Body, margin: float, step: float = 0.1) -> np.ndarray:
    """(N, 2) base_link points covering the footprint rectangle grown by margin, edges included."""
    def axis(lo, hi):
        return np.unique(np.concatenate([np.arange(lo, hi, step), [hi]]))
    u, v = np.meshgrid(axis(-body.rear_m - margin, body.front_m + margin),
                       axis(-body.half_width_m - margin, body.half_width_m + margin), indexing="ij")
    return np.column_stack([u.reshape(-1), v.reshape(-1)])


def footprint_shape_points(body: Body, margin: float, step: float = 0.1) -> np.ndarray:
    """(N, 2) base_link points within margin of the convex footprint polygon (rectangle if none).

    Unlike footprint_local_points this follows the real outline: the front
    module is narrower than the hull, so its corners do not stop a probe early.
    """
    if not body.polygon:
        return footprint_local_points(body, margin, step)
    pts = np.asarray(body.polygon, dtype=float)
    lo, hi = pts.min(axis=0) - margin, pts.max(axis=0) + margin
    gx = np.unique(np.concatenate([np.arange(lo[0], hi[0], step), [hi[0]]]))
    gy = np.unique(np.concatenate([np.arange(lo[1], hi[1], step), [hi[1]]]))
    u, v = np.meshgrid(gx, gy, indexing="ij")
    q = np.column_stack([u.reshape(-1), v.reshape(-1)])
    edges = list(zip(pts, np.roll(pts, -1, axis=0)))
    # Signed side of every edge (positive inside for either winding).
    area2 = sum(a[0] * b[1] - b[0] * a[1] for a, b in edges)
    orient = 1.0 if area2 > 0 else -1.0
    inside = np.ones(len(q), dtype=bool)
    dist = np.full(len(q), np.inf)
    for a, b in edges:
        ab = b - a
        cross = orient * (ab[0] * (q[:, 1] - a[1]) - ab[1] * (q[:, 0] - a[0]))
        inside &= cross >= 0
        f = np.clip(((q - a) @ ab) / float(ab @ ab), 0.0, 1.0)
        d = q - (a + f[:, None] * ab)
        dist = np.minimum(dist, np.hypot(d[:, 0], d[:, 1]))
    keep = inside | (dist <= margin + 1e-9)
    return q[keep]


def to_world(pose, local: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    x, y, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)
    return x + c * local[:, 0] - s * local[:, 1], y + s * local[:, 0] + c * local[:, 1]


def disc_local_points(radius: float, step: float = 0.1) -> np.ndarray:
    r = np.arange(-radius, radius + step / 2, step)
    u, v = np.meshgrid(r, r, indexing="ij")
    keep = u ** 2 + v ** 2 <= radius ** 2
    return np.column_stack([u[keep], v[keep]])


def turn_radius_for(policy: Policy, body: Body, step: float = 0.1) -> float:
    """Room an in-place turn needs at a Nav2 goal (same rule as lane_segments)."""
    return body.turn_radius_m + policy.obstacle_clearance_m + policy.goal_tolerance_margin_m + step


def clear_run(pose, length: float, policy: Policy, body: Body, lethal_fn, step: float = 0.1) -> float:
    """How far straight ahead of pose (up to length) the footprint + clearance stays off lethal cells.

    Re-checked with the newest map right before a probe: obstacles a few metres
    away may not have been in the LiDAR obstacle layer when the probe was planned.
    """
    pts = footprint_shape_points(body, policy.obstacle_clearance_m + step, step)
    x, y, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)
    travel = np.arange(0.0, length + step / 2, step)
    hit = np.asarray(lethal_fn(x + c * (travel[:, None] + pts[None, :, 0]) - s * pts[None, :, 1],
                               y + s * (travel[:, None] + pts[None, :, 0]) + c * pts[None, :, 1]),
                     dtype=bool).any(axis=1)
    if not hit.any():
        return float(length)
    first = int(np.argmax(hit))
    return float(travel[first - 1]) if first > 0 else 0.0


# ---------- suspected-hazard zones (R14) ----------

def _segment_distance(px: np.ndarray, py: np.ndarray, a, b) -> np.ndarray:
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    t = np.zeros(px.shape) if length2 == 0 else np.clip(((px - ax) * dx + (py - ay) * dy) / length2, 0.0, 1.0)
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy))


def polygon_growth_m(new_polygons, old_polygons) -> float:
    """How far the new zone polygons reach outside the old ones (max over the new vertices).

    0 when every new vertex lies inside (or on) an old polygon, inf when there were
    no old polygons. The rover replans only when a zone grows by more than a
    tolerance: an anomaly estimate refines with every observation (about 1 cm),
    and cancelling the goal for each refinement left the rover standing next to
    the zone until its lanes and hole rounds were used up (EXP_SURVEY_003 R14
    regression run 1, ADR R14 zone replan tolerance).
    """
    if not new_polygons:
        return 0.0
    if not old_polygons:
        return math.inf
    worst = 0.0
    for polygon in new_polygons:
        pts = np.asarray(polygon, dtype=float)
        xs, ys = pts[:, 0], pts[:, 1]
        outside = np.full(xs.shape, math.inf)
        for old in old_polygons:
            inside = points_in_polygon(xs, ys, old)
            edges = list(zip(old, list(old[1:]) + [old[0]]))
            dist = np.min([_segment_distance(xs, ys, a, b) for a, b in edges], axis=0)
            outside = np.minimum(outside, np.where(inside, 0.0, dist))
        worst = max(worst, float(outside.max()))
    return worst


def regrid_mask(mask, old_geometry, new_geometry, new_shape) -> np.ndarray:
    """Cells of a bool grid mask moved onto another grid (origin_x, origin_y, resolution).

    A new cell is set if any old set cell's centre falls in it; old cells off the
    new grid are dropped. None (no old mask) gives an empty mask."""
    out = np.zeros(new_shape, dtype=bool)
    if mask is None or old_geometry is None:
        return out
    oy, ox = np.nonzero(mask)
    if oy.size == 0:
        return out
    x0, y0, res = old_geometry
    nx0, ny0, nres = new_geometry
    ix = np.floor((x0 + (ox + 0.5) * res - nx0) / nres).astype(int)
    iy = np.floor((y0 + (oy + 0.5) * res - ny0) / nres).astype(int)
    ok = (ix >= 0) & (iy >= 0) & (ix < new_shape[1]) & (iy < new_shape[0])
    out[iy[ok], ix[ok]] = True
    return out


def near_polygons(xs, ys, polygons, distance: float) -> np.ndarray:
    """Points inside, or within distance of, any polygon."""
    xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    out = np.zeros(xs.shape, dtype=bool)
    for polygon in polygons:
        out |= points_in_polygon(xs, ys, polygon)
        for a, b in zip(polygon, list(polygon[1:]) + [polygon[0]]):
            out |= _segment_distance(xs, ys, a, b) <= distance
    return out


def zone_escape(pose, policy: Policy, body: Body, in_zones_fn, lethal_terrain_fn, reverse_ok_fn,
                max_m: float = 2.0, step: float = 0.1):
    """Shortest straight move that takes the footprint + clearance off every keep-out zone.

    ('back', d) | ('forward', d) | None (also when nothing touches a zone).
    Backing may only enter validly scanned ground or the body's own track
    (reverse_ok_fn(target pose), AREA_SURVEY_AND_HAZARD_ROUTING rule 3). Driving forward lets the detector lead
    (it scans the ground before the body reaches it, as on a lane), so only lethal
    terrain with clearance and the zones limit it: along the way the footprint +
    clearance never touches more zone than at the start (backing likewise). A zone found while
    pivoting at a lane start can lie behind the rover with only unscanned
    approach ground there (EXP_SURVEY_003 R14 regression run 1). Ties go to backing.
    """
    pts = footprint_shape_points(body, policy.obstacle_clearance_m, step)
    x, y, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)

    def zone_points(d: float) -> int:
        return int(np.asarray(in_zones_fn(*to_world((x + c * d, y + s * d, yaw), pts)), dtype=bool).sum())

    start = zone_points(0.0)
    if start == 0:
        return None
    back_open = True
    forward_open = zone_points(step) <= start
    forward_free = clear_run(pose, max_m, policy, body, lethal_terrain_fn, step)
    for d in np.arange(0.2, max_m + step / 2, step):
        d = float(round(d, 3))
        if back_open:
            behind = zone_points(-d)
            if behind > start or not reverse_ok_fn((x - c * d, y - s * d, yaw)):
                back_open = False
            elif behind == 0:
                return ("back", d)
        if forward_open:
            inside = zone_points(d)
            if d > forward_free + 1e-9 or inside > start:
                forward_open = False
            elif inside == 0:
                return ("forward", d)
        if not back_open and not forward_open:
            break
    return None


def back_out_plan(here, line_yaw: float, back: float, reverse_ok_fn, spin_ok_fn, step: float = 0.1,
                  max_align_rad: float = 0.35, min_gain_m: float = 0.2):
    """Longest straight back-out after a probe, turning back onto the probe line first if that helps.

    (align_yaw | None, distance); distance 0.0: no back-out is allowed.
    reverse_ok_fn(from_pose, to_pose), spin_ok_fn(pose, yaw). Backup reverses along
    the current heading, and a closed-loop probe may end a few degrees off its line
    (precise goal checker yaw tolerance 0.3 rad): backing straight then leaves the
    scanned strip, so the back-out was shortened and the rover stopped where an
    in-place turn did not fit (EXP_SURVEY_003 R14 acceptance r14k1: 1.94 -> 0.94 m
    next to box-large at 10 deg, six probes failed after it). A small in-place turn
    back onto the line (only over ground a back-out may enter) lets it retrace the
    strip to the turn-free probe start.

    The turn must gain min_gain_m, or reach the full back-out: a 0.15 m back-out
    could never gain 0.2 m, so after a short probe that ended 7.5 deg off its line
    the turn was never tried and the probe ended 'reverse_refused' (EXP_TERRAIN_NAT_022
    B, test_sim_survey r13-pillar; the rear corner of the straight back-out left the strip).
    """
    def longest(pose) -> float:
        # The full back-out, then whole steps from zero: steps counted down from back
        # skipped them (2.05 m tried 0.15 and 0.05 but never 0.10, and a 0.10 m back-out
        # that fitted ended 'reverse_refused'; EXP_SURVEY_009 C run 2, r13-box-small).
        c, s = math.cos(pose[2]), math.sin(pose[2])
        whole = int(math.floor(back / step + 1e-9))
        for d in [back] + [k * step for k in range(whole, 0, -1) if k * step < back - 1e-9]:
            if reverse_ok_fn(pose, (pose[0] - d * c, pose[1] - d * s, pose[2])):
                return float(d)
        return 0.0

    now = longest(here)
    if now >= back - 1e-6:
        return None, now
    delta = math.atan2(math.sin(line_yaw - here[2]), math.cos(line_yaw - here[2]))
    if not 0.02 <= abs(delta) <= max_align_rad or not spin_ok_fn(here, line_yaw):
        return None, now
    aligned = longest((here[0], here[1], line_yaw))
    return (line_yaw, aligned) if aligned >= min(now + min_gain_m, back - 1e-6) and aligned > now else (None, now)


def retrace_poses(trace, back: float, step: float = 0.1) -> list:
    """Poses back along a probe's own recorded track, newest first, for up to back metres.

    trace: (x, y, yaw) of base_link while the probe drove forward, oldest first (the
    last entry is where the rover stands). Each returned pose keeps the heading the
    body had there: reversing along the track the body covers the ground it just
    covered. Spaced step apart (the first is the rover's own pose); [] without a track.
    """
    pts = [tuple(p) for p in reversed(list(trace))]
    if len(pts) < 2 or back <= 0.0:
        return []
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = min(back, cum[-1])
    if total <= 1e-9:
        return []
    wanted = [k * step for k in range(int(math.floor(total / step + 1e-9)) + 1)]
    if total - wanted[-1] > 1e-6:
        wanted.append(total)
    out, seg = [], 0
    for d in wanted:
        while seg < len(pts) - 2 and cum[seg + 1] < d - 1e-12:
            seg += 1
        a, b = pts[seg], pts[seg + 1]
        length = cum[seg + 1] - cum[seg]
        f = 0.0 if length < 1e-12 else min(max((d - cum[seg]) / length, 0.0), 1.0)
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, b[2] if f > 0.5 else a[2]))
    return out


def path_length(poses) -> float:
    return float(sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(poses, poses[1:])))


class LineStall:
    """EXP_SURVEY_014: has a drive along the line (x, y, yaw) stalled? It has once it gained
    less than gain metres along the line within window seconds. Turning in place, moving
    sideways or backwards is no gain (Nav2's PoseProgressChecker counts a turn as progress)."""

    def __init__(self, line, window: float, gain: float):
        self.line, self.window, self.gain = line, window, gain
        self.mark = None  # (metres along the line, time it was reached)

    def along(self, pose) -> float:
        x, y, yaw = self.line
        return (pose[0] - x) * math.cos(yaw) + (pose[1] - y) * math.sin(yaw)

    def update(self, pose, now: float) -> bool:
        along = self.along(pose)
        if self.mark is None or along >= self.mark[0] + self.gain:
            self.mark = (along, now)
            return False
        return now - self.mark[1] > self.window


def reverse_pursuit(poses, here, lookahead: float = 0.4, speed: float = 0.2, max_turn: float = 0.8,
                    dt: float = 0.05, end_tol: float = 0.05) -> list:
    """Where a reversing pure-pursuit follower (nav2_simulation.yaml RetreatPath: RPP,
    allow_reversing, lookahead_dist) takes base_link from here along poses (retrace_poses).

    Model of the controller only (no slip, no smoothing): carrot = first path point at
    least lookahead from the rover past the closest point, curvature 2 y / d^2 in the
    rover frame, speed negative while the carrot is behind. Poses every dt, until the
    rover is within end_tol of the last path point or stops progressing."""
    if len(poses) < 2:
        return [tuple(here)]
    xs = np.array([p[0] for p in poses])
    ys = np.array([p[1] for p in poses])
    x, y, yaw = here
    out = [(x, y, yaw)]
    total = path_length(poses)
    closest = 0
    for _ in range(int(3.0 * total / (speed * dt)) + 50):
        d = np.hypot(xs - x, ys - y)
        closest = closest + int(np.argmin(d[closest:min(closest + 20, len(poses))]))
        if math.hypot(xs[-1] - x, ys[-1] - y) <= end_tol:
            break
        ahead = np.nonzero(d[closest:] >= lookahead)[0]
        k = closest + int(ahead[0]) if ahead.size else len(poses) - 1
        c, s_ = math.cos(yaw), math.sin(yaw)
        dx, dy = xs[k] - x, ys[k] - y
        u, v = c * dx + s_ * dy, -s_ * dx + c * dy
        dist2 = u * u + v * v
        if dist2 < 1e-9:
            break
        lin = speed if u >= 0.0 else -speed
        turn = max(-max_turn, min(max_turn, lin * 2.0 * v / dist2))
        x, y, yaw = x + lin * c * dt, y + lin * s_ * dt, yaw + turn * dt
        out.append((x, y, yaw))
    return out


# ---------- evidence grid ----------

def _shift_or(mask: np.ndarray) -> np.ndarray:
    """4-neighbourhood dilation by one cell."""
    out = mask.copy()
    out[1:, :] |= mask[:-1, :]
    out[:-1, :] |= mask[1:, :]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    return out


def obstacle_with_interior(lethal: np.ndarray, close_cells: int = 2) -> np.ndarray:
    """Lethal cells plus free cells they enclose: not 4-connected to the grid border
    once gaps of up to close_cells between lethal cells are closed (0.4 m at 0.2 m
    cells, narrower than the rover). Only enclosed cells are added, not the gaps."""
    if not lethal.any():
        return lethal
    closed = lethal
    for _ in range(close_cells):
        closed = _shift_or(closed)
    for _ in range(close_cells):
        closed = ~_shift_or(~closed)
    closed |= lethal
    free = ~closed
    outside = np.zeros(lethal.shape, dtype=bool)
    # (enclosed interiors; compact clusters get their convex hull in obstacle_extent)
    outside[0, :], outside[-1, :], outside[:, 0], outside[:, -1] = free[0, :], free[-1, :], free[:, 0], free[:, -1]
    while True:
        grown = _shift_or(outside) & free
        if np.array_equal(grown, outside):
            break
        outside = grown
    return lethal | (free & ~outside)


def _convex_hull(points: np.ndarray) -> np.ndarray:
    """Monotone chain hull of (N, 2) points, counter-clockwise."""
    pts = np.unique(points, axis=0)
    if len(pts) < 3:
        return pts
    pts = pts[np.lexsort((pts[:, 1], pts[:, 0]))]

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and _cross(out[-2], out[-1], p) <= 0:
                out.pop()
            out.append(tuple(p))
        return out
    lower, upper = half(pts), half(pts[::-1])
    return np.array(lower[:-1] + upper[:-1])


def obstacle_extent(lethal: np.ndarray, cx: np.ndarray, cy: np.ndarray, res: float,
                    compact_m: float = 1.5) -> np.ndarray:
    """Cells occupied by obstacles: lethal cells, enclosed interiors, and the convex hull
    of every compact lethal cluster (at most compact_m across). A 2.5D map marks a
    box's steep edges lethal but may leave its flat top as ordinary cells."""
    occupied = obstacle_with_interior(lethal)
    seen = np.zeros(lethal.shape, dtype=bool)
    grown = _shift_or(lethal)  # clusters joined across one-cell gaps
    grown |= np.roll(np.roll(lethal, 1, 0), 1, 1) | np.roll(np.roll(lethal, -1, 0), -1, 1)
    for iy, ix in zip(*np.nonzero(lethal)):
        if seen[iy, ix]:
            continue
        cluster = np.zeros(lethal.shape, dtype=bool)
        cluster[iy, ix] = True
        while True:
            nxt = _shift_or(cluster) & grown
            nxt |= cluster
            if np.array_equal(nxt, cluster):
                break
            cluster = nxt
        members = cluster & lethal
        seen |= members
        ys, xs = np.nonzero(members)
        if len(ys) < 3:
            continue
        corners = np.concatenate([np.column_stack([cx[ys, xs] + dx * res / 2, cy[ys, xs] + dy * res / 2])
                                  for dx in (-1, 1) for dy in (-1, 1)])
        if np.ptp(corners[:, 0]) > compact_m or np.ptp(corners[:, 1]) > compact_m:
            continue
        hull = _convex_hull(corners)
        window = (np.abs(cx - corners[:, 0].mean()) <= compact_m) & (np.abs(cy - corners[:, 1].mean()) <= compact_m)
        occupied |= window & points_in_polygon(cx, cy, [tuple(p) for p in hull])
    return occupied


class EvidenceGrid:
    """Survey evidence over the polygon's bounding box plus GRID_PAD_M (map frame, row-major [iy, ix]).

    Reported evidence (state, areas, message) covers cells inside the polygon
    only. The padded motion layer remembers where valid no-indication samples
    fell anywhere in the grid; it only decides whether a reverse move stays on
    scanned ground and is never reported as survey evidence.

    Unreachable cells have three causes, reported separately: obstacle (lethal
    traversability), inaccessible (no footprint-clear pose puts the detector
    over the cell under the policy) and route (the rover tried and failed).
    """

    def __init__(self, poly, policy: Policy, pad_m: float = GRID_PAD_M):
        self.poly = list(poly)
        self.policy = policy
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        self.res = policy.cell_m
        self.x0, self.y0 = min(xs) - pad_m, min(ys) - pad_m
        self.width = max(int(math.ceil((max(xs) + pad_m - self.x0) / self.res)), 1)
        self.height = max(int(math.ceil((max(ys) + pad_m - self.y0) / self.res)), 1)
        cx = self.x0 + (np.arange(self.width) + 0.5) * self.res
        cy = self.y0 + (np.arange(self.height) + 0.5) * self.res
        self.cx, self.cy = np.meshgrid(cx, cy)
        self.inside = points_in_polygon(self.cx, self.cy, self.poly)
        shape = (self.height, self.width)
        self.state = np.full(shape, UNKNOWN, dtype=np.int8)
        self.obstacle = np.zeros(shape, dtype=bool)
        self.inaccessible = np.zeros(shape, dtype=bool)
        self.route_unreachable = np.zeros(shape, dtype=bool)
        # R14 rule 7: reachable only through a suspected-hazard keep-out zone (not entered).
        self.zone_blocked = np.zeros(shape, dtype=bool)
        self.keepout = np.zeros(shape, dtype=bool)  # inside a suspected-hazard keep-out zone (R14)
        # R14 acceptance: when each cell (whole padded grid) first became keep-out, and
        # the cells the body covered after the reaction time had passed for them.
        self.zone_since = np.full(shape, np.inf)
        self.body_keepout = np.zeros(shape, dtype=bool)
        self.motion_scanned = np.zeros(shape, dtype=bool)
        self.motion_hazard = np.zeros(shape, dtype=bool)
        # R13 acceptance 3: polygon cells the body entered before they held valid
        # no-indication evidence (pivot corners, reversing, curved transits).
        self.body_unscanned = np.zeros(shape, dtype=bool)
        # Every cell (whole padded grid) the body has covered in this mission: its own
        # track. Retracing it adds no ground the rover has not already been on.
        self.body_track = np.zeros(shape, dtype=bool)
        self._under: np.ndarray | None = None

    @property
    def unreachable(self) -> np.ndarray:
        return self.obstacle | self.inaccessible | self.zone_blocked | self.route_unreachable | self.keepout

    def set_keepout_from(self, zone_mask_fn) -> None:
        """zone_mask_fn(cx, cy) -> bool array: inside a suspected-hazard keep-out zone.

        The whole zone is kept out, whatever evidence its cells already hold (the
        detector swath covers most of it before the zone exists): it is reported as
        keep-out, not as reachable or validly scanned ground."""
        self.keepout |= self.inside & np.asarray(zone_mask_fn(self.cx, self.cy), dtype=bool)

    def mark_zone_time(self, zone_mask_fn, now: float) -> None:
        """Record now for cells that entered a keep-out zone since the last call."""
        new = np.asarray(zone_mask_fn(self.cx, self.cy), dtype=bool) & np.isinf(self.zone_since)
        self.zone_since[new] = now

    def body_in_keepout(self, pose, body: Body, now: float, reaction_s: float) -> int:
        """Cells under the body at pose that had been keep-out for at least reaction_s
        (the time to stop, replan and back out); returns how many were new."""
        bad = self.cells_under(pose, body) & (self.zone_since <= now - reaction_s) & ~self.body_keepout
        self.body_keepout |= bad
        return int(bad.sum())

    def _disc_all(self, x: float, y: float, radius: float) -> np.ndarray:
        return (self.cx - x) ** 2 + (self.cy - y) ** 2 <= radius ** 2

    def _disc(self, x: float, y: float, radius: float) -> np.ndarray:
        return self.inside & self._disc_all(x, y, radius)

    def cell_index(self, xs, ys):
        """(iy, ix, in_grid) for map points."""
        ix = np.floor((np.asarray(xs) - self.x0) / self.res).astype(int)
        iy = np.floor((np.asarray(ys) - self.y0) / self.res).astype(int)
        ok = (ix >= 0) & (iy >= 0) & (ix < self.width) & (iy < self.height)
        return iy, ix, ok

    def add_sample(self, x: float, y: float, valid: bool, indication: bool) -> None:
        """One detector sample at map (x, y), swath disc of radius swath/2."""
        around = self._disc_all(x, y, self.policy.swath_m / 2.0)
        if valid and indication:
            self.motion_hazard |= around
        elif valid:
            self.motion_scanned |= around
        cells = around & self.inside
        if not valid:
            # Never downgrades evidence that a valid sample produced.
            self.state[cells & (self.state == UNKNOWN)] = DEGRADED_SCAN
        elif indication:
            self.state[cells] = SUSPECTED_HAZARD
        else:
            upgradable = cells & ((self.state == UNKNOWN) | (self.state == DEGRADED_SCAN))
            self.state[upgradable] = SCANNED_NO_INDICATION

    def set_unreachable_from(self, lethal_mask_fn) -> None:
        """lethal_mask_fn(cx, cy) -> bool array: obstacle/too steep in traversability.

        A 2.5D map marks an obstacle's steep edges lethal but can leave its flat
        top as ordinary cells; free cells enclosed by lethal ones (after closing
        one-cell gaps) are the obstacle's interior and count as obstacle too.
        """
        lethal = obstacle_extent(np.asarray(lethal_mask_fn(self.cx, self.cy), dtype=bool), self.cx, self.cy,
                                 self.res)
        self.obstacle |= self.inside & lethal & self.pending()

    def mark_unreachable_around(self, x: float, y: float, radius: float) -> None:
        """The rover failed to get there: cells still unknown around it are route-unreachable."""
        self.route_unreachable |= self._disc(x, y, radius) & self.pending()

    def body_entered(self, pose, body: Body) -> int:
        """Account the body at pose: polygon cells it newly covers that are not validly
        scanned yet are recorded in body_unscanned. Returns how many such cells were new."""
        under = self.cells_under(pose, body)
        entered = under if self._under is None else under & ~self._under
        self._under = under
        bad = entered & self.inside & ~(self.motion_scanned & ~self.motion_hazard) & ~self.body_unscanned
        self.body_unscanned |= bad
        return int(bad.sum())

    def track_body(self, pose, body: Body) -> None:
        """Add the cells under the footprint at pose to the body's own track."""
        self.body_track |= self.cells_under(pose, body)

    def pending(self) -> np.ndarray:
        """Cells without valid evidence yet: unknown or only degraded (invalid) samples.

        A degraded scan is not coverage (AREA_SURVEY_AND_HAZARD_ROUTING rule 8): it
        is revisited like unknown ground and counts against completion.
        """
        return (self.state == UNKNOWN) | (self.state == DEGRADED_SCAN)

    def transit_cost_mask(self, value: int) -> np.ndarray:
        """Nav2 KeepoutFilter mask (OccupancyGrid values, row-major like the grid).

        value on polygon cells still waiting for valid evidence and reachable,
        -1 (no information: the costmap cell is left as it is) everywhere else.
        A transit then prefers scanned ground and ground outside the polygon over
        ground the detector has not verified yet (R13 acceptance 3); value < 100
        keeps that ground passable (lanes and probes must still reach it)."""
        cells = self.inside & self.pending() & ~self.unreachable
        return np.where(cells, int(value), -1).astype(np.int8)

    def turn_over_scanned(self, x: float, y: float, radius: float, scanned_by=None) -> bool:
        """An in-place turn at (x, y) sweeps no polygon cell that still lacks valid evidence
        (AREA_SURVEY_AND_HAZARD_ROUTING rule 3); unreachable (obstacle) cells do not count.

        scanned_by: optional ((x0, y0), (x1, y1), reach) detector track that will have
        scanned its cells before this turn (a probe's own track, for its origin).
        """
        swept = self._disc(x, y, radius) & self.pending() & ~self.unreachable
        if scanned_by is not None and swept.any():
            (x0, y0), (x1, y1), reach = scanned_by
            ab = np.array([x1 - x0, y1 - y0])
            denom = float(ab @ ab) or 1e-9
            f = np.clip(((self.cx - x0) * ab[0] + (self.cy - y0) * ab[1]) / denom, 0.0, 1.0)
            dx, dy = self.cx - (x0 + f * ab[0]), self.cy - (y0 + f * ab[1])
            swept &= dx * dx + dy * dy > reach * reach
        return not bool(swept.any())

    def holes(self) -> np.ndarray:
        """Reachable cells inside the polygon still without valid evidence (unknown or degraded)."""
        return self.inside & self.pending() & ~self.unreachable

    def areas(self) -> dict:
        cell = self.res * self.res
        inside = self.inside
        pending = inside & self.pending()
        keepout = inside & self.keepout
        obstacle = pending & self.obstacle & ~keepout
        inaccessible = pending & self.inaccessible & ~self.obstacle & ~keepout
        zone_blocked = pending & self.zone_blocked & ~self.obstacle & ~self.inaccessible & ~keepout
        route = pending & self.route_unreachable & ~self.obstacle & ~self.inaccessible & ~self.zone_blocked & ~keepout
        unreachable = keepout | obstacle | inaccessible | zone_blocked | route
        reachable = inside & ~unreachable
        count = lambda mask: float(np.count_nonzero(mask)) * cell  # noqa: E731
        return {
            "requested": polygon_area(self.poly),
            "reachable": count(reachable),
            "valid_scanned": count(reachable & (self.state == SCANNED_NO_INDICATION)),
            "degraded": count(reachable & (self.state == DEGRADED_SCAN)),
            "unknown": count(reachable & (self.state == UNKNOWN)),
            "unreachable": count(unreachable),
            "obstacle": count(obstacle),
            "inaccessible": count(inaccessible),
            "route_unreachable": count(route),
            "zone_blocked": count(zone_blocked),
            "keepout": count(keepout),
            "suspected": count(inside & (self.state == SUSPECTED_HAZARD)),
            "body_unscanned": count(inside & self.body_unscanned),
            "body_keepout": count(self.body_keepout),
        }

    def cells_under(self, pose, body: Body, x_max: float | None = None) -> np.ndarray:
        """Cells whose centre lies under the footprint at pose (same cell rule as the swath disc).

        x_max limits the footprint ahead of base_link (e.g. to the detector).
        """
        x, y, yaw = pose
        dx, dy = self.cx - x, self.cy - y
        c, s = math.cos(yaw), math.sin(yaw)
        u, v = c * dx + s * dy, -s * dx + c * dy
        front = body.front_m if x_max is None else min(body.front_m, x_max)
        return (u >= -body.rear_m) & (u <= front) & (np.abs(v) <= body.half_width_m)

    def on_grid(self, pose, body: Body) -> bool:
        """The whole footprint at pose lies on the grid."""
        x, y = pose[0], pose[1]
        margin = math.hypot(max(body.front_m, body.rear_m), body.half_width_m) + self.res
        return (self.x0 + margin <= x <= self.x0 + self.width * self.res - margin and
                self.y0 + margin <= y <= self.y0 + self.height * self.res - margin)

    def _on_scanned(self, cells: np.ndarray, pose, body: Body) -> bool:
        """All cells scanned and none with an indication; the footprint must stay on the grid."""
        return self.on_grid(pose, body) and bool(np.all(self.motion_scanned[cells] & ~self.motion_hazard[cells]))

    def scanned_behind(self, pose, body: Body) -> bool:
        """Ground under the footprint at pose, behind the detector, is scanned.

        A straight probe from pose scans everything ahead of the detector, so
        backing out to pose afterwards only needs this part already scanned:
        checked before a probe starts, never after the rover is committed.
        """
        return self._on_scanned(self.cells_under(pose, body, self.policy.detector_offset_m), pose, body)

    def _retrace_ok(self, approach_ground: bool = False) -> np.ndarray:
        """Cells a back-out or in-place turn may newly cover: validly scanned or the body's
        own track (approach_ground: also any cell outside the polygon), never a cell with
        an indication in the motion layer or inside a keep-out zone."""
        ok = self.motion_scanned | self.body_track
        if approach_ground:
            ok = ok | ~self.inside
        return ok & ~self.motion_hazard & ~np.isfinite(self.zone_since)

    def reverse_allowed(self, from_pose, to_pose, body: Body, step: float = 0.1,
                        approach_ground: bool = False) -> bool:
        """Backing straight from from_pose to to_pose only enters scanned ground or the body's own track.

        Cells the footprint newly covers on the way (not under it at from_pose)
        must hold a valid no-indication sample, or lie on the body's own track of
        this mission (retracing it puts the rover on no ground it has not already
        been on). Never a cell with an indication in the motion layer or inside a
        keep-out zone (AREA_SURVEY_AND_HAZARD_ROUTING rule 3); leaving the grid fails.
        approach_ground also lets it cross ground outside the polygon (the approach
        ground the rover transits anyway, ADR R13 dilim 2d), off the grid too (the
        grid is the polygon plus a pad; zones are checked by the caller in map
        coordinates): only for leaving a keep-out margin (ADR R14 Bölge Tepkisi,
        acceptance r14k1).
        """
        new = self._reverse_new_cells(from_pose, to_pose, body, step)
        if not approach_ground and not (self.on_grid(to_pose, body) and self.on_grid(from_pose, body)):
            return False
        return bool(np.all(self._retrace_ok(approach_ground)[new]))

    def _reverse_new_cells(self, from_pose, to_pose, body: Body, step: float = 0.1) -> np.ndarray:
        """Cells the footprint newly covers backing straight from from_pose to to_pose."""
        length = math.hypot(to_pose[0] - from_pose[0], to_pose[1] - from_pose[1])
        n = max(int(math.ceil(length / step)), 1)
        swept = np.zeros(self.state.shape, dtype=bool)
        for k in range(1, n + 1):
            f = k / n
            pose = (from_pose[0] + (to_pose[0] - from_pose[0]) * f,
                    from_pose[1] + (to_pose[1] - from_pose[1]) * f, from_pose[2])
            swept |= self.cells_under(pose, body)
        return swept & ~self.cells_under(from_pose, body)

    def retrace_allowed(self, here, poses, body: Body, lookahead: float = 0.4) -> float:
        """Longest prefix (m along poses) of a back-out along the body's own probe track that
        newly covers only ground a back-out may enter (_retrace_ok: validly scanned or own
        track, no indication, no keep-out; AREA_SURVEY_AND_HAZARD_ROUTING rule 3).

        poses: retrace_poses(), the first is here. Checked are the track poses with the
        heading the body had there and the reversing follower's own trajectory
        (reverse_pursuit: it does not take the track's heading at once). 0.0: none."""
        if len(poses) < 2 or not self.on_grid(here, body):
            return 0.0
        ok = self._retrace_ok()
        start = self.cells_under(here, body)

        def fits(pose) -> bool:
            return self.on_grid(pose, body) and bool(np.all(ok[self.cells_under(pose, body) & ~start]))

        along = [0.0]
        for a, b in zip(poses, poses[1:]):
            along.append(along[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        limit = along[-1]
        for k in range(1, len(poses)):
            if not fits(poses[k]):
                limit = along[k - 1]
                break
        xs = np.array([p[0] for p in poses])
        ys = np.array([p[1] for p in poses])
        last = None
        for pose in reverse_pursuit(poses, here, lookahead):
            if last is not None and math.hypot(pose[0] - last[0], pose[1] - last[1]) < 0.05:
                continue
            last = pose
            reached = along[int(np.argmin(np.hypot(xs - pose[0], ys - pose[1])))]
            if reached > limit:
                break
            if not fits(pose):
                # Stop short of where the follower would leave the allowed ground.
                limit = min(limit, max(reached - 0.1, 0.0))
                break
        return float(limit)

    def reverse_refusal(self, from_pose, to_pose, body: Body, step: float = 0.1) -> str:
        """Diagnosis only (log text): why reverse_allowed(from_pose, to_pose) refuses.

        Counts the newly covered cells by reason and gives the first blocking cell
        in the body frame at from_pose (u ahead, v left, metres). Never decides.
        """
        if not (self.on_grid(to_pose, body) and self.on_grid(from_pose, body)):
            return "footprint leaves the grid"
        new = self._reverse_new_cells(from_pose, to_pose, body, step)
        hazard = new & self.motion_hazard
        zone = new & np.isfinite(self.zone_since)
        unseen = new & ~(self.motion_scanned | self.body_track)
        blocked = hazard | zone | unseen
        if not blocked.any():
            return "no blocking cell"
        j, i = np.argwhere(blocked)[0]
        x, y, yaw = from_pose
        dx, dy = self.cx[j, i] - x, self.cy[j, i] - y
        u = math.cos(yaw) * dx + math.sin(yaw) * dy
        v = -math.sin(yaw) * dx + math.cos(yaw) * dy
        return (f"{int(blocked.sum())} of {int(new.sum())} new cell(s) blocked: neither scanned nor own track "
                f"{int(unseen.sum())}, indication {int(hazard.sum())}, keep-out {int(zone.sum())} "
                f"(inside polygon {int((blocked & self.inside).sum())}); first at ({self.cx[j, i]:.2f}, "
                f"{self.cy[j, i]:.2f}), body frame u {u:.2f} v {v:.2f} m")

    def spin_allowed(self, pose, yaw_to: float, body: Body, step_rad: float = 0.05) -> bool:
        """An in-place turn from pose to yaw_to (the shorter way) only sweeps cells a
        back-out may enter (rule 3: a pivot over ground not validly scanned stays disabled)."""
        if not self.on_grid(pose, body):
            return False
        x, y, yaw = pose
        delta = math.atan2(math.sin(yaw_to - yaw), math.cos(yaw_to - yaw))
        n = max(int(math.ceil(abs(delta) / step_rad)), 1)
        swept = np.zeros(self.state.shape, dtype=bool)
        for k in range(1, n + 1):
            swept |= self.cells_under((x, y, yaw + delta * k / n), body)
        new = swept & ~self.cells_under(pose, body)
        return bool(np.all(self._retrace_ok()[new]))

    def progress(self) -> float:
        a = self.areas()
        done = a["valid_scanned"] + a["suspected"]
        return round(min(100.0, 100.0 * done / a["reachable"]), 1) if a["reachable"] > 0 else 0.0

    def suspected_clusters(self) -> int:
        """4-connected groups of suspected cells."""
        seen = np.zeros(self.state.shape, dtype=bool)
        mask = self.state == SUSPECTED_HAZARD
        clusters = 0
        for iy, ix in zip(*np.nonzero(mask)):
            if seen[iy, ix]:
                continue
            clusters += 1
            stack = [(iy, ix)]
            while stack:
                y, x = stack.pop()
                if 0 <= y < self.height and 0 <= x < self.width and mask[y, x] and not seen[y, x]:
                    seen[y, x] = True
                    stack.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
        return clusters

    def cells_for_message(self) -> list[int]:
        """Row-major cell values; cells outside the polygon stay UNKNOWN."""
        return [int(v) for v in self.state.reshape(-1)]


@dataclass(frozen=True)
class Sample:
    quality: float
    health_ok: bool
    age_s: float
    speed_mps: float
    height_m: float | None
    pose_ok: bool
    signal: float
    localization_ok: bool = True  # R12: the last accepted map correction is recent enough


LOCALIZATION_NOT_CURRENT = "localization not current"


def sample_validity(sample: Sample, policy: Policy) -> tuple[bool, str]:
    """(valid, reason). Every check must pass for no-indication evidence."""
    if not sample.health_ok:
        return False, "detector health not OK"
    if sample.quality < policy.min_quality:
        return False, "signal quality below policy"
    if not sample.localization_ok:
        return False, LOCALIZATION_NOT_CURRENT
    if not sample.pose_ok:
        return False, "no detector pose in map"
    if not 0.0 <= sample.age_s <= policy.max_reading_age_s:
        return False, "stale reading"
    if sample.speed_mps > policy.max_speed_mps:
        return False, "too fast for valid sampling"
    lo, hi = policy.height_range_m
    if sample.height_m is None or not lo <= sample.height_m <= hi:
        return False, "detector height outside policy"
    return True, "valid"


def completion(areas: dict, max_unknown_fraction: float) -> tuple[str, str]:
    """(phase, completion_code). completed = every reachable cell validly scanned under the
    policy: obstacle and inaccessible cells are reported; route-unreachable ones and ground
    reachable only through a keep-out zone (rule 7) make it partial; unknown plus degraded
    (invalid evidence) must stay within the share."""
    open_area = areas["unknown"] + areas["degraded"]
    open_share = open_area / areas["reachable"] if areas["reachable"] > 0 else 1.0
    blocked = areas["route_unreachable"] + areas.get("zone_blocked", 0.0)
    if blocked == 0 and open_share <= max_unknown_fraction:
        return "completed", CODE_ALL_REACHABLE
    return "partial", CODE_PARTIAL


# ---------- hole pass (BA*-style return to uncovered ground) ----------

class Probe(NamedTuple):
    """Hole-pass manoeuvre, all straight along approach yaw.

    Nav2 to approach (turn-free), drive straight run_in_m (the detector scans the
    ground the body will back over) to the probe origin (turn-free), on for
    length_m, then back out length_m to the origin. Reversing therefore only
    enters ground scanned seconds before (AREA_SURVEY_AND_HAZARD_ROUTING rule 3).
    """

    approach: tuple
    run_in_m: float
    length_m: float
    targets: tuple  # (iy, ix) hole cells the detector track is planned to cover

    @property
    def origin(self) -> tuple:
        x, y, yaw = self.approach
        return (x + math.cos(yaw) * self.run_in_m, y + math.sin(yaw) * self.run_in_m, yaw)


def run_in_for(policy: Policy, body: Body, step: float = 0.1) -> float:
    """Straight run that puts the ground under the footprint behind the detector into the scan."""
    return body.rear_m + policy.detector_offset_m + step


def plan_probes(grid: EvidenceGrid, policy: Policy, body: Body, lethal_fn, start_xy,
                skip_budget_cells: int = 0, step: float = 0.1,
                terrain_fn=None) -> tuple[list[Probe], np.ndarray, np.ndarray]:
    """Probes that bring the detector over every reachable unknown cell.

    For the hole cell h nearest the cursor, every approach heading
    (policy.probe_headings) defines a line through h. Along it the probe tip is
    pushed as deep into the hole as the footprint + clearance allows; the probe
    origin (at most probe_max_m back) and the approach pose (a further run-in
    back) must leave room to turn in place, the whole straight track must keep
    the footprint off lethal cells and stay on the grid, and the detector track
    must pass over h. Among all such candidates the one covering the most hole
    cells wins (then the nearest). A hole cell without any candidate is
    returned as inaccessible. Order: estimated transit time (order_probes).

    terrain_fn: lethal terrain only (lethal_fn without the suspected-hazard
    keep-out zones). An inaccessible hole cell that a probe could reach if the
    zones were not there is returned in zone_blocked instead: ground reachable
    only through a zone is not entered and makes the survey partial
    (AREA_SURVEY_AND_HAZARD_ROUTING rule 7), unlike ground no footprint-clear
    pose reaches at all. Returns (probes, inaccessible, zone_blocked).

    skip_budget_cells: the probes covering the fewest cells are dropped while
    the cells they would have covered stay within this budget (they remain
    reported as unknown; the caller keeps the budget inside the completion
    policy's unknown share).
    """
    holes = grid.holes()
    inaccessible = np.zeros(holes.shape, dtype=bool)
    zone_blocked = np.zeros(holes.shape, dtype=bool)
    hy, hx = np.nonzero(holes)
    if hy.size == 0:
        return [], inaccessible, zone_blocked
    hole_xy = np.column_stack([grid.cx[hy, hx], grid.cy[hy, hx]])
    remaining = np.ones(hy.size, dtype=bool)
    off = policy.detector_offset_m
    reach = policy.swath_m / 2.0 - policy.cell_m / 2.0  # the whole cell lies inside the swath disc
    run_in = run_in_for(policy, body, step)
    clear_pts = footprint_shape_points(body, policy.obstacle_clearance_m + step, step)
    turn_pts = disc_local_points(turn_radius_for(policy, body, step), step)
    span = policy.probe_max_m + run_in + 1.0
    s_axis = np.arange(-span, policy.probe_max_m + 1.0 + step / 2, step)  # detector position along the line
    zero = int(np.argmin(np.abs(s_axis)))
    headings = [2.0 * math.pi * k / policy.probe_headings for k in range(policy.probe_headings)]
    n_run = int(round(run_in / step))
    n_probe_max = int(round(policy.probe_max_m / step))
    n_probe_min = max(int(round(policy.min_segment_m / step)), 1)
    k_reach = int(math.floor(reach / step + 1e-9))

    def along(points_local: np.ndarray, h_xy, u, fn) -> np.ndarray:
        """fn (lethal) hit per s for a local point set placed at base(s) = h + (s - off) u, heading u."""
        theta = math.atan2(u[1], u[0])
        c, sn = math.cos(theta), math.sin(theta)
        bx = h_xy[0] + (s_axis - off) * u[0]
        by = h_xy[1] + (s_axis - off) * u[1]
        wx = bx[:, None] + c * points_local[None, :, 0] - sn * points_local[None, :, 1]
        wy = by[:, None] + sn * points_local[None, :, 0] + c * points_local[None, :, 1]
        return np.asarray(fn(wx, wy), dtype=bool).any(axis=1)

    def covered(a, b) -> np.ndarray:
        """Remaining hole cells within reach of the detector segment a -> b."""
        ab = np.subtract(b, a)
        denom = float(ab @ ab) or 1e-9
        f = np.clip(((hole_xy - a) @ ab) / denom, 0.0, 1.0)
        d = hole_xy - (np.asarray(a) + f[:, None] * ab)
        return remaining & (np.einsum("ij,ij->i", d, d) <= reach * reach)

    def candidates(h, fn=lethal_fn):
        """Best probe for hole cell h with fn as the lethal map: (score, approach pose, length, mask) or None."""
        best = None
        for theta in headings:
            u = np.array([math.cos(theta), math.sin(theta)])
            clear = ~along(clear_pts, hole_xy[h], u, fn)
            # The detector may stop up to `reach` short of h (it still covers it).
            near = [k for k in range(zero, max(zero - k_reach, 0) - 1, -1) if clear[k]]
            if not near:
                continue
            # Contiguous clear run around there; the tip goes as deep as it allows.
            lo = hi = near[0]
            while lo > 0 and clear[lo - 1]:
                lo -= 1
            while hi < len(s_axis) - 1 and clear[hi + 1]:
                hi += 1
            turn = ~along(turn_pts, hole_xy[h], u, fn)
            for tip in range(hi, near[0] - 1, -1):
                found = None
                for n_probe in range(min(n_probe_max, tip - lo - n_run), n_probe_min - 1, -1):
                    origin, approach = tip - n_probe, tip - n_probe - n_run
                    if approach < lo or origin > zero + k_reach:
                        continue
                    if not (turn[origin] and turn[approach]):
                        continue
                    a_xy = hole_xy[h] + (s_axis[approach] - off) * u
                    pose = (float(a_xy[0]), float(a_xy[1]), theta)
                    # Turns at the approach (now) and at the origin (after backing out,
                    # once this probe's track is scanned) only over validly scanned ground.
                    o_xy = hole_xy[h] + (s_axis[origin] - off) * u
                    track = (tuple(hole_xy[h] + s_axis[approach] * u), tuple(hole_xy[h] + s_axis[tip] * u), reach)
                    if not (grid.turn_over_scanned(a_xy[0], a_xy[1], body.turn_radius_m)
                            and grid.turn_over_scanned(o_xy[0], o_xy[1], body.turn_radius_m, scanned_by=track)):
                        continue
                    if grid.on_grid(pose, body):
                        found = (origin, approach, a_xy, pose)
                        break
                if found is None:
                    continue
                origin, approach, a_xy, pose = found
                mask = covered(hole_xy[h] + s_axis[approach] * u, hole_xy[h] + s_axis[tip] * u)
                if not mask[h]:
                    continue
                score = (int(mask.sum()), -float(np.sum((a_xy - cursor) ** 2)))
                if best is None or score > best[0]:
                    best = (score, pose, (tip - origin) * step, mask)
                break  # deepest feasible tip for this heading
        return best

    probes: list[Probe] = []
    cursor = np.asarray(start_xy, dtype=float)
    seeds = 4  # nearest hole cells tried per step; the probe covering most of them wins
    while remaining.any():
        idx = np.nonzero(remaining)[0]
        order = idx[np.argsort(np.sum((hole_xy[idx] - cursor) ** 2, axis=1))]
        best = None
        for h in order[:seeds]:
            found = candidates(h)
            if found is None:
                inaccessible[hy[h], hx[h]] = True
                remaining[h] = False
            elif best is None or found[0] > best[0]:
                best = found
        if best is None:
            continue
        _, approach_pose, length, mask = best
        probes.append(Probe(approach_pose, run_in, float(length), tuple(zip(hy[mask].tolist(), hx[mask].tolist()))))
        remaining &= ~mask
        cursor = np.asarray(probes[-1].origin[:2])  # the rover ends a probe at its origin
    if skip_budget_cells > 0:
        dropped, spent = set(), 0
        for k in sorted(range(len(probes)), key=lambda k: len(probes[k].targets)):
            if spent + len(probes[k].targets) > skip_budget_cells:
                break
            spent += len(probes[k].targets)
            dropped.add(k)
        probes = [probe for k, probe in enumerate(probes) if k not in dropped]
    if terrain_fn is not None:
        for h in np.nonzero(inaccessible[hy, hx])[0]:
            remaining[h] = True  # candidates() only scores remaining cells
            if candidates(h, terrain_fn) is not None:
                inaccessible[hy[h], hx[h]] = False
                zone_blocked[hy[h], hx[h]] = True
            remaining[h] = False
    return order_probes(probes, start_xy), inaccessible, zone_blocked


# Transit time model for ordering probes (simulation Nav2: RPP desired 0.4 m/s, slowed near
# obstacles; rotate_to_heading 0.6 rad/s). Only the order depends on it, never coverage.
TRANSIT_SPEED_MPS = 0.3
TURN_RATE_RPS = 0.6


def _wrap(a):
    return (np.asarray(a) + np.pi) % (2.0 * np.pi) - np.pi


def _transit_s(from_xy, from_yaw, to_xy, to_yaw) -> np.ndarray:
    """Turn to face the goal, drive there, turn to its heading (broadcasts over arrays)."""
    dx, dy = to_xy[..., 0] - from_xy[..., 0], to_xy[..., 1] - from_xy[..., 1]
    dist = np.hypot(dx, dy)
    bearing = np.arctan2(dy, dx)
    turns = np.where(dist > 0.3, np.abs(_wrap(bearing - from_yaw)) + np.abs(_wrap(to_yaw - bearing)),
                     np.abs(_wrap(to_yaw - from_yaw)))
    return dist / TRANSIT_SPEED_MPS + turns / TURN_RATE_RPS


def probe_route_s(probes, start_xy) -> float:
    """Estimated transit time: start -> each approach, each probe ending at its origin with its heading."""
    if not probes:
        return 0.0
    approach = np.array([p.approach for p in probes], dtype=float)
    origin = np.array([p.origin for p in probes], dtype=float)
    first = np.hypot(*(approach[0, :2] - np.asarray(start_xy[:2], dtype=float))) / TRANSIT_SPEED_MPS
    hops = _transit_s(origin[:-1, :2], origin[:-1, 2], approach[1:, :2], approach[1:, 2])
    return float(first + hops.sum())


def order_probes(probes, start_xy, passes: int = 4) -> list:
    """Shorter driving order for a fixed probe set: quickest next approach first,
    then segment reversals (2-opt) while they shorten probe_route_s.

    Coverage does not depend on the order (each probe's turns are checked against
    ground scanned before the pass and its own track), only the transit does: the
    greedy cell order alone sent the rover across the area and back between probes
    and Nav2 turned it around twice for a 1.7 m hop (EXP_SURVEY_003 R14 regression
    zr3, big box: 19 probes, 100-150 s each).
    """
    n = len(probes)
    if n < 2:
        return list(probes)
    approach = np.array([p.approach for p in probes], dtype=float)
    origin = np.array([p.origin for p in probes], dtype=float)
    first = np.hypot(*(approach[:, :2] - np.asarray(start_xy[:2], dtype=float)).T) / TRANSIT_SPEED_MPS
    hop = _transit_s(origin[:, None, :2], origin[:, None, 2], approach[None, :, :2], approach[None, :, 2])

    def cost(order: np.ndarray) -> float:
        return float(first[order[0]] + hop[order[:-1], order[1:]].sum())

    left = list(range(n))
    order = [min(left, key=lambda k: first[k])]
    left.remove(order[0])
    while left:
        k = min(left, key=lambda c: hop[order[-1], c])
        order.append(k)
        left.remove(k)
    order = np.array(order)
    best = cost(order)
    for _ in range(passes):
        improved = False
        for i in range(n - 1):
            for j in range(i + 1, n):
                trial = order.copy()
                trial[i:j + 1] = trial[i:j + 1][::-1]
                length = cost(trial)
                if length < best - 1e-6:
                    order, best, improved = trial, length, True
        if not improved:
            break
    return [probes[k] for k in order]
