"""MQTT contract for the backend: topics, QoS, retain, staleness and schemas.

Everything is read from the repository's canonical files:
- compatibility/mqtt_contract.yaml (topic path / QoS / retain / stale_after / schema)
- interfaces/schemas/*.schema.json (payload authority)

No topic, field or schema name is invented here.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

SUPPORTED_PAYLOAD_MAJOR = "1"


class ContractError(ValueError):
    """A message does not match its canonical JSON Schema."""

    def __init__(self, errors: list[str]):
        super().__init__("; ".join(errors))
        self.errors = errors


@dataclass(frozen=True)
class Topic:
    key: str
    path: str
    qos: int
    retain: bool
    stale_after_seconds: float | None
    validator: Draft202012Validator

    @property
    def is_command(self) -> bool:
        return self.key.startswith("command_")


class Contract:
    """Topic registry with one compiled validator per topic."""

    def __init__(self, repo_root: Path, rover_id: str):
        raw = yaml.safe_load((repo_root / "compatibility" / "mqtt_contract.yaml").read_text())
        payload_version = str(raw.get("payload_schema_version", ""))
        if payload_version.split(".")[0] != SUPPORTED_PAYLOAD_MAJOR:
            raise SystemExit(f"Unsupported payload_schema_version: {payload_version}")
        self.contract_version = str(raw.get("contract_version"))
        self.payload_schema_version = payload_version
        self.rover_id = rover_id
        self.topics: dict[str, Topic] = {}
        for key, spec in raw["topics"].items():
            schema = json.loads((repo_root / spec["schema"]).read_text())
            stale = spec.get("stale_after_seconds")
            self.topics[key] = Topic(
                key=key,
                path=spec["path"].format(rover_id=rover_id),
                qos=int(spec["qos"]),
                retain=bool(spec["retain"]),
                stale_after_seconds=float(stale) if stale is not None else None,
                validator=Draft202012Validator(
                    schema, format_checker=Draft202012Validator.FORMAT_CHECKER
                ),
            )

    def __getitem__(self, key: str) -> Topic:
        return self.topics[key]

    def inbound_topics(self) -> list[Topic]:
        """Topics the Ground Station subscribes to (everything that is not a command)."""
        return [t for t in self.topics.values() if not t.is_command]

    def by_path(self, path: str) -> Topic | None:
        return next((t for t in self.topics.values() if t.path == path), None)

    @staticmethod
    def errors(topic: Topic, message: object) -> list[str]:
        return [
            f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
            for e in topic.validator.iter_errors(message)
        ]

    def build_command(self, key: str, data: dict) -> dict:
        """Wrap `data` in the common v1 envelope and validate it before sending."""
        topic = self.topics[key]
        if not topic.is_command:
            raise KeyError(f"{key} is not a command topic")
        message = {
            "schema_version": self.payload_schema_version,
            "message_id": str(uuid.uuid4()),
            "rover_id": self.rover_id,
            "timestamp": utc_now(),
            "data": data,
        }
        errors = self.errors(topic, message)
        if errors:
            raise ContractError(errors)
        return message


def utc_now() -> str:
    """UTC RFC 3339 timestamp, e.g. 2026-10-28T15:47:25.123Z."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def parse_timestamp(value: str) -> datetime:
    """Parse an RFC 3339 timestamp (Python 3.10 does not accept a trailing Z)."""
    return datetime.fromisoformat(value.replace("Z", "+00:00"))
