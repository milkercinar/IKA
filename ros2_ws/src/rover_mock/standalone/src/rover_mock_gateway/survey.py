"""Fake area survey: grid, lawnmower route and deterministic scenarios.

Pure Python, no MQTT. FakeRover (fake_rover.py) asks a SurveyRun where to drive
next and what to publish; this file only does the bookkeeping.

All numbers below are fake simulation values, not detector measurements.
Wording rule: a cell with no indication is `scanned_no_indication`, never "safe".
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

CELL_M = 0.5                 # grid cell edge (m)
LANE_SPACING_M = 2.0         # largest distance between lawnmower lanes (m)
SWATH_HALF_M = 1.0           # cells this close to the rover count as scanned
DETECT_RADIUS_M = 2.5        # fake detector notices a target this close
OBSERVE_PERIOD_S = 1.0       # at most one observation per second
KEEP_OUT_BASE_M = 1.0        # keep-out radius before adding uncertainty
DETOUR_FACTOR = 1.2          # detour box is a little wider than the keep-out
MAX_AREA_M2 = 2500.0         # Fake Rover limit, keeps the grid small
EXIT_MARGIN_M = 0.05         # route points pushed this far outside a keep-out
MAX_UNKNOWN_FRACTION = 0.02  # same share Gazebo allows before calling it partial

SCENARIOS = ("no_indication", "repeated_anomaly", "unreachable_island",
             "noisy_duplicate", "degraded_detector", "localization_loss")

# GS-FAKE-SCENARIOS-002 (GROUND_SURVEY_UI.md "Fake Rover Scenarios"); fake values only.
GHOST_DROP_S = 6.0           # noisy_duplicate: a one-off reading leaves the list after this long
DEGRADED_BAND = (0.4, 0.6)   # degraded_detector: share of the field width where the detector is degraded
LOC_LOSS_AT = 40.0           # localization_loss: progress % where localization is lost
LOC_LOSS_S = 15.0            # localization_loss: seconds held in place until relocalized

# Fake-rover-local codes (like the ones in fake_rover.py).
ERR_BAD_POLYGON = "INVALID_SURVEY_POLYGON"
ERR_AREA_LIMIT = "SURVEY_AREA_OUT_OF_FAKE_LIMITS"
CODE_ALL_REACHABLE = "ALL_REACHABLE_CELLS_VISITED"
CODE_PARTIAL = "PARTIAL_UNSCANNED_OR_UNREACHABLE"   # same code as Gazebo

UNKNOWN, SCANNED, UNREACHABLE = "unknown", "scanned_no_indication", "unreachable"
DEGRADED = "degraded"   # driven over while the detector was degraded: not valid evidence, rescan needed
KEEP_OUT = "keep_out"   # inside a suspected-hazard keep-out: not entered, reported as unreachable


# ---------- geometry ----------

def polygon_area(poly: list[tuple[float, float]]) -> float:
    """Shoelace formula: area of a simple polygon in m²."""
    total = 0.0
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        total += x1 * y2 - x2 * y1
    return abs(total) / 2.0


def point_in_polygon(x: float, y: float, poly: list[tuple[float, float]]) -> bool:
    """Ray casting: count how many edges a ray to the right crosses."""
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y):
            x_cross = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < x_cross:
                inside = not inside
    return inside


def _segments_cross(a, b, c, d) -> bool:
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0


def is_simple(poly: list[tuple[float, float]]) -> bool:
    """True if no two non-neighbouring edges cross (no bow-tie shapes)."""
    edges = list(zip(poly, poly[1:] + poly[:1]))
    n = len(edges)
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue  # first and last edge share a corner
            if _segments_cross(*edges[i], *edges[j]):
                return False
    return True


def _dist_point_segment(p, a, b) -> float:
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / length2))
    return math.hypot(p[0] - (ax + t * dx), p[1] - (ay + t * dy))


def validate_boundary(poly: list[tuple[float, float]]) -> tuple[str, str] | None:
    """Return (error_code, detail) if the Fake Rover cannot survey this polygon."""
    if not is_simple(poly):
        return ERR_BAD_POLYGON, "Survey polygon edges cross each other"
    area = polygon_area(poly)
    if area < 4 * CELL_M * CELL_M or area > MAX_AREA_M2:
        return ERR_AREA_LIMIT, f"Fake Rover surveys 1-{MAX_AREA_M2:.0f} m2 (got {area:.1f} m2)"
    return None


# ---------- one survey mission ----------

@dataclass
class Anomaly:
    anomaly_id: str
    true_x: float          # hidden synthetic target (the rover does not know it)
    true_y: float
    est_x: float = 0.0     # rover's averaged estimate
    est_y: float = 0.0
    observation_count: int = 0
    keep_out_m: float = 0.0  # 0 until the first observation
    zone_x: float = 0.0      # keep-out centre, fixed at the first estimate
    zone_y: float = 0.0
    transient: bool = False  # noisy_duplicate: a one-off noise reading (never seen again)
    seen_at: float = 0.0     # sim time of the last observation
    dropped: bool = False    # left the rover's list (not re-observed); the GS keeps it as "dropped"

    @property
    def listed(self) -> bool:
        return self.observation_count > 0 and not self.dropped

    def as_message(self) -> dict:
        uncertainty = round(0.6 / math.sqrt(self.observation_count), 2)
        return {
            "anomaly_id": self.anomaly_id,
            "position": {"x_m": round(self.est_x, 2), "y_m": round(self.est_y, 2), "z_m": 0.0},
            "position_uncertainty_m": uncertainty,
            "confidence": round(min(0.95, 0.4 + 0.15 * self.observation_count), 2),
            "detector_id": "fake-ground-detector",
            "observation_count": self.observation_count,
            "classification": "suspected_hazard",
            "evidence_source": "fake-rover-synthetic",
        }


class SurveyRun:
    def __init__(self, boundary: list[tuple[float, float]], scenario: str, seed: int,
                 start: tuple[float, float]):
        self.boundary = boundary
        self.scenario = scenario
        self.rng = random.Random(seed)   # same seed -> same mission every time
        self.requested_m2 = polygon_area(boundary)
        self.route_revision = 0
        self.route: list[tuple[float, float]] = []
        self.anomalies: list[Anomaly] = []
        self.last_observe_t = -math.inf
        self.sim_time = 0.0
        self.lost_until: float | None = None   # localization_loss: sim time when relocalized
        self.loss_done = False

        # 1) Cover the polygon with a grid of cells, all `unknown` at first.
        xs = [p[0] for p in boundary]
        ys = [p[1] for p in boundary]
        self.x0, self.y0 = min(xs), min(ys)
        cols = math.ceil((max(xs) - self.x0) / CELL_M)
        rows = math.ceil((max(ys) - self.y0) / CELL_M)
        self.extent_y = max(ys) - self.y0
        self.cells: dict[tuple[int, int], str] = {}
        for i in range(cols):
            for j in range(rows):
                cx, cy = self.center(i, j)
                if point_in_polygon(cx, cy, boundary):
                    self.cells[(i, j)] = UNKNOWN
        self.width, self.height = cols * CELL_M, rows * CELL_M

        # 2) Scenario setup (the rover "learns" this while mapping the boundary).
        if scenario == "unreachable_island":
            fx, fy = self.rng.uniform(0.55, 0.7), self.rng.uniform(0.55, 0.7)
            for (i, j) in self.cells:
                cx, cy = self.center(i, j)
                if cx > self.x0 + fx * self.width and cy > self.y0 + fy * self.height:
                    self.cells[(i, j)] = UNREACHABLE
        if scenario in ("repeated_anomaly", "noisy_duplicate"):
            # Hidden target near the middle of the field, moved a little by the seed.
            centers = [self.center(i, j) for (i, j) in self.cells]
            tx = sum(c[0] for c in centers) / len(centers) + self.rng.uniform(-1.5, 1.5)
            ty = sum(c[1] for c in centers) / len(centers) + self.rng.uniform(-1.0, 1.0)
            self.anomalies.append(Anomaly("anomaly-0001", tx, ty))
        if scenario == "noisy_duplicate":
            # A noise reading near the start corner: reported once, never confirmed.
            gx = self.x0 + self.width * self.rng.uniform(0.15, 0.25)
            gy = self.y0 + min(self.height * 0.25, LANE_SPACING_M * 0.5)
            self.anomalies.append(Anomaly("anomaly-0002", gx, gy, transient=True))

        self.route = self.plan_lanes(start)
        self.route_revision = 1

    def center(self, i: int, j: int) -> tuple[float, float]:
        return self.x0 + (i + 0.5) * CELL_M, self.y0 + (j + 0.5) * CELL_M

    # ---------- planning ----------

    def plan_lanes(self, start: tuple[float, float]) -> list[tuple[float, float]]:
        """Lawnmower route: horizontal lanes, every other lane reversed.

        Lanes are spread evenly so the swaths reach the top and bottom edge
        (spacing at most LANE_SPACING_M). Each lane runs as wide as the cells it
        can scan, so slanted edges are covered too.
        """
        route = [start]
        lanes = max(1, math.ceil(self.extent_y / LANE_SPACING_M - 1e-9))
        spacing = self.extent_y / lanes
        left_to_right = True
        for k in range(lanes):
            lane_y = self.y0 + (k + 0.5) * spacing
            band = [self.center(i, j)[0] for (i, j), s in self.cells.items()
                    if s != UNREACHABLE and abs(self.center(i, j)[1] - lane_y) <= SWATH_HALF_M]
            if band:
                a, b = (min(band), max(band)) if left_to_right else (max(band), min(band))
                route += [(a, lane_y), (b, lane_y)]
                left_to_right = not left_to_right
        return route

    def replan_around(self, anomaly: Anomaly, here: tuple[float, float]) -> None:
        """Keep the route out of the keep-out and drive a box around it.

        Waypoints inside the keep-out are moved to its edge (not deleted, so the
        lanes around it are still driven). If the rover itself is inside, it
        first leaves the zone straight away from the centre.
        """
        c = (anomaly.zone_x, anomaly.zone_y)
        r = anomaly.keep_out_m * DETOUR_FACTOR

        def push_out(p):
            d = math.dist(p, c)
            if d > anomaly.keep_out_m:
                return p
            ux, uy = ((p[0] - c[0]) / d, (p[1] - c[1]) / d) if d > 1e-6 else (1.0, 0.0)
            return (c[0] + ux * (r + EXIT_MARGIN_M), c[1] + uy * (r + EXIT_MARGIN_M))

        start = push_out(here)
        new_route = [here] if start == here else [here, start]
        points = [start] + [push_out(p) for p in self.route]
        for a, b in zip(points, points[1:]):
            if _dist_point_segment(c, a, b) < r:
                length = math.dist(a, b) or 1.0
                ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
                nx, ny = -uy, ux
                if (c[0] - a[0]) * nx + (c[1] - a[1]) * ny > 0:
                    nx, ny = -nx, -ny   # go round on the side away from the target
                t = (c[0] - a[0]) * ux + (c[1] - a[1]) * uy   # target's spot along a->b
                if t - r > 0:   # stay on the lane until just before the box
                    new_route.append((a[0] + ux * (t - r), a[1] + uy * (t - r)))
                new_route.append((c[0] - ux * r + nx * r, c[1] - uy * r + ny * r))
                new_route.append((c[0] + ux * r + nx * r, c[1] + uy * r + ny * r))
                if t + r < length:   # come back to the lane right after the box
                    new_route.append((a[0] + ux * (t + r), a[1] + uy * (t + r)))
            new_route.append(b)
        self.route = new_route
        self.route_revision += 1

    # ---------- called by FakeRover every tick ----------

    def next_waypoint(self) -> tuple[float, float] | None:
        return self.route[0] if self.route else None

    def reached_waypoint(self) -> None:
        self.route.pop(0)

    def detector_degraded(self, x: float) -> bool:
        """degraded_detector: the detector reports degraded health inside a band of the field."""
        if self.scenario != "degraded_detector":
            return False
        lo, hi = DEGRADED_BAND
        return self.x0 + lo * self.width <= x <= self.x0 + hi * self.width

    def localization_lost(self) -> bool:
        return self.lost_until is not None and self.sim_time < self.lost_until

    def check_localization(self, dt: float) -> str | None:
        """localization_loss: 'lost' once at LOC_LOSS_AT %, 'back' after LOC_LOSS_S; else None.
        While lost the rover holds position and scans nothing (FakeRover.step_survey)."""
        if self.scenario != "localization_loss":
            return None
        if self.lost_until is None and not self.loss_done and self.progress() >= LOC_LOSS_AT:
            self.lost_until = self.sim_time + LOC_LOSS_S
            return "lost"
        if self.lost_until is not None:
            self.sim_time += dt
            if self.sim_time >= self.lost_until:
                self.lost_until, self.loss_done = None, True
                return "back"
        return None

    def drop_stale(self) -> bool:
        """noisy_duplicate: a one-off reading not seen again for GHOST_DROP_S leaves the list.
        True when the list changed (FakeRover then republishes it)."""
        changed = False
        for a in self.anomalies:
            if a.transient and a.listed and self.sim_time - a.seen_at >= GHOST_DROP_S:
                a.dropped = changed = True
        return changed

    def update(self, x: float, y: float, dt: float) -> Anomaly | None:
        """Mark cells under the detector; return an anomaly if it was (re)observed."""
        self.sim_time += dt
        mark = DEGRADED if self.detector_degraded(x) else SCANNED
        ci, cj = int((x - self.x0) / CELL_M), int((y - self.y0) / CELL_M)
        reach = math.ceil(SWATH_HALF_M / CELL_M)
        for i in range(ci - reach, ci + reach + 1):
            for j in range(cj - reach, cj + reach + 1):
                if self.cells.get((i, j)) == UNKNOWN and \
                        math.dist(self.center(i, j), (x, y)) <= SWATH_HALF_M:
                    self.cells[(i, j)] = mark

        for anomaly in self.anomalies:
            if anomaly.transient and anomaly.observation_count:
                continue  # noise: never seen a second time
            near = math.dist((anomaly.true_x, anomaly.true_y), (x, y)) <= DETECT_RADIUS_M
            if near and self.sim_time - self.last_observe_t >= OBSERVE_PERIOD_S:
                self.last_observe_t = self.sim_time
                return self.observe(anomaly, (x, y))
        return None

    def observe(self, anomaly: Anomaly, here: tuple[float, float]) -> Anomaly:
        first = anomaly.observation_count == 0
        noisy_x = anomaly.true_x + self.rng.gauss(0.0, 0.3)
        noisy_y = anomaly.true_y + self.rng.gauss(0.0, 0.3)
        n = anomaly.observation_count
        anomaly.est_x = (anomaly.est_x * n + noisy_x) / (n + 1)   # running average
        anomaly.est_y = (anomaly.est_y * n + noisy_y) / (n + 1)
        anomaly.observation_count = n + 1
        anomaly.seen_at = self.sim_time
        if first and anomaly.transient:
            return anomaly   # one weak reading: listed, but no keep-out / replan for it
        if first:
            anomaly.zone_x, anomaly.zone_y = anomaly.est_x, anomaly.est_y
            anomaly.keep_out_m = KEEP_OUT_BASE_M + anomaly.as_message()["position_uncertainty_m"]
            for key in self.cells:
                if math.dist(self.center(*key), (anomaly.zone_x, anomaly.zone_y)) <= anomaly.keep_out_m:
                    self.cells[key] = KEEP_OUT
            self.replan_around(anomaly, here)
        return anomaly

    # ---------- reporting ----------

    def areas(self) -> dict:
        cell_area = CELL_M * CELL_M
        count = {UNKNOWN: 0, SCANNED: 0, UNREACHABLE: 0, KEEP_OUT: 0, DEGRADED: 0}
        for state in self.cells.values():
            count[state] += 1
        count[UNREACHABLE] += count[KEEP_OUT]   # keep-out ground is reported as unreachable
        grid_m2 = len(self.cells) * cell_area
        scale = self.requested_m2 / grid_m2 if grid_m2 else 0.0   # grid area -> polygon area
        unreachable = count[UNREACHABLE] * cell_area * scale
        scanned = count[SCANNED] * cell_area * scale
        degraded = count[DEGRADED] * cell_area * scale
        return {   # max(0.0, ...) keeps rounding noise from showing as -0.0
            "requested": round(self.requested_m2, 1),
            "reachable": max(0.0, round(self.requested_m2 - unreachable, 1)),
            "valid_scanned": round(scanned, 1),
            "degraded": round(degraded, 1),
            "unknown": max(0.0, round(self.requested_m2 - unreachable - scanned - degraded, 1)),
            "unreachable": round(unreachable, 1),
        }

    def progress(self) -> float:
        a = self.areas()
        covered = a["valid_scanned"] + a["degraded"]   # driven over; degraded still needs a rescan
        return 0.0 if a["reachable"] <= 0 else min(100.0, 100.0 * covered / a["reachable"])

    def finish_phase(self) -> tuple[str, str, str]:
        """(phase, completion_code, detail) when the route is used up.

        Same rule as Gazebo (rover_survey coverage.completion): `completed` only
        if no subarea was unreachable and unscanned reachable ground is at most
        MAX_UNKNOWN_FRACTION of the reachable area. The keep-out itself does not
        make it partial, but ground left unscanned behind it does.
        """
        states = list(self.cells.values())
        unknown = states.count(UNKNOWN)
        reachable = unknown + states.count(SCANNED) + states.count(DEGRADED)
        open_share = unknown / reachable if reachable else 1.0
        island = UNREACHABLE in states
        degraded = DEGRADED in states
        if not island and not degraded and open_share <= MAX_UNKNOWN_FRACTION:
            return ("completed", CODE_ALL_REACHABLE,
                    "Reachable cells visited under policy (not a safety certification)")
        reasons = []
        if island:
            reasons.append("an unreachable subarea was not surveyed")
        if degraded:
            reasons.append(f"{self.areas()['degraded']:.1f} m2 driven with a degraded detector (no valid evidence, rescan needed)")
        if open_share > MAX_UNKNOWN_FRACTION:
            why = " (behind a suspected-hazard keep-out, not entered)" if KEEP_OUT in states else ""
            reasons.append(f"{self.areas()['unknown']:.1f} m2 of reachable ground left unscanned{why}")
        return ("partial", CODE_PARTIAL,
                "Route finished; " + "; ".join(reasons) + " (not a safety certification)")
