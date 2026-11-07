#!/usr/bin/env python3
"""Precision / recall / F1 at fixed score thresholds from saved COCO-format detections.

AP summarises the whole score range; the ROS node publishes only detections with
score >= score_threshold. This reports what that operating point means on a split.

Matching per image and class: detections sorted by score, each greedily matched to the
unmatched non-crowd ground truth with the highest IoU >= --iou (TP), else FP. A
detection that only overlaps a crowd region (IoA >= --iou) is ignored, not counted as
FP. Unmatched non-crowd ground truth is FN. No model is run.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import datetime
import hashlib
import json
from pathlib import Path

import numpy as np
import yaml


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def overlap(dets: np.ndarray, gts: np.ndarray, crowd: bool) -> np.ndarray:
    """IoU (or IoA over the detection when crowd) between xywh boxes, shape [len(dets), len(gts)]."""
    if len(dets) == 0 or len(gts) == 0:
        return np.zeros((len(dets), len(gts)))
    dx1, dy1 = dets[:, 0:1], dets[:, 1:2]
    dx2, dy2 = dx1 + dets[:, 2:3], dy1 + dets[:, 3:4]
    gx1, gy1 = gts[:, 0], gts[:, 1]
    gx2, gy2 = gx1 + gts[:, 2], gy1 + gts[:, 3]
    inter = np.clip(np.minimum(dx2, gx2) - np.maximum(dx1, gx1), 0, None) * \
        np.clip(np.minimum(dy2, gy2) - np.maximum(dy1, gy1), 0, None)
    det_area = dets[:, 2:3] * dets[:, 3:4]
    if crowd:
        return inter / np.maximum(det_area, 1e-9)
    return inter / np.maximum(det_area + gts[:, 2] * gts[:, 3] - inter, 1e-9)


def count(gt_by_key: dict, det_by_key: dict, threshold: float, iou: float) -> tuple[int, int, int]:
    tp = fp = fn = 0
    for key in set(gt_by_key) | set(det_by_key):
        gts = gt_by_key.get(key, [])
        normal = np.array([g["bbox"] for g in gts if not g["iscrowd"]], dtype=float).reshape(-1, 4)
        crowd = np.array([g["bbox"] for g in gts if g["iscrowd"]], dtype=float).reshape(-1, 4)
        dets = sorted((d for d in det_by_key.get(key, []) if d["score"] >= threshold), key=lambda d: -d["score"])
        boxes = np.array([d["bbox"] for d in dets], dtype=float).reshape(-1, 4)
        ious, ioas = overlap(boxes, normal, False), overlap(boxes, crowd, True)
        matched = np.zeros(len(normal), dtype=bool)
        for i in range(len(dets)):
            candidates = np.where(~matched & (ious[i] >= iou))[0] if len(normal) else []
            if len(candidates):
                matched[candidates[np.argmax(ious[i, candidates])]] = True
                tp += 1
            elif len(crowd) and ioas[i].max() >= iou:
                continue
            else:
                fp += 1
        fn += int((~matched).sum())
    return tp, fp, fn


def ratios(tp: int, fp: int, fn: int) -> dict:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gt", type=Path, required=True, help="COCO ground-truth JSON of the split")
    parser.add_argument("--detections", type=Path, required=True, help="COCO results JSON (saved by an evaluator)")
    parser.add_argument("--classes", type=Path, required=True, help="dataset classes.yaml")
    parser.add_argument("--thresholds", type=float, nargs="+", default=[0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7])
    parser.add_argument("--iou", type=float, default=0.5)
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    # Saved dataset/evaluator JSON use the dataset category ids (classes.yaml `id`), not COCO source ids.
    classes = {int(c["id"]): c["class_id"] for c in yaml.safe_load(args.classes.read_text())["classes"]}
    gt = json.loads(args.gt.read_text(encoding="utf-8"))
    gt_by_key = defaultdict(list)
    for ann in gt["annotations"]:
        if ann["category_id"] in classes:
            gt_by_key[(ann["image_id"], ann["category_id"])].append(ann)
    det_by_key = defaultdict(list)
    for det in json.loads(args.detections.read_text(encoding="utf-8")):
        if det["category_id"] in classes:
            det_by_key[(det["image_id"], det["category_id"])].append(det)

    rows = []
    for threshold in args.thresholds:
        per_class, total = {}, [0, 0, 0]
        for category_id, name in classes.items():
            gt_c = {k: v for k, v in gt_by_key.items() if k[1] == category_id}
            det_c = {k: v for k, v in det_by_key.items() if k[1] == category_id}
            counts = count(gt_c, det_c, threshold, args.iou)
            per_class[name] = ratios(*counts)
            total = [a + b for a, b in zip(total, counts)]
        rows.append({"score_threshold": threshold, "micro": ratios(*total), "per_class": per_class})
        print(f"{threshold:.2f}  " + "  ".join(f"{n}: P {r['precision']:.3f} R {r['recall']:.3f}"
                                                for n, r in per_class.items())
              + f"  | micro P {rows[-1]['micro']['precision']:.3f} R {rows[-1]['micro']['recall']:.3f} F1 {rows[-1]['micro']['f1']:.3f}")

    result = {
        "experiment": args.experiment,
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "matching": {"iou": args.iou, "rule": "greedy per image/class by score; crowd-only overlaps ignored"},
        "inputs": {"gt": str(args.gt), "gt_sha256": sha256_file(args.gt),
                   "detections": str(args.detections), "detections_sha256": sha256_file(args.detections)},
        "images": len(gt["images"]),
        "rows": rows,
    }
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
