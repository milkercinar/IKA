#!/usr/bin/env python3
"""Zero-shot COCO evaluation of a pretrained torchvision detector on a dataset split.

The model's COCO category names are mapped to the dataset's `classes.yaml`
source category names; detections of other categories are dropped. Metrics use
pycocotools COCOeval (bbox). Detections and metrics are written under the data
root (outside Git); a compact metrics JSON can be copied into the experiment
record.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import time

import numpy as np
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval
import torch
import torchvision
from torchvision.io import ImageReadMode, decode_image
from torchvision.models import get_model, get_model_weights
import yaml

STAT_NAMES = [
    "AP", "AP50", "AP75", "AP_small", "AP_medium", "AP_large",
    "AR1", "AR10", "AR100", "AR_small", "AR_medium", "AR_large",
]


def git_state(repo: Path) -> dict:
    def run(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True).stdout.strip()

    return {
        "commit": run("rev-parse", "HEAD"),
        "branch": run("rev-parse", "--abbrev-ref", "HEAD"),
        "dirty": bool(run("status", "--porcelain")),
    }


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def per_class_ap(evaluator: COCOeval, coco_gt: COCO) -> dict:
    precision = evaluator.eval["precision"]  # [IoU, recall, class, area, maxDets]
    names = {category["id"]: category["name"] for category in coco_gt.dataset["categories"]}
    result = {}
    for index, category_id in enumerate(evaluator.params.catIds):
        name = names[category_id]
        all_iou = precision[:, :, index, 0, -1]
        iou50 = precision[0, :, index, 0, -1]
        result[name] = {
            "AP": float(np.mean(all_iou[all_iou > -1])) if (all_iou > -1).any() else None,
            "AP50": float(np.mean(iou50[iou50 > -1])) if (iou50 > -1).any() else None,
        }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dataset", type=Path, required=True, help="dataset definition dir, e.g. ai/datasets/dataset_v0.1")
    parser.add_argument("--split", default="test", choices=["train", "val", "test"])
    parser.add_argument("--model", required=True, help="torchvision detection model name")
    parser.add_argument("--weights", default="DEFAULT")
    parser.add_argument("--experiment", required=True, help="experiment id, e.g. EXP_AI_001")
    parser.add_argument("--data-root", default=os.environ.get("IKA_DATA_ROOT", "~/ika_data"))
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    parser.add_argument("--warmup", type=int, default=10)
    parser.add_argument("--limit", type=int, default=0, help="evaluate only the first N images (smoke test)")
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[2]
    root = Path(args.data_root).expanduser()
    definition = args.dataset.resolve()
    config = yaml.safe_load((definition / "build_config.yaml").read_text(encoding="utf-8"))
    classes = yaml.safe_load((definition / "metadata" / "classes.yaml").read_text(encoding="utf-8"))["classes"]
    dataset_dir = root / config["output"]["dataset_dir"]
    annotation_path = dataset_dir / "annotated" / f"{args.split}.json"
    image_dir = dataset_dir / "raw" / "images"

    weights_enum = get_model_weights(args.model)
    weights = weights_enum.DEFAULT if args.weights == "DEFAULT" else weights_enum[args.weights]
    model_categories = weights.meta["categories"]
    source_to_dataset = {item["source"]["category_name"]: item["id"] for item in classes}
    label_map = {index: source_to_dataset[name] for index, name in enumerate(model_categories) if name in source_to_dataset}
    missing = set(source_to_dataset) - {model_categories[i] for i in label_map}
    if missing:
        raise SystemExit(f"model cannot predict dataset classes: {sorted(missing)}")

    device = torch.device(args.device)
    model = get_model(args.model, weights=weights).eval().to(device)
    preprocess = weights.transforms()

    coco_gt = COCO(str(annotation_path))
    image_ids = sorted(coco_gt.getImgIds())
    if args.limit:
        image_ids = image_ids[: args.limit]

    detections, latencies_ms = [], []
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)
    with torch.inference_mode():
        for position, image_id in enumerate(image_ids):
            info = coco_gt.loadImgs(image_id)[0]
            if device.type == "cuda":
                torch.cuda.synchronize(device)
            start = time.perf_counter()
            image = decode_image(str(image_dir / info["file_name"]), mode=ImageReadMode.RGB)
            output = model([preprocess(image).to(device)])[0]
            if device.type == "cuda":
                torch.cuda.synchronize(device)
            elapsed = (time.perf_counter() - start) * 1000.0
            if position >= args.warmup:
                latencies_ms.append(elapsed)
            boxes = output["boxes"].cpu().numpy()
            for box, label, score in zip(boxes, output["labels"].cpu().tolist(), output["scores"].cpu().tolist()):
                category = label_map.get(label)
                if category is None:
                    continue
                x1, y1, x2, y2 = (float(v) for v in box)
                detections.append({
                    "image_id": image_id,
                    "category_id": category,
                    "bbox": [round(x1, 2), round(y1, 2), round(x2 - x1, 2), round(y2 - y1, 2)],
                    "score": round(float(score), 5),
                })

    out_dir = root / "experiments" / args.experiment / args.model
    out_dir.mkdir(parents=True, exist_ok=True)
    detections_path = out_dir / f"detections_{args.split}.json"
    detections_path.write_text(json.dumps(detections, separators=(",", ":")), encoding="utf-8")

    evaluator = COCOeval(coco_gt, coco_gt.loadRes(str(detections_path)) if detections else COCO(), "bbox")
    evaluator.params.imgIds = image_ids
    evaluator.evaluate()
    evaluator.accumulate()
    evaluator.summarize()

    latency = np.array(latencies_ms) if latencies_ms else np.array([np.nan])
    metrics = {
        "experiment": args.experiment,
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "mode": "offline_zero_shot",
        "hardware": "none",
        "dataset": {"version": config["dataset_version"], "split": args.split, "images": len(image_ids),
                    "annotation_sha256": sha256_file(annotation_path)},
        "model": {"name": args.model, "weights": weights.name, "license_code": "BSD-3-Clause (torchvision)",
                  "params": weights.meta.get("num_params"), "reported_coco_val2017_box_map": weights.meta.get("_metrics", {}).get("COCO-val2017", {}).get("box_map"),
                  "label_map": {model_categories[k]: v for k, v in label_map.items()}},
        "metrics": {name: float(value) for name, value in zip(STAT_NAMES, evaluator.stats)},
        "per_class": per_class_ap(evaluator, coco_gt),
        "timing_desktop_baseline": {
            "note": "Laptop GPU, batch 1, includes JPEG decode + preprocess + forward + postprocess; not a Jetson result.",
            "device": args.device, "warmup_images": args.warmup,
            "latency_ms_mean": float(np.mean(latency)), "latency_ms_p50": float(np.percentile(latency, 50)),
            "latency_ms_p95": float(np.percentile(latency, 95)), "fps_mean": float(1000.0 / np.mean(latency)),
            "peak_vram_mb": round(torch.cuda.max_memory_allocated(device) / 2**20, 1) if device.type == "cuda" else None,
        },
        "environment": {
            "python": platform.python_version(), "torch": torch.__version__, "torchvision": torchvision.__version__,
            "gpu": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
            "git": git_state(repo),
        },
        "artifacts": {"detections": str(detections_path), "detections_sha256": sha256_file(detections_path),
                      "detections_count": len(detections)},
    }
    (out_dir / f"metrics_{args.split}.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: metrics[k] for k in ("metrics", "per_class", "timing_desktop_baseline")}, indent=2))


if __name__ == "__main__":
    main()
