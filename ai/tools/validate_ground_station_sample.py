#!/usr/bin/env python3
"""Validate a Ground Station sample package (MVP I11) on the host: schema, PLY files, manifest.

    python3 ai/tools/validate_ground_station_sample.py ai/samples/ground_station_v0.1
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ground_station_sample import read_ply  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    folder = Path(sys.argv[1])
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["simulated"] is True, "sample must be labelled simulated"
    for name, digest in manifest["sha256"].items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, f"sha256 mismatch: {name}"
    schema = json.loads((ROOT / manifest["detections"]["schema"]).read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    payloads = [json.loads(line) for line in (folder / "detections.jsonl").read_text(encoding="utf-8").splitlines()]
    for i, payload in enumerate(payloads):
        errors = sorted(validator.iter_errors(payload), key=str)
        assert not errors, f"payload {i}: {errors[0].message}"
        assert payload["data"]["source"]["model_version"] == manifest["model_version"]
    assert len(payloads) == manifest["detections"]["messages"]
    with (folder / "detections_index.csv").open(encoding="utf-8") as stream:
        index = list(csv.DictReader(stream))
    assert [r["message_id"] for r in index] == [p["message_id"] for p in payloads], "index/payload mismatch"
    cloud = manifest["colorized_cloud"]
    for name, key in (("colorized_scan.ply", "scan_points"), ("colorized_map.ply", "map_points")):
        points, colours, comments = read_ply(folder / name)
        assert len(points) == cloud[key], f"{name}: {len(points)} points, manifest {cloud[key]}"
        assert any("simulated" in c for c in comments), f"{name}: no simulated comment"
        assert all(abs(v) < 1e4 for p in points for v in p), f"{name}: implausible coordinates"
    classes = sorted({d["class_id"] for p in payloads for d in p["data"]["detections"]})
    print(f"valid: {len(payloads)} payloads (classes {classes}), scan {cloud['scan_points']} points, "
          f"map {cloud['map_points']} points")


if __name__ == "__main__":
    main()
