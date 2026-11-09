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

from rover_gateway.contract import Contract

COMMAND_KEYS = ("command_navigate", "command_survey_area", "command_stop", "command_return_home")
DEDUPE_WINDOW = 1000

ERR_INVALID_COMMAND = "INVALID_COMMAND"
ERR_ROVER_ID_MISMATCH = "ROVER_ID_MISMATCH"
ERR_WGS84_UNSUPPORTED = "WGS84_NOT_SUPPORTED"  # no accepted georeference (RTK/GNSS-global mode TBD)
ERR_HOME_NOT_CONFIGURED = "HOME_NOT_CONFIGURED"
ERR_SURVEY_UNAVAILABLE = "SURVEY_NOT_AVAILABLE"  # SurveyArea arrives with MVP R13
ERR_PREEMPTED = "PREEMPTED_BY_NEW_MISSION"
ERR_NAV2_UNAVAILABLE = "NAV2_UNAVAILABLE"
ERR_NAV2_REJECTED = "NAV2_REJECTED"
ERR_NAV2_ABORTED = "NAV2_ABORTED"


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
