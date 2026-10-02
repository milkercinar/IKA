#!/usr/bin/env python3
"""Validate Interface v1 examples and two mandatory negative cases."""
from __future__ import annotations

import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "interfaces" / "schemas"
EXAMPLES = ROOT / "interfaces" / "examples"

MAPPING = {
    "mission_navigate.json": "command_navigate.schema.json",
    "mission_navigate_wgs84.json": "command_navigate.schema.json",
    "command_stop.json": "command_stop.schema.json",
    "command_return_home.json": "command_return_home.schema.json",
    "telemetry.json": "telemetry_pose.schema.json",
    "telemetry_status.json": "telemetry_status.schema.json",
    "telemetry_battery.json": "telemetry_battery.schema.json",
    "ai_detection.json": "perception_detections.schema.json",
    "mission_status.json": "mission_status.schema.json",
}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validator(schema_name: str) -> Draft202012Validator:
    schema = load(SCHEMAS / schema_name)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def main() -> None:
    for example_name, schema_name in MAPPING.items():
        validator(schema_name).validate(load(EXAMPLES / example_name))

    mixed = load(EXAMPLES / "mission_navigate.json")
    mixed["data"]["target"]["latitude_deg"] = 41.0
    if validator("command_navigate.schema.json").is_valid(mixed):
        raise AssertionError("mixed local/WGS84 target was accepted")

    bad_state = copy.deepcopy(load(EXAMPLES / "mission_status.json"))
    bad_state["data"]["state"] = "paused"
    if validator("mission_status.schema.json").is_valid(bad_state):
        raise AssertionError("non-canonical mission state was accepted")

    print(f"validated {len(MAPPING)} examples and 2 negative cases")


if __name__ == "__main__":
    main()

