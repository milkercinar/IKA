#!/usr/bin/env python3
"""Evaluate EXP_FUSION_003/004/005: detection recall, position, colorization and false alarms while the rover moves.

Inputs: $root/<run>/detections/scan_*.npz (record_detection_scans.py) and $root/<run>/colorized/cloud_*.npz
(record_colorized_clouds.py), plus the experiment's scenario.yaml. Metrics and targets are those
pre-registered in ai/experiments/EXP_FUSION_00{3,4}/README.md (F1 and --min-eligible: EXP_FUSION_004);
run in ika-dev-ai:

    python3 ai/eval/eval_perception_motion.py /data/ika/experiments/EXP_FUSION_003 \
        --scenario ai/experiments/EXP_FUSION_003/scenario.yaml --out ai/experiments/EXP_FUSION_003/metrics.json
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
from pathlib import Path
import sys

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ros2_ws" / "src" / "rover_perception"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_colorization import box_and_surround, is_target_rgb  # noqa: E402
from rover_perception.colorize import intrinsics_from_camera_info, project, quaternion_matrix, transform  # noqa: E402
from rover_perception.localize import localize  # noqa: E402

REFERENCE_HEIGHT_M = {"person": 0.8, "backpack": 0.2}   # as EXP_FUSION_002


def stats(values) -> dict:
    v = np.asarray(values, dtype=float)
    if v.size == 0:
        return {"n": 0}
    return {"n": int(v.size), "median": round(float(np.median(v)), 3), "mean": round(float(v.mean()), 3),
            "p95": round(float(np.percentile(v, 95)), 3), "max": round(float(v.max()), 3)}


def yaw(xyzw) -> float:
    x, y, z, w = xyzw
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def motion(poses: list[tuple[int, np.ndarray, float]]) -> dict:
    """Median achieved speed and yaw rate between consecutive ground-truth poses (ns, xyz, yaw)."""
    poses = sorted(poses, key=lambda p: p[0])
    speed, rate = [], []
    for (t0, p0, a0), (t1, p1, a1) in zip(poses, poses[1:]):
        dt = (t1 - t0) / 1e9
        if dt <= 0.02:
            continue
        speed.append(float(np.hypot(*(p1 - p0)[:2])) / dt)
        rate.append(abs(math.remainder(a1 - a0, 2 * math.pi)) / dt)
    return {"speed_mps": stats(speed), "yaw_rate_radps": stats(rate)}


def projected_box(ground: np.ndarray, half_width: float, height: float, base_to_camera: np.ndarray, intr):
    """Image box (x1, y1, x2, y2) of an upright object box at `ground` (base_link), clipped to the image;
    None when no corner is in front of the camera or the clipped box is empty (EXP_FUSION_005)."""
    corners = np.array([ground + [dx, dy, dz] for dx in (-half_width, half_width) for dy in (-half_width, half_width)
                        for dz in (0.0, height)])
    cam = transform(base_to_camera, corners)
    front = cam[:, 2] > 0.1
    if not front.any():
        return None
    k = intr.k
    u = k[0, 0] * cam[front, 0] / cam[front, 2] + k[0, 2]
    v = k[1, 1] * cam[front, 1] / cam[front, 2] + k[1, 2]
    x1, x2 = max(u.min(), 0.0), min(u.max(), intr.width)
    y1, y2 = max(v.min(), 0.0), min(v.max(), intr.height)
    return (x1, y1, x2, y2) if x2 > x1 and y2 > y1 else None


def inside_share(det, box) -> float:
    """Share of the detection box area that lies inside `box`."""
    w = max(0.0, min(det[2], box[2]) - max(det[0], box[0]))
    h = max(0.0, min(det[3], box[3]) - max(det[1], box[1]))
    area = (det[2] - det[0]) * (det[3] - det[1])
    return w * h / area if area > 0 else 0.0


def edge_false_alarms(boxes, classes, scores, objects: dict, min_share: float, width: int, height: int) -> list[dict]:
    """objects: class -> projected box or None. Each object takes its highest-score matching detection;
    every other detection is a false alarm (no same-class object box holds >= min_share of it, or a duplicate)."""
    taken, matched = set(), set()
    for i in sorted(range(len(boxes)), key=lambda i: -scores[i]):
        box = objects.get(classes[i])
        if box is not None and classes[i] not in taken and inside_share(boxes[i], box) >= min_share:
            taken.add(classes[i])
            matched.add(i)
    return [{"class": classes[i], "score": round(scores[i], 3),
             "touches_edge": bool(boxes[i][0] <= 1 or boxes[i][1] <= 1 or boxes[i][2] >= width - 1 or boxes[i][3] >= height - 1)}
            for i in range(len(boxes)) if i not in matched]


def detection_run(folder: Path, scenario: dict) -> dict:
    margin = scenario["eligibility"]["edge_margin_px"]
    ranges = scenario["eligibility"]["range_m"]
    per_class = {c: {"eligible": 0, "hits": 0, "rows": []} for c in scenario["objects"]}
    poses, false_alarms, edge_fa = [], [], []
    edge_cfg = scenario.get("edge_fa")
    files = sorted(folder.glob("scan_*.npz"))
    for path in files:
        rec = np.load(path, allow_pickle=False)
        intr = intrinsics_from_camera_info(int(rec["size"][0]), int(rec["size"][1]), rec["k"].tolist(),
                                           rec["d"].tolist(), str(rec["model"]))
        base_in_world = quaternion_matrix(rec["rover_xyz"], rec["rover_xyzw"])
        poses.append((int(rec["scan_ns"]), rec["rover_xyz"], yaw(rec["rover_xyzw"])))
        world_to_base = np.linalg.inv(base_in_world)
        base_to_camera = rec["l2c"] @ np.linalg.inv(rec["l2b"])
        camera_in_base = transform(np.linalg.inv(base_to_camera), np.zeros((1, 3)))[0]
        boxes = [(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2) for cx, cy, w, h in rec["det_box_cxcywh"]]
        located = localize(rec["points"], boxes, rec["l2c"], rec["l2b"], intr) if boxes else []
        classes = rec["det_class"].tolist()
        scores = rec["det_score"].tolist()
        matched = set()
        for cls, obj in scenario["objects"].items():
            x, y, gz = obj[0], obj[1], (obj[2] if len(obj) > 2 else 0.0)   # ground z on uneven terrain (EXP_AI_012)
            ground = transform(world_to_base, np.array([[x, y, gz]]))[0]
            height = scenario["models"][cls]["height_m"]
            ends = np.array([ground, ground + [0, 0, height], ground + [0, 0, REFERENCE_HEIGHT_M[cls]]])
            uv, inside = project(transform(base_to_camera, ends), intr, 0.1)
            in_margin = all(inside[i] and margin <= uv[i, 0] < intr.width - margin and margin <= uv[i, 1] < intr.height - margin
                            for i in (0, 1))
            true_range = float(np.hypot(*(ground - camera_in_base)[:2]))
            ref = uv[2]
            any_hit = next((i for i, c in enumerate(classes) if c == cls and inside[2] and boxes[i][0] <= ref[0] <= boxes[i][2]
                            and boxes[i][1] <= ref[1] <= boxes[i][3]), None) if inside[2] else None
            if any_hit is not None:
                matched.add(any_hit)
            lo, hi = ranges[cls]
            if not (in_margin and lo <= true_range <= hi):
                continue
            entry = per_class[cls]
            entry["eligible"] += 1
            hit = any_hit
            if hit is None:
                continue
            entry["hits"] += 1
            loc = located[hit]
            row = {"supported": loc.position is not None, "true_range_m": true_range}
            if loc.position is not None:
                row["horizontal_error_m"] = float(np.hypot(*(loc.position - ground)[:2]))
                row["range_error_m"] = abs(loc.range_m - true_range)
                row["range_bias_m"] = loc.range_m - true_range
            entry["rows"].append(row)
        false_alarms += [{"class": classes[i], "score": round(scores[i], 3), "scan": path.name}
                         for i in range(len(classes)) if i not in matched]
        if edge_cfg:
            projected = {cls: projected_box(transform(world_to_base, np.array([[o[0], o[1], o[2] if len(o) > 2 else 0.0]]))[0],
                                            scenario["models"][cls]["half_width_m"], scenario["models"][cls]["height_m"],
                                            base_to_camera, intr)
                         for cls, o in scenario["objects"].items()}
            edge_fa += [{**fa, "scan": path.name} for fa in edge_false_alarms(
                boxes, classes, scores, projected, edge_cfg["min_inside_share"], intr.width, intr.height)]
    result = {"scans": len(files), "motion": motion(poses), "by_class": {},
              "false_alarms": {"count": len(false_alarms),
                               "per_100_scans": round(100 * len(false_alarms) / len(files), 2) if files else None,
                               "items": false_alarms}}
    if edge_cfg:
        result["edge_false_alarms"] = {"count": len(edge_fa),
                                       "per_100_scans": round(100 * len(edge_fa) / len(files), 2) if files else None,
                                       "items": edge_fa}
    for cls, entry in per_class.items():
        rows = entry["rows"]
        supported = [r for r in rows if r["supported"]]
        result["by_class"][cls] = {
            "eligible_scans": entry["eligible"], "hits": entry["hits"],
            "recall": round(entry["hits"] / entry["eligible"], 4) if entry["eligible"] else None,
            "eligible_range_m": stats([r["true_range_m"] for r in rows]),
            "support_share": round(len(supported) / len(rows), 4) if rows else None,
            "horizontal_error_m": stats([r["horizontal_error_m"] for r in supported]),
            "range_error_m": stats([r["range_error_m"] for r in supported]),
            "range_bias_m": stats([r["range_bias_m"] for r in supported])}
    return result


def colorization_run(folder: Path, scenario: dict) -> dict:
    box = scenario["red_box"]
    center, half = np.asarray(box["center"], float), np.asarray(box["size"], float) / 2
    totals = {"clouds": 0, "box": 0, "box_red": 0, "surround": 0, "surround_red": 0}
    per_cloud_recall = []
    for path in sorted(folder.glob("cloud_*.npz")):
        rec = np.load(path, allow_pickle=False)
        world_from_map = rec["base_in_world"] @ np.linalg.inv(rec["base_in_map"])
        points = transform(world_from_map, rec["points_map"].astype(float))
        in_box, around = box_and_surround(points, center, half, 0.05, 1.0)
        red = is_target_rgb(rec["rgb"])
        totals["clouds"] += 1
        totals["box"] += int(in_box.sum())
        totals["box_red"] += int((red & in_box).sum())
        totals["surround"] += int(around.sum())
        totals["surround_red"] += int((red & around).sum())
        if in_box.sum() >= 10:
            per_cloud_recall.append(float((red & in_box).sum() / in_box.sum()))
    return {**totals,
            "box_recall": round(totals["box_red"] / totals["box"], 4) if totals["box"] else None,
            "bleed": round(totals["surround_red"] / totals["surround"], 4) if totals["surround"] else None,
            "per_cloud_box_recall": stats(per_cloud_recall)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", type=Path)
    parser.add_argument("--scenario", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--experiment", default="EXP_FUSION_003")
    parser.add_argument("--min-eligible", type=int, default=0, help="D1 needs this many eligible scans (EXP_FUSION_004: 20)")
    parser.add_argument("--edge-false-alarm-target", type=float, help="F1e: max edge-aware false alarms per 100 scans (EXP_FUSION_005: 1)")
    parser.add_argument("--false-alarm-target", type=float, help="F1: max false alarms per 100 scans (EXP_FUSION_004: 1)")
    args = parser.parse_args()
    scenario = yaml.safe_load(args.scenario.read_text(encoding="utf-8"))

    runs, targets = {}, {}
    for name, command in scenario["runs"].items():
        folder = args.root / name
        if not folder.exists():
            continue
        scene = {**scenario, **{k: command[k] for k in ("objects", "red_box") if k in command}}
        det = detection_run(folder / "detections", scene)
        col = colorization_run(folder / "colorized", scene)
        achieved = det["motion"]["yaw_rate_radps" if command["angular"] else "speed_mps"].get("median", 0.0)
        commanded = abs(command["angular"] or command["linear"])
        runs[name] = {"command": command, "detections": det, "colorization": col,
                      "achieved": bool(commanded == 0 or achieved >= 0.5 * commanded)}
        if not (command["linear"] or command["angular"]):
            continue   # static control
        if not runs[name]["achieved"]:
            targets[name] = "NOT_ACHIEVED"
            continue
        t = {}
        for cls, c in det["by_class"].items():
            h = c["horizontal_error_m"]
            enough = c["eligible_scans"] >= max(args.min_eligible, 1)
            t[f"D1_{cls}_recall_ge_0.90"] = (c["recall"] >= 0.90) if enough else "NOT_ENOUGH_DATA"
            t[f"P1_{cls}_support_ge_0.90"] = c["support_share"] is not None and c["support_share"] >= 0.90
            t[f"P2_{cls}_horizontal_median_le_0.30_p95_le_0.60"] = bool(h.get("n")) and h["median"] <= 0.30 and h["p95"] <= 0.60
        t["C1_box_recall_ge_0.95_bleed_le_0.10"] = (col["box"] >= 100 and col["box_recall"] >= 0.95
                                                     and col["bleed"] is not None and col["bleed"] <= 0.10)
        if args.edge_false_alarm_target is not None:
            rate = det["edge_false_alarms"]["per_100_scans"]
            t[f"F1e_edge_false_alarms_per_100_le_{args.edge_false_alarm_target:g}"] = rate is not None and rate <= args.edge_false_alarm_target
        if args.false_alarm_target is not None:
            rate = det["false_alarms"]["per_100_scans"]
            t[f"F1_false_alarms_per_100_le_{args.false_alarm_target:g}"] = rate is not None and rate <= args.false_alarm_target
        targets[name] = t
    result = {"experiment": args.experiment,
              "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
              "runs": runs, "targets": targets}
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
