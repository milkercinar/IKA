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
        )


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


def plan_lanes(poly, policy: Policy, start_xy) -> list[tuple[tuple[float, float, float], tuple[float, float, float]]]:
    """Boustrophedon lanes as (start pose, end pose) of base_link, (x, y, yaw) in map.

    The fewest lanes whose spacing is at most swath x (1 - overlap), spread
    evenly so the first and last lie half a spacing inside the boundary: the
    swath reaches both edges. base_link targets are shifted back by the
    detector offset so the detector, not the body, reaches each lane's edge.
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
        yaw = theta if forward else theta + math.pi
        yaw = math.atan2(math.sin(yaw), math.cos(yaw))
        to_map = lambda u: (c * u - s * v, s * u + c * v)  # noqa: E731
        out.append(((*to_map(u0), yaw), (*to_map(u1), yaw)))
        forward = not forward
    return out


# ---------- evidence grid ----------

class EvidenceGrid:
    """Survey evidence over the polygon's bounding box (map frame, row-major [iy, ix])."""

    def __init__(self, poly, policy: Policy):
        self.poly = list(poly)
        self.policy = policy
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        self.res = policy.cell_m
        self.x0, self.y0 = min(xs), min(ys)
        self.width = max(int(math.ceil((max(xs) - self.x0) / self.res)), 1)
        self.height = max(int(math.ceil((max(ys) - self.y0) / self.res)), 1)
        cx = self.x0 + (np.arange(self.width) + 0.5) * self.res
        cy = self.y0 + (np.arange(self.height) + 0.5) * self.res
        self.cx, self.cy = np.meshgrid(cx, cy)
        self.inside = points_in_polygon(self.cx, self.cy, self.poly)
        self.state = np.full((self.height, self.width), UNKNOWN, dtype=np.int8)
        self.unreachable = np.zeros((self.height, self.width), dtype=bool)

    def _disc(self, x: float, y: float, radius: float) -> np.ndarray:
        return self.inside & ((self.cx - x) ** 2 + (self.cy - y) ** 2 <= radius ** 2)

    def add_sample(self, x: float, y: float, valid: bool, indication: bool) -> None:
        """One detector sample at map (x, y), swath disc of radius swath/2."""
        cells = self._disc(x, y, self.policy.swath_m / 2.0)
        if not valid:
            # Never downgrades evidence that a valid sample produced.
            self.state[cells & (self.state == UNKNOWN)] = DEGRADED_SCAN
        elif indication:
            self.state[cells] = SUSPECTED_HAZARD
        else:
            upgradable = cells & ((self.state == UNKNOWN) | (self.state == DEGRADED_SCAN))
            self.state[upgradable] = SCANNED_NO_INDICATION

    def set_unreachable_from(self, lethal_mask_fn) -> None:
        """lethal_mask_fn(cx, cy) -> bool array: obstacle/too steep in traversability."""
        self.unreachable |= self.inside & lethal_mask_fn(self.cx, self.cy) & (self.state == UNKNOWN)

    def mark_unreachable_around(self, x: float, y: float, radius: float) -> None:
        """A Nav2 goal there failed: cells still unknown around it are not reachable now."""
        self.unreachable |= self._disc(x, y, radius) & (self.state == UNKNOWN)

    def areas(self) -> dict:
        cell = self.res * self.res
        inside = self.inside
        unreachable = inside & self.unreachable & (self.state == UNKNOWN)
        reachable = inside & ~unreachable
        count = lambda mask: float(np.count_nonzero(mask)) * cell  # noqa: E731
        return {
            "requested": polygon_area(self.poly),
            "reachable": count(reachable),
            "valid_scanned": count(reachable & (self.state == SCANNED_NO_INDICATION)),
            "degraded": count(reachable & (self.state == DEGRADED_SCAN)),
            "unknown": count(reachable & (self.state == UNKNOWN)),
            "unreachable": count(unreachable),
            "suspected": count(inside & (self.state == SUSPECTED_HAZARD)),
        }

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


def sample_validity(sample: Sample, policy: Policy) -> tuple[bool, str]:
    """(valid, reason). Every check must pass for no-indication evidence."""
    if not sample.health_ok:
        return False, "detector health not OK"
    if sample.quality < policy.min_quality:
        return False, "signal quality below policy"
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
