#!/usr/bin/env python3
"""Evaluate an exported RF-DETR ONNX model with onnxruntime, without importing rfdetr.

Pre/post-processing is the shared module ros2_ws/src/rover_perception/rover_perception/rfdetr_onnx.py
(also used by the ROS detection node): RGB float [0,1] -> bilinear resize to the square model input (no
letterbox) -> ImageNet normalisation; sigmoid over [queries, classes] logits, top-k
over the flattened scores, cxcywh (normalised) -> xyxy pixels. Logit indices are COCO
category ids and are mapped through `classes.yaml` `source.category_id`.

With --compare-torch N the first N test images are also run through the PyTorch
RF-DETR model on the identical input tensor and raw outputs are compared (needs rfdetr).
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

import cv2
import numpy as np
import onnxruntime as ort
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ros2_ws" / "src" / "rover_perception"))
from eval_torchvision_coco import STAT_NAMES, git_state, per_class_ap, sha256_file  # noqa: E402
from rover_perception.model_card import load_card  # noqa: E402
from rover_perception.rfdetr_onnx import postprocess as _postprocess, preprocess  # noqa: E402

MAX_DETECTIONS = 100
COMPARE_SCORE = 0.5


def iou(a: np.ndarray, b: np.ndarray) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def match_confident(reference, candidate, threshold: float) -> dict:
    """Match reference detections with score >= threshold to same-class candidate detections."""
    confident = [r for r in reference if r[2] >= threshold]
    pool = [c for c in candidate if c[2] >= threshold * 0.5]
    ious, score_diffs, unmatched = [], [], 0
    for label, box, score in confident:
        same = [(iou(np.asarray(box), np.asarray(b)), s) for c, b, s in pool if c == label]
        best = max(same, default=(0.0, 0.0))
        if best[0] < 0.5:
            unmatched += 1
        else:
            ious.append(best[0])
            score_diffs.append(abs(best[1] - score))
    return {"confident": len(confident), "unmatched": unmatched,
            "min_iou": min(ious, default=None), "max_score_diff": max(score_diffs, default=None)}


def postprocess(boxes: np.ndarray, logits: np.ndarray, width: int, height: int, num_select: int):
    """Tuple view of the shared post-processing: (category_id, xyxy, score)."""
    return [(d.category_id, np.array([d.x1, d.y1, d.x2, d.y2]), d.score)
            for d in _postprocess(boxes, logits, width, height, num_select)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--onnx", type=Path, required=True)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--split", default="test", choices=["train", "val", "test"])
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--tag", default="onnx-cpu")
    parser.add_argument("--num-select", type=int, default=300)
    parser.add_argument("--threads", type=int, default=0, help="onnxruntime intra-op threads (0 = default)")
    parser.add_argument("--data-root", default=os.environ.get("IKA_DATA_ROOT", "~/ika_data"))
    parser.add_argument("--warmup", type=int, default=10)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--compare-torch", type=int, default=0, help="compare raw outputs with PyTorch on N images")
    parser.add_argument("--model-card", type=Path, help="ai/models/<model_version>.yaml; default: COCO ids from classes.yaml")
    parser.add_argument("--torch-weights", type=Path, help="checkpoint for --compare-torch (default: COCO weights)")
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[2]
    root = Path(args.data_root).expanduser()
    config = yaml.safe_load((args.dataset / "build_config.yaml").read_text(encoding="utf-8"))
    classes = yaml.safe_load((args.dataset / "metadata" / "classes.yaml").read_text(encoding="utf-8"))["classes"]
    if args.model_card:
        card = load_card(args.model_card)
        if sha256_file(args.onnx) != card["onnx_sha256"]:
            raise SystemExit(f"{args.onnx} sha256 does not match {args.model_card}")
        name_to_dataset = {item["class_id"]: item["id"] for item in classes}
        source_to_dataset = {index: name_to_dataset[name] for index, name in card["logit_index_to_class"].items()}
    else:
        source_to_dataset = {item["source"]["category_id"]: item["id"] for item in classes}
    dataset_dir = root / config["output"]["dataset_dir"]
    annotation_path = dataset_dir / "annotated" / f"{args.split}.json"
    image_dir = dataset_dir / "raw" / "images"

    options = ort.SessionOptions()
    if args.threads:
        options.intra_op_num_threads = args.threads
    session = ort.InferenceSession(str(args.onnx), options, providers=["CPUExecutionProvider"])
    input_meta = session.get_inputs()[0]
    size = int(input_meta.shape[2])
    output_names = [o.name for o in session.get_outputs()]

    coco_gt = COCO(str(annotation_path))
    image_ids = sorted(coco_gt.getImgIds())[: args.limit or None]

    torch_model = None
    comparison = []
    if args.compare_torch:
        import rfdetr
        import torch
        wrapper = rfdetr.RFDETRNano(pretrain_weights=str(args.torch_weights)) if args.torch_weights else rfdetr.RFDETRNano()
        torch_model = wrapper.model.model.eval().to("cpu")

    detections, latencies_ms = [], []
    for position, image_id in enumerate(image_ids):
        info = coco_gt.loadImgs(image_id)[0]
        start = time.perf_counter()
        image = cv2.imread(str(image_dir / info["file_name"]), cv2.IMREAD_COLOR)
        tensor = preprocess(image, size)
        boxes, logits = session.run(output_names, {input_meta.name: tensor})
        predictions = postprocess(boxes[0], logits[0], info["width"], info["height"], args.num_select)
        elapsed = (time.perf_counter() - start) * 1000.0
        if position >= args.warmup:
            latencies_ms.append(elapsed)
        kept = [(source_to_dataset[c], b, s) for c, b, s in predictions if c in source_to_dataset][:MAX_DETECTIONS]
        for category, box, score in kept:
            x1, y1, x2, y2 = (float(v) for v in box)
            detections.append({"image_id": image_id, "category_id": category,
                               "bbox": [round(x1, 2), round(y1, 2), round(x2 - x1, 2), round(y2 - y1, 2)],
                               "score": round(score, 5)})
        if torch_model is not None and position < args.compare_torch:
            with torch.inference_mode():
                out = torch_model(torch.from_numpy(tensor))
            torch_preds = postprocess(out["pred_boxes"].numpy()[0], out["pred_logits"].numpy()[0],
                                      info["width"], info["height"], args.num_select)
            comparison.append({
                "boxes_max_abs_diff": float(np.abs(out["pred_boxes"].numpy() - boxes).max()),
                "logits_max_abs_diff": float(np.abs(out["pred_logits"].numpy() - logits).max()),
                "top1_query_equal": bool(np.argmax(out["pred_logits"].numpy().max(-1)) == np.argmax(logits.max(-1))),
                **match_confident(torch_preds, predictions, COMPARE_SCORE),
            })

    out_dir = root / "experiments" / args.experiment / args.tag
    out_dir.mkdir(parents=True, exist_ok=True)
    detections_path = out_dir / f"detections_{args.split}.json"
    detections_path.write_text(json.dumps(detections, separators=(",", ":")), encoding="utf-8")
    evaluator = COCOeval(coco_gt, coco_gt.loadRes(str(detections_path)), "bbox")
    evaluator.params.imgIds = image_ids
    evaluator.evaluate()
    evaluator.accumulate()
    evaluator.summarize()

    latency = np.array(latencies_ms) if latencies_ms else np.array([np.nan])
    metrics = {
        "experiment": args.experiment,
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "mode": "offline_onnxruntime", "hardware": "none",
        "dataset": {"version": config["dataset_version"], "split": args.split, "images": len(image_ids),
                    "annotation_sha256": sha256_file(annotation_path)},
        "model": {"onnx": str(args.onnx), "onnx_sha256": sha256_file(args.onnx), "input": [input_meta.name, input_meta.shape],
                  "outputs": output_names, "num_select": args.num_select, "max_detections_per_image": MAX_DETECTIONS},
        "metrics": {name: float(value) for name, value in zip(STAT_NAMES, evaluator.stats)},
        "per_class": per_class_ap(evaluator, coco_gt),
        "timing_desktop_baseline": {
            "note": "Laptop CPU onnxruntime (CPUExecutionProvider), batch 1, includes JPEG decode + preprocess + inference + postprocess; not a Jetson/TensorRT result.",
            "providers": session.get_providers(), "intra_op_threads": args.threads or "default",
            "cpu": platform.processor() or platform.machine(), "logical_cpus": os.cpu_count(), "warmup_images": args.warmup,
            "latency_ms_mean": float(np.mean(latency)), "latency_ms_p50": float(np.percentile(latency, 50)),
            "latency_ms_p95": float(np.percentile(latency, 95)), "fps_mean": float(1000.0 / np.mean(latency)),
        },
        "torch_comparison": {
            "images": len(comparison),
            "boxes_max_abs_diff": max((c["boxes_max_abs_diff"] for c in comparison), default=None),
            "logits_max_abs_diff": max((c["logits_max_abs_diff"] for c in comparison), default=None),
            "top1_query_equal_all": all(c["top1_query_equal"] for c in comparison) if comparison else None,
            "images_logits_diff_gt_0_01": sum(c["logits_max_abs_diff"] > 0.01 for c in comparison),
            "confident_threshold": COMPARE_SCORE,
            "confident_detections": sum(c["confident"] for c in comparison),
            "confident_unmatched": sum(c["unmatched"] for c in comparison),
            "confident_min_iou": min((c["min_iou"] for c in comparison if c["min_iou"] is not None), default=None),
            "confident_max_score_diff": max((c["max_score_diff"] for c in comparison if c["max_score_diff"] is not None), default=None),
        },
        "environment": {"python": platform.python_version(), "onnxruntime": ort.__version__,
                        "opencv": cv2.__version__, "numpy": np.__version__, "git": git_state(repo)},
        "artifacts": {"detections": str(detections_path), "detections_sha256": sha256_file(detections_path),
                      "detections_count": len(detections)},
    }
    (out_dir / f"metrics_{args.split}.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: metrics[k] for k in ("metrics", "per_class", "timing_desktop_baseline", "torch_comparison")}, indent=2))


if __name__ == "__main__":
    main()
