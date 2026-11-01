"""Shared test helpers: the real contract plus valid sample messages."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from gs_backend.config import Settings, find_repo_root
from gs_backend.contract import Contract

ROVER_ID = "ika-dev-test"


def iso(seconds_ago: float = 0.0) -> str:
    when = datetime.now(timezone.utc) - timedelta(seconds=seconds_ago)
    return when.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def message(data: dict, seconds_ago: float = 0.0, rover_id: str = ROVER_ID) -> dict:
    return {
        "schema_version": "1.0.0",
        "message_id": str(uuid.uuid4()),
        "rover_id": rover_id,
        "timestamp": iso(seconds_ago),
        "data": data,
    }


def status_data(state: str = "idle") -> dict:
    return {"operating_state": state, "health": "ok", "runtime_mode": "fake", "fault_codes": []}


def local_pose_data(x: float = 1.0, y: float = 2.0) -> dict:
    return {
        "coordinate_system": "local_map",
        "frame_id": "map",
        "pose": {"x_m": x, "y_m": y, "z_m": 0.0, "yaw_rad": 0.0},
        "linear_speed_mps": 0.0,
        "mission_id": None,
    }


def wgs84_pose_data() -> dict:
    return {
        "coordinate_system": "wgs84",
        "pose": {"latitude_deg": 41.0, "longitude_deg": 29.0},
        "linear_speed_mps": 0.0,
    }


def mission_status_data(mission_id: str, state: str = "running") -> dict:
    return {"mission_id": mission_id, "state": state, "progress_percent": 50, "detail": "test"}


def raw(msg: dict) -> bytes:
    return json.dumps(msg).encode()


@pytest.fixture(scope="session")
def repo_root():
    return find_repo_root()


@pytest.fixture
def contract(repo_root) -> Contract:
    return Contract(repo_root, ROVER_ID)


@pytest.fixture
def settings(repo_root) -> Settings:
    return Settings(repo_root=repo_root, rover_id=ROVER_ID, mqtt_host="127.0.0.1", mqtt_port=1883)
