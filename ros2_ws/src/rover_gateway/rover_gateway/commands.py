"""MQTT command intake for the ROS-side Gateway (pure functions, no I/O).

Same consumer rules as the Fake Rover (compatibility/mqtt_contract.yaml
consumer_rules): retained commands are never executed, every payload is
validated against its schema before use, the rover_id must match and a
message_id is executed at most once. Gateway-local error codes are published
in mission_status.error_code (the schema allows any string; no registry yet).
"""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
import json
import math

from rover_gateway.contract import Contract

COMMAND_KEYS = ("command_navigate", "command_survey_area", "command_stop", "command_return_home")
DEDUPE_WINDOW = 1000

ERR_INVALID_COMMAND = "INVALID_COMMAND"
ERR_ROVER_ID_MISMATCH = "ROVER_ID_MISMATCH"
ERR_WGS84_UNSUPPORTED = "WGS84_NOT_SUPPORTED"  # no accepted georeference (RTK/GNSS-global mode TBD)
ERR_HOME_NOT_CONFIGURED = "HOME_NOT_CONFIGURED"
ERR_SURVEY_UNAVAILABLE = "SURVEY_NOT_AVAILABLE"  # no SurveyArea server running (e.g. bag replay)
ERR_SURVEY_REJECTED = "SURVEY_REJECTED"  # the survey node refused the polygon (see its log/detail)
ERR_POLICY_MISMATCH = "SURVEY_POLICY_MISMATCH"
ERR_SURVEY_FAILED = "SURVEY_FAILED"
ERR_PREEMPTED = "PREEMPTED_BY_NEW_MISSION"
ERR_NAV2_UNAVAILABLE = "NAV2_UNAVAILABLE"
ERR_NAV2_REJECTED = "NAV2_REJECTED"
ERR_NAV2_ABORTED = "NAV2_ABORTED"  # Nav2 gave up and nothing explains why (no traversability map, no pose)
# ADR 2026-12-03 "Navigasyon başarısızlık nedenleri": why Nav2 gave up on an operator goal, from
# /mapping/traversability at the goal (read when Nav2 aborts). Navigation cost only: an impassable or
# reachable cell is never a survey or safety statement.
ERR_GOAL_NOT_TRAVERSABLE = "GOAL_NOT_TRAVERSABLE"  # goal cell lethal: obstacle, slope above the limit, step/drop
ERR_GOAL_OUTSIDE_MAP = "GOAL_OUTSIDE_MAP"  # goal outside the mapped grid: the planner cannot plan there
ERR_GOAL_NOT_REACHED = "GOAL_NOT_REACHED"  # goal cell not lethal, but no drivable route after the retries
GRID_LETHAL = 100


@dataclass(frozen=True)
class Command:
    key: str  # command_navigate | command_stop | command_return_home | command_survey_area
    mission_id: str
    data: dict


@dataclass(frozen=True)
class Rejection:
    mission_id: str | None  # None: nothing to report a failure against
    error_code: str
    detail: str


class CommandIntake:
    """Turns raw MQTT command messages into validated, de-duplicated commands."""

    def __init__(self, contract: Contract, rover_id: str):
        self.contract = contract
        self.rover_id = rover_id
        self.by_path = {contract[key].path: contract[key] for key in COMMAND_KEYS}
        self.seen_ids: OrderedDict[str, None] = OrderedDict()

    def paths(self) -> list[str]:
        return list(self.by_path)

    def parse(self, path: str, payload: bytes, retained: bool) -> Command | Rejection | None:
        """None means ignore silently (retained, unknown topic, duplicate, not JSON)."""
        if retained:
            return None  # never execute retained commands
        topic = self.by_path.get(path)
        if topic is None:
            return None
        try:
            message = json.loads(payload)
        except (ValueError, UnicodeDecodeError):
            return None
        data = message.get("data") if isinstance(message, dict) else None
        mission_id = data.get("mission_id") if isinstance(data, dict) else None
        mission_id = mission_id if isinstance(mission_id, str) and mission_id else None
        errors = self.contract.errors(topic, message)
        if errors:
            return Rejection(mission_id, ERR_INVALID_COMMAND, "; ".join(errors)[:300])
        if message["rover_id"] != self.rover_id:
            return Rejection(mission_id, ERR_ROVER_ID_MISMATCH, f"rover_id {message['rover_id']} != {self.rover_id}")
        if message["message_id"] in self.seen_ids:
            return None
        self.seen_ids[message["message_id"]] = None
        if len(self.seen_ids) > DEDUPE_WINDOW:
            self.seen_ids.popitem(last=False)
        return Command(topic.key, data["mission_id"], data)


def parse_home(text: str) -> tuple[float, float] | None:
    """"x,y" in local_map metres; empty means not configured (never invented)."""
    if not text.strip():
        return None
    x, y = (float(v) for v in text.split(","))
    return x, y


def progress_percent(initial_m: float | None, remaining_m: float) -> float:
    if not initial_m or initial_m <= 0.0:
        return 0.0
    return round(min(max(100.0 * (1.0 - remaining_m / initial_m), 0.0), 100.0), 1)


