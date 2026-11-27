"""MQTT contract for the ROS-side Gateway: topic paths, QoS/retain and payload validators.

Read from the installed copies of compatibility/mqtt_contract.yaml and
interfaces/schemas/ (setup.py installs them under share/rover_gateway/contract),
the same files the Fake Rover and the Ground Station backend use. No topic,
field or schema name is defined here.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import uuid

import jsonschema
import yaml

SCHEMA_VERSION = "1.0.0"


@dataclass(frozen=True)
class Topic:
    key: str
    path: str
    qos: int
    retain: bool
    validator: object
    stale_after_seconds: float | None = None  # consumers reject retained state older than this


def _validator(schema: dict):
    # jsonschema 3.2 (Ubuntu 22.04 / Humble image) has no 2020-12 class; the
    # keywords our schemas use (type/const/enum/oneOf/pattern/minimum/format) are
    # identical in draft 7, so it falls back to Draft7Validator there.
    cls = getattr(jsonschema, "Draft202012Validator", jsonschema.Draft7Validator)
    return cls(schema, format_checker=jsonschema.FormatChecker())


class Contract:
    def __init__(self, contract_dir: Path, rover_id: str):
        raw = yaml.safe_load((contract_dir / "mqtt_contract.yaml").read_text(encoding="utf-8"))
        payload_version = str(raw["payload_schema_version"])
        if payload_version.split(".")[0] != SCHEMA_VERSION.split(".")[0]:
            raise RuntimeError(f"unsupported payload_schema_version {payload_version}")
        self.contract_version = str(raw["contract_version"])
        self.topics: dict[str, Topic] = {}
        for key, spec in raw["topics"].items():
            schema = json.loads((contract_dir / "schemas" / Path(spec["schema"]).name).read_text(encoding="utf-8"))
            self.topics[key] = Topic(
                key=key,
                path=spec["path"].format(rover_id=rover_id),
                qos=int(spec["qos"]),
                retain=bool(spec["retain"]),
                validator=_validator(schema),
                stale_after_seconds=(float(spec["stale_after_seconds"]) if "stale_after_seconds" in spec else None),
            )

    def __getitem__(self, key: str) -> Topic:
        return self.topics[key]

    @staticmethod
    def errors(topic: Topic, message: dict) -> list[str]:
        return [
            f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
            for e in topic.validator.iter_errors(message)
        ]


def utc_now() -> str:
    """UTC RFC 3339 timestamp, e.g. 2026-11-08T15:47:25.123Z."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def envelope(rover_id: str, data: dict) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "message_id": str(uuid.uuid4()),
        "rover_id": rover_id,
        "timestamp": utc_now(),
        "data": data,
    }
