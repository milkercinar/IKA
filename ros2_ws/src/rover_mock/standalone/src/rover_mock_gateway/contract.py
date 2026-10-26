"""Shared helpers for the standalone Fake Rover: config, MQTT contract and schemas.

Everything here is read from the repository's canonical files:
- `.env` (copied from compatibility/env/<person>.env.example)
- compatibility/mqtt_contract.yaml (topic path / QoS / retain / schema)
- interfaces/schemas/*.schema.json (payload authority)

No topic, field or schema name is defined in this file.
"""

from __future__ import annotations

import json
import os
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

SCHEMA_VERSION = "1.0.0"


def find_repo_root(start: Path | None = None) -> Path:
    """Walk up until the directory that contains compatibility/mqtt_contract.yaml."""
    here = (start or Path(__file__)).resolve()
    for candidate in [here, *here.parents]:
        if (candidate / "compatibility" / "mqtt_contract.yaml").is_file():
            return candidate
    raise SystemExit("Repository root not found (compatibility/mqtt_contract.yaml missing).")


def load_env(repo_root: Path) -> dict[str, str]:
    """Read KEY=VALUE lines from the repo .env; real environment variables win."""
    env_file = repo_root / ".env"
    if not env_file.is_file():
        raise SystemExit(
            "No .env found. Copy your template first: "
            "cp compatibility/env/<you>.env.example .env"
        )
    values: dict[str, str] = {}
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip('"').strip("'")
    values.update({k: v for k, v in os.environ.items() if k in values})
    return values


@dataclass(frozen=True)
class Topic:
    key: str
    path: str
    qos: int
    retain: bool
    validator: Draft202012Validator


class Contract:
    """Topic registry from mqtt_contract.yaml with a compiled validator per topic."""

    def __init__(self, repo_root: Path, rover_id: str):
        raw = yaml.safe_load((repo_root / "compatibility" / "mqtt_contract.yaml").read_text())
        payload_version = str(raw.get("payload_schema_version"))
        if payload_version.split(".")[0] != SCHEMA_VERSION.split(".")[0]:
            raise SystemExit(f"Unsupported payload_schema_version: {payload_version}")
        self.topics: dict[str, Topic] = {}
        for key, spec in raw["topics"].items():
            schema = json.loads((repo_root / spec["schema"]).read_text())
            self.topics[key] = Topic(
                key=key,
                path=spec["path"].format(rover_id=rover_id),
                qos=int(spec["qos"]),
                retain=bool(spec["retain"]),
                validator=Draft202012Validator(
                    schema, format_checker=Draft202012Validator.FORMAT_CHECKER
                ),
            )

    def __getitem__(self, key: str) -> Topic:
        return self.topics[key]

    def by_path(self, path: str) -> Topic | None:
        return next((t for t in self.topics.values() if t.path == path), None)

    @staticmethod
    def errors(topic: Topic, message: dict) -> list[str]:
        return [
            f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
            for e in topic.validator.iter_errors(message)
        ]


def utc_now() -> str:
    """UTC RFC 3339 timestamp, e.g. 2026-10-08T15:47:25.123Z."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def envelope(rover_id: str, data: dict) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "message_id": str(uuid.uuid4()),
        "rover_id": rover_id,
        "timestamp": utc_now(),
        "data": data,
    }
