"""Backend settings: which rover and which MQTT broker.

Values come from the repository's `.env` (copied from
compatibility/env/<person>.env.example). Real environment variables win.

There is deliberately no "provider" switch here: Fake Rover, Gazebo Gateway
and a future Physical Gateway all speak the same MQTT contract, so moving
between them only changes MQTT_HOST/MQTT_PORT (or which process runs).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def find_repo_root(start: Path | None = None) -> Path:
    """Walk up until the directory that contains compatibility/mqtt_contract.yaml."""
    here = (start or Path(__file__)).resolve()
    for candidate in [here, *here.parents]:
        if (candidate / "compatibility" / "mqtt_contract.yaml").is_file():
            return candidate
    raise SystemExit("Repository root not found (compatibility/mqtt_contract.yaml missing).")


def read_env_file(path: Path) -> dict[str, str]:
    """Read KEY=VALUE lines; blank lines and # comments are skipped."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


DEFAULT_CLOUD_DIR = Path("ai/samples/ground_station_v0.1")
# Event log file (one JSON line per event). logs/ is in .gitignore, so it is never committed.
DEFAULT_EVENT_LOG = Path("ground_station/backend/logs/events.jsonl")
# Where the browser plays the front camera when VIDEO_TRANSPORT=webrtc (MediaMTX on this computer).
DEFAULT_VIDEO_URL = "http://127.0.0.1:8889/front/whep"


@dataclass(frozen=True)
class Settings:
    repo_root: Path
    rover_id: str
    mqtt_host: str
    mqtt_port: int
    mqtt_username: str | None = None
    mqtt_password: str | None = None
    http_host: str = "127.0.0.1"
    http_port: int = 8000
    # Folder with the colored 3D cloud (.ply) files the 3D view may load.
    # Until the 3D transport is decided (TBD) this is the AI team's shared sample.
    cloud_dir: Path | None = None
    # Where the event log is appended; None = memory only (tests).
    event_log: Path | None = None
    # Front-camera video (W08): VIDEO_TRANSPORT from .env ("TBD" = no video yet)
    # and the WebRTC (WHEP) address the browser plays. The backend never relays video.
    video_transport: str = "TBD"
    video_url: str = DEFAULT_VIDEO_URL


def load_settings(repo_root: Path | None = None) -> Settings:
    root = repo_root or find_repo_root()
    env = read_env_file(root / ".env")
    env.update({k: v for k, v in os.environ.items() if k.startswith(("ROVER_", "MQTT_", "GS_", "VIDEO_"))})

    rover_id = env.get("ROVER_ID")
    if not rover_id:
        raise SystemExit("ROVER_ID is missing. Copy your .env template first.")
    return Settings(
        repo_root=root,
        rover_id=rover_id,
        mqtt_host=env.get("MQTT_HOST") or "127.0.0.1",
        mqtt_port=int(env.get("MQTT_PORT") or 1883),
        mqtt_username=env.get("MQTT_USERNAME") or None,
        mqtt_password=env.get("MQTT_PASSWORD") or None,
        http_host=env.get("GS_HTTP_HOST") or "127.0.0.1",
        http_port=int(env.get("GS_HTTP_PORT") or 8000),
        cloud_dir=Path(env["GS_CLOUD_DIR"]) if env.get("GS_CLOUD_DIR") else root / DEFAULT_CLOUD_DIR,
        event_log=event_log_path(root, env.get("GS_EVENT_LOG")),
        video_transport=env.get("VIDEO_TRANSPORT") or "TBD",
        video_url=env.get("GS_VIDEO_URL") or DEFAULT_VIDEO_URL,
    )


def event_log_path(root: Path, value: str | None) -> Path | None:
    """GS_EVENT_LOG: empty = default file, "off" = memory only, otherwise a path."""
    if not value:
        return root / DEFAULT_EVENT_LOG
    if value.lower() == "off":
        return None
    return Path(value).expanduser()