def mission_data(mission_id: str, state: str, progress: float, detail: str, error_code: str | None = None) -> dict:
    return {
        "mission_id": mission_id,
        "state": state,
        "progress_percent": progress,
        "detail": detail,
        "error_code": error_code,
    }


# SurveyStatus.phase -> generic mission state (mission_survey_status.state enum).
PHASE_STATE = {
    "created": "accepted", "mapping_boundary": "running", "surveying": "running", "replanning": "running",
    "completed": "completed", "partial": "completed", "failed": "failed", "cancelled": "cancelled",
}


def survey_status_data(status, state: str, policy_version: str) -> dict:
    """/mission/survey_status (rover_interfaces/SurveyStatus) -> mission_survey_status data."""
    phase = status.phase if status.phase in PHASE_STATE else "surveying"
    r = lambda v: round(max(float(v), 0.0), 2)  # noqa: E731
    return {
        "mission_id": status.mission_id,
        "state": state,
        "phase": phase,
        "progress_percent": round(min(max(float(status.progress_percent), 0.0), 100.0), 1),
        "areas_m2": {
            "requested": r(status.requested_area_m2),
            "reachable": r(status.reachable_area_m2),
            "valid_scanned": r(status.valid_scanned_area_m2),
            "degraded": r(status.degraded_area_m2),
            "unknown": r(status.unknown_area_m2),
            "unreachable": r(status.unreachable_area_m2),
        },
        "suspected_hazard_count": int(status.suspected_hazard_count),
        "detail": status.detail,
        "completion_code": status.completion_code or None,
        "policy_version": policy_version,
    }


def polygon_area_m2(points) -> float:
    """Shoelace area of a command boundary [{x_m, y_m}, ...] (m2)."""
    xy = [(float(p["x_m"]), float(p["y_m"])) for p in points]
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(xy, xy[1:] + xy[:1]))) / 2.0


def provisional_survey_status_data(mission_id: str, requested_m2: float, state: str, policy_version: str) -> dict:
    """Survey status for a survey stopped or failed before the survey node reported any (R12):
    nothing is counted as scanned, the whole requested area stays unknown."""
    a = round(max(float(requested_m2), 0.0), 2)
    return {
        "mission_id": mission_id,
        "state": state,
        "phase": state,
        "progress_percent": 0.0,
        "areas_m2": {"requested": a, "reachable": a, "valid_scanned": 0.0, "degraded": 0.0,
                     "unknown": a, "unreachable": 0.0},
        "suspected_hazard_count": 0,
        "detail": f"Survey {state} before its first survey status; no ground counted as scanned",
        "completion_code": None,
        "policy_version": policy_version,
    }


def survey_route_data(mission_id: str, revision: int, path) -> dict | None:
    """/navigation/survey_route (nav_msgs/Path in map) -> navigation_survey_route data."""
    if path.header.frame_id != "map" or not path.poses:
        return None
    return {
        "mission_id": mission_id,
        "coordinate_system": "local_map",
        "frame_id": "map",
        "route_revision": revision,
        "classification": "candidate_hazard_avoiding_route_not_safety_certification",
        "points": [{"x_m": round(p.pose.position.x, 3), "y_m": round(p.pose.position.y, 3)} for p in path.poses],
    }


def ground_anomalies_data(mission_id: str, msg) -> dict | None:
    """/perception/ground_anomalies (GroundAnomalyArray in map) -> perception_ground_anomalies data.

    Suspected indications only (classification is fixed to suspected_hazard; never a
    confirmed mine, never 'safe'). Entries without observations or a detector id are
    left out rather than completed with invented values; a wrong frame sends nothing.
    """
    if msg.header.frame_id != "map":
        return None
    anomalies = []
    for a in msg.anomalies:
        if a.observation_count < 1 or not a.anomaly_id or not a.detector_id:
            continue
        item = {
            "anomaly_id": a.anomaly_id,
            "position": {"x_m": round(a.position.x, 3), "y_m": round(a.position.y, 3), "z_m": round(a.position.z, 3)},
            "position_uncertainty_m": round(max(float(a.position_uncertainty_m), 0.0), 3),
            "confidence": round(min(max(float(a.confidence), 0.0), 1.0), 3),
            "detector_id": a.detector_id,
            "observation_count": int(a.observation_count),
            "classification": "suspected_hazard",
        }
        if a.evidence_source:
            item["evidence_source"] = a.evidence_source
        anomalies.append(item)
    if not anomalies:
        return None
    return {"mission_id": mission_id, "coordinate_system": "local_map", "frame_id": "map", "anomalies": anomalies}


def grid_value(origin: tuple[float, float, float], resolution: float, width: int, height: int, data, x: float,
               y: float) -> int | None:
    """OccupancyGrid value of the cell holding map point (x, y); None outside the grid.

    origin = (x, y, yaw) of the grid's cell (0, 0) corner; data is row-major (row = grid y).
    """
    ox, oy, yaw = origin
    dx, dy = x - ox, y - oy
    gx = (math.cos(yaw) * dx + math.sin(yaw) * dy) / resolution
    gy = (-math.sin(yaw) * dx + math.cos(yaw) * dy) / resolution
    col, row = math.floor(gx), math.floor(gy)
    if not (0 <= col < width and 0 <= row < height):
        return None
    return int(data[row * width + col])


