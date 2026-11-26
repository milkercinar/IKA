#!/usr/bin/env python3
"""Evaluate detection localization from LiDAR (EXP_FUSION_002) against known test-object positions.

Inputs: recordings from ai/tools/record_detection_scans.py (one folder per scenario configuration)
and the scenario file with the objects' world positions. For every recorded scan the objects are
expressed in base_link with the rover's simulation ground-truth pose; each detection is matched to
the same-class object whose reference point projects inside its box, then localized with
rover_perception.localize. Targets are those pre-registered in the experiment README.
"""

from __future__ import annotations

import argparse
import collections
import datetime
import json
from pathlib import Path
import sys

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ros2_ws" / "src" / "rover_perception"))
from rover_perception.colorize import intrinsics_from_camera_info, project, quaternion_matrix, transform  # noqa: E402
from rover_perception.localize import localize  # noqa: E402

REFERENCE_HEIGHT_M = {"person": 0.8, "backpack": 0.2}


def stats(values) -> dict:
    v = np.asarray(values, dtype=float)
    if v.size == 0:
        return {"n": 0}
    return {"n": int(v.size), "median": round(float(np.median(v)), 3), "mean": round(float(v.mean()), 3),
            "p95": round(float(np.percentile(v, 95)), 3), "max": round(float(v.max()), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("recordings", type=Path, help="folder with one subfolder per configuration")
    parser.add_argument("--scenario", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    scenario = yaml.safe_load(args.scenario.read_text(encoding="utf-8"))

    rows = []
    unmatched = collections.Counter()
    missed = collections.Counter()
    scans_per_config = {}
    for config, objects in scenario["configurations"].items():
        files = sorted((args.recordings / config).glob("scan_*.npz"))
        scans_per_config[config] = len(files)
        for path in files:
            rec = np.load(path, allow_pickle=False)
            intr = intrinsics_from_camera_info(int(rec["size"][0]), int(rec["size"][1]), rec["k"].tolist(),
                                               rec["d"].tolist(), str(rec["model"]))
            world_to_base = np.linalg.inv(quaternion_matrix(rec["rover_xyz"], rec["rover_xyzw"]))
            base_to_camera = rec["l2c"] @ np.linalg.inv(rec["l2b"])
            camera_in_base = transform(np.linalg.inv(base_to_camera), np.zeros((1, 3)))[0]
            boxes = [(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2) for cx, cy, w, h in rec["det_box_cxcywh"]]
            located = localize(rec["points"], boxes, rec["l2c"], rec["l2b"], intr) if boxes else []
            truth = {}
            for cls, (x, y) in objects.items():
                ground = transform(world_to_base, np.array([[x, y, 0.0]]))[0]
                ref = ground + np.array([0.0, 0.0, REFERENCE_HEIGHT_M[cls]])
                uv, inside = project(transform(base_to_camera, ref[None]), intr, 0.1)
                truth[cls] = (ground, uv[0], bool(inside[0]))
            found = set()
            for i, (cls, score) in enumerate(zip(rec["det_class"].tolist(), rec["det_score"].tolist())):
                x1, y1, x2, y2 = boxes[i]
                t = truth.get(cls)
                if t is None or not t[2] or not (x1 <= t[1][0] <= x2 and y1 <= t[1][1] <= y2) or cls in found:
                    unmatched[cls] += 1
                    continue
                found.add(cls)
                ground = t[0]
                loc = located[i]
                true_range = float(np.hypot(*(ground - camera_in_base)[:2]))
                row = {"config": config, "class": cls, "score": round(score, 3), "points": loc.points,
                       "supported": loc.position is not None, "true_range_m": round(true_range, 3)}
                if loc.position is not None:
                    row["horizontal_error_m"] = round(float(np.hypot(*(loc.position - ground)[:2])), 3)
                    row["range_error_m"] = round(abs(loc.range_m - true_range), 3)
                    row["range_bias_m"] = round(loc.range_m - true_range, 3)  # < 0: estimate nearer than the origin
                    row["estimated_range_m"] = round(loc.range_m, 3)
                rows.append(row)
            for cls in objects:
                if cls not in found:
                    missed[cls] += 1

    def summarize(selection):
        supported = [r for r in selection if r["supported"]]
        return {"matched": len(selection), "supported": len(supported),
                "support_share": round(len(supported) / max(len(selection), 1), 4),
                "horizontal_error_m": stats([r["horizontal_error_m"] for r in supported]),
                "range_error_m": stats([r["range_error_m"] for r in supported]),
                "range_bias_m": stats([r["range_bias_m"] for r in supported])}

    overall = summarize(rows)
    targets = {
        "T1_support_ge_0.90": overall["support_share"] >= 0.90,
        "T2_horizontal_median_le_0.30_and_p95_le_0.60": bool(overall["horizontal_error_m"].get("n")) and
            overall["horizontal_error_m"]["median"] <= 0.30 and overall["horizontal_error_m"]["p95"] <= 0.60,
        "T3_range_median_le_0.30": bool(overall["range_error_m"].get("n")) and overall["range_error_m"]["median"] <= 0.30,
    }
    result = {
        "experiment": "EXP_FUSION_002",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "scans_per_config": scans_per_config,
        "overall": overall, "targets": targets,
        "by_class": {c: summarize([r for r in rows if r["class"] == c]) for c in sorted({r["class"] for r in rows})},
        "by_config_class": {f"{k}/{c}": summarize([r for r in rows if r["config"] == k and r["class"] == c])
                            for k in scenario["configurations"] for c in scenario["configurations"][k]},
        "unmatched_detections": dict(unmatched), "scans_object_not_detected": dict(missed),
    }
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("scans_per_config", "overall", "targets", "unmatched_detections",
                                             "scans_object_not_detected")}, indent=2))


if __name__ == "__main__":
    main()
