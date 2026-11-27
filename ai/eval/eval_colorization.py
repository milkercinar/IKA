#!/usr/bin/env python3
"""Offline RGB-LiDAR colorization metrics from recorded scans (EXP_FUSION_###).

Each recording (npz) holds one LiDAR scan in lidar_link, the image nearest in time, camera_info
and the transforms the node uses (lidar -> camera via map at the image time, lidar -> map, lidar ->
base_link). The same colorize() as the ROS node is run on it.

Metrics:
- timing: |image stamp - scan stamp|.
- coverage: share of scan points in front of the camera, inside the image, and coloured
  (visible after the occlusion test).
- reference target (optional): a box of a known solid colour standing on the ground at a known
  pose relative to base_link (test-only object in simulation). Box points are LiDAR returns within
  surface_tolerance of a side or top face (the ground band at the bottom face is excluded);
  surround points are the other points (mostly ground) within surround_m of the box horizontally. Reported: the share of box
  points coloured as the target (recall), the share of surround points coloured as the target
  (colour bleeding across edges) and the pixel distance from each projected box point to the
  nearest target-coloured pixel (reprojection error proxy; 0 when on target).
- sensitivity: the target metrics after a deliberate extrinsic error (rotation about the camera
  y axis, translation along camera x), showing what calibration accuracy is needed.
"""

from __future__ import annotations

import argparse
import datetime
import glob
import json
import math
from pathlib import Path
import sys

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ros2_ws" / "src" / "rover_perception"))
from rover_perception.colorize import colorize, intrinsics_from_camera_info, project, transform  # noqa: E402


def target_mask(image_bgr: np.ndarray, colour: str) -> np.ndarray:
    if colour != "red":
        raise SystemExit(f"unsupported target colour {colour}")
    b, g, r = (image_bgr[..., i].astype(int) for i in range(3))
    return (r > 120) & (r > 2 * g) & (r > 2 * b)