def impassable_goal_standoff(origin: tuple[float, float, float], resolution: float, width: int, height: int, data,
                             goal: tuple[float, float], rover: tuple[float, float] | None, standoff_m: float,
                             search_m: float, free_m: float) -> tuple[float, float] | None:
    """EXP_NAV_031 (2026-12-09): a stand-off point for an operator goal whose traversability cell is lethal.

    The cell nearest the goal (near-ties: nearer the rover; within search_m) that is known free (0..99) and at least
    standoff_m from every lethal cell (cell centres), in the free region the rover stands in (cells at least free_m
    from lethal, unknown included as Nav2's allow_unknown does). Nav2's tolerance fallback instead drove the rover
    as close as it could: beside a pit its padded footprint then touched the pit's margin, every in-place turn was
    refused and the next mission failed (autonomy battery 2026-12-09 run2/run4). None: the goal cell is not lethal,
    the grid is rotated, or no such cell exists (the caller keeps the old behaviour).
    """
    import numpy as np
    from scipy.ndimage import distance_transform_edt, label

    ox, oy, yaw = origin
    if abs(yaw) > 1e-6 or standoff_m <= 0.0 or width <= 0 or height <= 0:
        return None
    grid = np.asarray(data, dtype=np.int16).reshape(height, width)

    def cell(x, y):
        c, r = math.floor((x - ox) / resolution), math.floor((y - oy) / resolution)
        return (r, c) if 0 <= c < width and 0 <= r < height else None

    g = cell(*goal)
    if g is None or grid[g] < GRID_LETHAL:
        return None
    lethal = grid >= GRID_LETHAL
    dist = distance_transform_edt(~lethal) * resolution
    xs = ox + (np.arange(width) + 0.5) * resolution
    ys = oy + (np.arange(height) + 0.5) * resolution
    cx, cy = np.meshgrid(xs, ys)
    to_goal = np.hypot(cx - goal[0], cy - goal[1])
    ok = (grid >= 0) & (grid < GRID_LETHAL) & (dist >= standoff_m) & (to_goal <= search_m)
    if rover is not None:
        r = cell(*rover)
        if r is not None:
            regions, _ = label((grid < GRID_LETHAL) & (dist >= free_m))
            if regions[r] > 0:
                ok &= regions == regions[r]
    if not ok.any():
        return None
    # Nearest the goal; a quarter of the distance to the rover breaks the near-ties around a pit in favour of the
    # side the rover comes from (EXP_NAV_031 exploration: the far side was picked, a drive along the pit's rim).
    score = to_goal if rover is None else to_goal + 0.25 * np.hypot(cx - rover[0], cy - rover[1])
    i = int(np.argmin(np.where(ok, score, np.inf)))
    return float(cx.flat[i]), float(cy.flat[i])


def point_clearance(origin: tuple[float, float, float], resolution: float, width: int, height: int, data,
                    point: tuple[float, float]) -> float | None:
    """EXP_NAV_075: distance (m, cell centres) from the cell holding point to the nearest lethal cell; inf when the
    grid has no lethal cell; None when the point is off the grid or the grid is rotated."""
    import numpy as np

    ox, oy, yaw = origin
    if abs(yaw) > 1e-6 or width <= 0 or height <= 0:
        return None
    c, r = math.floor((point[0] - ox) / resolution), math.floor((point[1] - oy) / resolution)
    if not (0 <= c < width and 0 <= r < height):
        return None
    lethal = np.asarray(data, dtype=np.int16).reshape(height, width) >= GRID_LETHAL
    rr, cc = np.nonzero(lethal)
    if rr.size == 0:
        return math.inf
    return float(np.min(np.hypot(rr - r, cc - c)) * resolution)


def nav_abort_reason(has_map: bool, goal_value: int | None, distance_m: float | None) -> tuple[str, str]:
    """(error_code, detail) for an aborted operator goal (ADR 2026-12-03).

    has_map: a /mapping/traversability grid was received; goal_value: its value at the goal (None outside
    the grid); distance_m: rover to goal when Nav2 gave up (None without a fresh pose).
    """
    where = f" Stopped {distance_m:.1f} m from the goal." if distance_m is not None else ""
    if not has_map:
        return ERR_NAV2_ABORTED, "Nav2 gave up after its retries; no traversability map to explain why." + where
    if goal_value is None:
        return ERR_GOAL_OUTSIDE_MAP, "The goal lies outside the mapped area, Nav2 cannot plan there." + where
    if goal_value >= GRID_LETHAL:
        return (ERR_GOAL_NOT_TRAVERSABLE, "The goal cell is impassable on the traversability map (obstacle, "
                "slope above the limit, step or drop); the rover drove as close as it could." + where)
    seen = " The goal area is not observed yet." if goal_value < 0 else ""
    return (ERR_GOAL_NOT_REACHED, "No drivable route to the goal after the retries (blocked or cut off)."
            + seen + where)
