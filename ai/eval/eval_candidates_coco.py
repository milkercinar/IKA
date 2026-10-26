#!/usr/bin/env python3
"""Zero-shot COCO evaluation of candidate detectors (YOLOX, RF-DETR) on a dataset split.

Same protocol as eval_torchvision_coco.py: model COCO class names are mapped to
`classes.yaml` source names, other classes are dropped, at most 100 detections
per image are kept by score, and pycocotools COCOeval (bbox) is reported with
per-class AP plus desktop latency/VRAM. Candidate packages are NOT part of the
team image; see ai/eval/requirements-exp-ai-002.lock.txt and the EXP_AI_002 record.

Backends:
  yolox   needs the YOLOX source tree on PYTHONPATH and --weights <yolox_s.pth>
  rfdetr  needs the `rfdetr` package; weights are downloaded/MD5-checked by rfdetr into RF_HOME
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
from pathlib import Path
import platform
import sys
import time

import numpy as np
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval
import torch
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_torchvision_coco import STAT_NAMES, git_state, per_class_ap, sha256_file  # noqa: E402

MAX_DETECTIONS = 100


class YoloxBackend:
    license_code = "Apache-2.0 (Megvii YOLOX)"

    def __init__(self, variant: str, weights: Path, device: torch.device):
        from yolox.data.data_augment import ValTransform
        from yolox.data.datasets import COCO_CLASSES
        from yolox.exp import get_exp
        from yolox.utils import postprocess

        self.exp = get_exp(None, variant)
        self.model = self.exp.get_model().eval().to(device)
        checkpoint = torch.load(weights, map_location="cpu", weights_only=False)
        self.model.load_state_dict(checkpoint["model"])
        self.transform = ValTransform(legacy=False)
        self.postprocess = postprocess
        self.class_names = list(COCO_CLASSES)
        self.device = device
        self.settings = {"variant": variant, "test_size": list(self.exp.test_size),
                         "test_conf": self.exp.test_conf, "nms_threshold": self.exp.nmsthre}
        self.params = sum(p.numel() for p in self.model.parameters())

    def predict(self, image_bgr: np.ndarray):
        height, width = image_bgr.shape[:2]
        ratio = min(self.exp.test_size[0] / height, self.exp.test_size[1] / width)
        tensor, _ = self.transform(image_bgr, None, self.exp.test_size)
        tensor = torch.from_numpy(tensor).unsqueeze(0).float().to(self.device)
        output = self.postprocess(self.model(tensor), self.exp.num_classes, self.exp.test_conf,
                                  self.exp.nmsthre, class_agnostic=False)[0]
        if output is None:
            return []
        output = output.cpu().numpy()
        boxes = output[:, 0:4] / ratio
        scores = output[:, 4] * output[:, 5]
        return [(self.class_names[int(c)], b, float(s)) for b, s, c in zip(boxes, scores, output[:, 6])]


class RfdetrBackend:
    license_code = "Apache-2.0 (Roboflow RF-DETR Nano/Small)"

    def __init__(self, variant: str, weights: Path | None, device: torch.device):
        import rfdetr
        from rfdetr.assets.coco_classes import COCO_CLASSES

        model_class = {"nano": rfdetr.RFDETRNano, "small": rfdetr.RFDETRSmall}[variant]
        self.model = model_class(device=str(device)) if weights is None else model_class(
            pretrain_weights=str(weights), device=str(device))
        if weights is None:
            self.class_names = COCO_CLASSES  # dict: COCO category id -> name
        else:
            # Fine-tuned checkpoints predict contiguous indices into their stored class_names list.
            self.class_names = dict(enumerate(self.model.class_names))
        self.settings = {"variant": variant, "resolution": self.model.model_config.resolution,
                         "num_select": self.model.model_config.num_select, "threshold": 0.0,
                         "rfdetr_version": getattr(rfdetr, "__version__", "1.11.2")}
        self.params = None

    def predict(self, image_bgr: np.ndarray):
        detections = self.model.predict(image_bgr[:, :, ::-1].copy(), threshold=0.0)
        return [(self.class_names.get(int(c)), b, float(s))
                for b, s, c in zip(detections.xyxy, detections.confidence, detections.class_id)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--backend", required=True, choices=["yolox", "rfdetr"])
    parser.add_argument("--variant", required=True, help="yolox: yolox-s; rfdetr: nano|small")
    parser.add_argument("--weights", type=Path, help="checkpoint path (required for yolox)")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--split", default="test", choices=["train", "val", "test"])
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--data-root", default=os.environ.get("IKA_DATA_ROOT", "~/ika_data"))
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    parser.add_argument("--warmup", type=int, default=10)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    import cv2

    repo = Path(__file__).resolve().parents[2]
    root = Path(args.data_root).expanduser()
    definition = args.dataset.resolve()
    config = yaml.safe_load((definition / "build_config.yaml").read_text(encoding="utf-8"))
    classes = yaml.safe_load((definition / "metadata" / "classes.yaml").read_text(encoding="utf-8"))["classes"]
    name_to_dataset = {item["source"]["category_name"]: item["id"] for item in classes}
    dataset_dir = root / config["output"]["dataset_dir"]
    annotation_path = dataset_dir / "annotated" / f"{args.split}.json"
    image_dir = dataset_dir / "raw" / "images"

    device = torch.device(args.device)
    if args.backend == "yolox":
        if args.weights is None:
            raise SystemExit("--weights is required for yolox")
        backend = YoloxBackend(args.variant, args.weights, device)
    else:
        backend = RfdetrBackend(args.variant, args.weights, device)

    coco_gt = COCO(str(annotation_path))
    image_ids = sorted(coco_gt.getImgIds())[: args.limit or None]
    detections, latencies_ms = [], []
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)
    with torch.inference_mode():
        for position, image_id in enumerate(image_ids):
            info = coco_gt.loadImgs(image_id)[0]
            if device.type == "cuda":
                torch.cuda.synchronize(device)
            start = time.perf_counter()
            image = cv2.imread(str(image_dir / info["file_name"]), cv2.IMREAD_COLOR)
            predictions = backend.predict(image)
            if device.type == "cuda":
                torch.cuda.synchronize(device)
            elapsed = (time.perf_counter() - start) * 1000.0
            if position >= args.warmup:
                latencies_ms.append(elapsed)
            kept = sorted(((name_to_dataset[n], b, s) for n, b, s in predictions if n in name_to_dataset),
                          key=lambda item: -item[2])[:MAX_DETECTIONS]
            for category, box, score in kept:
                x1, y1, x2, y2 = (float(v) for v in box)
                detections.append({"image_id": image_id, "category_id": category,
                                   "bbox": [round(x1, 2), round(y1, 2), round(x2 - x1, 2), round(y2 - y1, 2)],
                                   "score": round(score, 5)})

    tag = f"{args.backend}-{args.variant}"
    out_dir = root / "experiments" / args.experiment / tag
    out_dir.mkdir(parents=True, exist_ok=True)
    detections_path = out_dir / f"detections_{args.split}.json"
    detections_path.write_text(json.dumps(detections, separators=(",", ":")), encoding="utf-8")
    evaluator = COCOeval(coco_gt, coco_gt.loadRes(str(detections_path)), "bbox")
    evaluator.params.imgIds = image_ids
    evaluator.evaluate()
    evaluator.accumulate()
    evaluator.summarize()

    latency = np.array(latencies_ms) if latencies_ms else np.array([np.nan])
    weights_file = args.weights if args.weights else None
    metrics = {
        "experiment": args.experiment,
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "mode": "offline_zero_shot",
        "hardware": "none",
        "dataset": {"version": config["dataset_version"], "split": args.split, "images": len(image_ids),
                    "annotation_sha256": sha256_file(annotation_path)},
        "model": {"backend": args.backend, "license_code": backend.license_code, "settings": backend.settings,
                  "params": backend.params, "max_detections_per_image": MAX_DETECTIONS,
                  "weights_sha256": sha256_file(weights_file) if weights_file else "managed by rfdetr (MD5-checked)"},
        "metrics": {name: float(value) for name, value in zip(STAT_NAMES, evaluator.stats)},
        "per_class": per_class_ap(evaluator, coco_gt),
        "timing_desktop_baseline": {
            "note": "Laptop GPU, batch 1, includes JPEG decode + preprocess + forward + postprocess; not a Jetson result.",
            "device": args.device, "warmup_images": args.warmup,
            "latency_ms_mean": float(np.mean(latency)), "latency_ms_p50": float(np.percentile(latency, 50)),
            "latency_ms_p95": float(np.percentile(latency, 95)), "fps_mean": float(1000.0 / np.mean(latency)),
            "peak_vram_mb": round(torch.cuda.max_memory_allocated(device) / 2**20, 1) if device.type == "cuda" else None,
        },
        "environment": {"python": platform.python_version(), "torch": torch.__version__,
                        "gpu": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
                        "git": git_state(repo)},
        "artifacts": {"detections": str(detections_path), "detections_sha256": sha256_file(detections_path),
                      "detections_count": len(detections)},
    }
    (out_dir / f"metrics_{args.split}.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: metrics[k] for k in ("metrics", "per_class", "timing_desktop_baseline")}, indent=2))


if __name__ == "__main__":
    main()