def is_target_rgb(rgb: np.ndarray) -> np.ndarray:
    rgb = rgb.astype(np.int64)
    r, g, b = (rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255
    return (r > 120) & (r > 2 * g) & (r > 2 * b)


def box_and_surround(points: np.ndarray, center: np.ndarray, half: np.ndarray, tolerance: float,
                     surround: float) -> tuple[np.ndarray, np.ndarray]:
    offset = points - center
    near_box = np.all(np.abs(offset) <= half + tolerance, axis=1)
    above_ground = offset[:, 2] >= -half[2] + tolerance
    box = near_box & above_ground
    # Surround: the ground and anything else beside/in front of the box, where colour can bleed.
    beside = np.all(np.abs(offset[:, :2]) <= half[:2] + surround, axis=1)
    height = (offset[:, 2] >= -half[2] - 0.2) & (offset[:, 2] <= half[2] + surround)
    around = beside & height & ~box
    return box, around


def perturb(l2c: np.ndarray, yaw_deg: float, shift_m: float) -> np.ndarray:
    angle = math.radians(yaw_deg)
    delta = np.eye(4)
    delta[:3, :3] = [[math.cos(angle), 0, math.sin(angle)], [0, 1, 0], [-math.sin(angle), 0, math.cos(angle)]]
    delta[0, 3] = shift_m
    return delta @ l2c


def stats(values) -> dict:
    values = np.asarray(values, dtype=float)
    if values.size == 0:
        return {"n": 0}
    return {"n": int(values.size), "mean": round(float(values.mean()), 3), "p50": round(float(np.percentile(values, 50)), 3),
            "p95": round(float(np.percentile(values, 95)), 3), "max": round(float(values.max()), 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("recordings", type=Path)
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--target-center", type=float, nargs=3, help="box centre in base_link (m)")
    parser.add_argument("--target-size", type=float, nargs=3, help="box size (m)")
    parser.add_argument("--target-colour", default="red")
    parser.add_argument("--surface-tolerance", type=float, default=0.05, help="max distance of a box point from the box (m)")
    parser.add_argument("--surround", type=float, default=1.0, help="surround band around the box (m)")
    parser.add_argument("--perturb", nargs="*", default=["0:0", "0.5:0", "1:0", "2:0", "0:0.02", "0:0.05", "0:0.10"],
                        help="yaw_deg:shift_m pairs applied to lidar->camera")
    args = parser.parse_args()

    files = sorted(glob.glob(str(args.recordings / "scan_*.npz")))
    if not files:
        raise SystemExit("no recordings")
    offsets, coverage = [], []
    target = {p: {"box_coloured": 0, "box_red": 0, "surround_coloured": 0, "surround_red": 0, "projected": 0,
                  "on_target_pixels": 0, "pixel_distance": []} for p in args.perturb}
    for path in files:
        rec = np.load(path, allow_pickle=False)
        intr = intrinsics_from_camera_info(int(rec["size"][0]), int(rec["size"][1]), rec["k"].tolist(),
                                           rec["d"].tolist(), str(rec["model"]))
        offsets.append(abs(int(rec["image_ns"]) - int(rec["scan_ns"])) / 1e6)
        base = colorize(rec["points"], rec["l2c"], rec["l2m"], rec["image"], intr)
        coverage.append({"points": len(rec["points"]), "in_front": base.in_front, "in_image": base.in_image,
                         "visible": base.visible})
        if not args.target_center:
            continue
        mask = target_mask(rec["image"], args.target_colour)
        distance = cv2.distanceTransform((~mask).astype(np.uint8), cv2.DIST_L2, 5)
        half, center = np.asarray(args.target_size) / 2, np.asarray(args.target_center)
        box_raw, _ = box_and_surround(transform(rec["l2b"], rec["points"]), center, half, args.surface_tolerance, args.surround)
        map_to_base = rec["l2b"] @ np.linalg.inv(rec["l2m"])
        for spec in args.perturb:
            yaw, shift = (float(v) for v in spec.split(":"))
            l2c = perturb(rec["l2c"], yaw, shift)
            entry = target[spec]
            uv, inside = project(transform(l2c, rec["points"][box_raw]), intr, 0.1)
            px = uv[inside].astype(int)
            entry["projected"] += int(inside.sum())
            entry["on_target_pixels"] += int(mask[px[:, 1], px[:, 0]].sum())
            entry["pixel_distance"] += distance[px[:, 1], px[:, 0]].tolist()
            coloured = colorize(rec["points"], l2c, rec["l2m"], rec["image"], intr)
            box, around = box_and_surround(transform(map_to_base, coloured.points_map.astype(float)), center, half,
                                           args.surface_tolerance, args.surround)
            red = is_target_rgb(coloured.rgb)
            entry["box_coloured"] += int(box.sum())
            entry["box_red"] += int((red & box).sum())
            entry["surround_coloured"] += int(around.sum())
            entry["surround_red"] += int((red & around).sum())

    totals = {k: int(sum(c[k] for c in coverage)) for k in ("points", "in_front", "in_image", "visible")}
    result = {
        "experiment": args.experiment,
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "scans": len(files),
        "timing_offset_ms": stats(offsets),
        "coverage": {**totals, "visible_share_of_scan": round(totals["visible"] / max(totals["points"], 1), 4),
                     "visible_share_of_in_image": round(totals["visible"] / max(totals["in_image"], 1), 4),
                     "visible_points_per_scan": stats([c["visible"] for c in coverage])},
    }
    if args.target_center:
        result["target"] = {"center_base_link_m": args.target_center, "size_m": args.target_size,
                            "colour": args.target_colour, "surface_tolerance_m": args.surface_tolerance,
                            "surround_m": args.surround, "by_perturbation": {}}
        for spec, entry in target.items():
            result["target"]["by_perturbation"][spec] = {
                "box_points_coloured": entry["box_coloured"],
                "box_recall_as_target": round(entry["box_red"] / max(entry["box_coloured"], 1), 4),
                "surround_points_coloured": entry["surround_coloured"],
                "surround_bleed_as_target": round(entry["surround_red"] / max(entry["surround_coloured"], 1), 4),
                "box_points_projected": entry["projected"],
                "on_target_pixel_share": round(entry["on_target_pixels"] / max(entry["projected"], 1), 4),
                "pixel_distance_to_target": stats(entry["pixel_distance"])}
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
