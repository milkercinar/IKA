"""RF-DETR ONNX inference without the rfdetr package (shared by the ROS node and offline evaluation).

Pre-processing: BGR uint8 -> RGB float [0, 1] -> bilinear resize to the square model
input (no letterbox) -> ImageNet mean/std. Post-processing: sigmoid over the
[queries, classes] logits, stable top-k over the flattened scores, normalised
cxcywh -> xyxy pixels in the original image. Logit indices are COCO category ids.
Equivalence with PyTorch RF-DETR was measured in ai/experiments/EXP_AI_004.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path

import cv2
import numpy as np

MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


@dataclass(frozen=True)
class Detection:
    category_id: int  # model logit index (COCO category id for COCO weights)
    x1: float
    y1: float
    x2: float
    y2: float
    score: float


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def preprocess(image_bgr: np.ndarray, size: int) -> np.ndarray:
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    resized = cv2.resize(rgb, (size, size), interpolation=cv2.INTER_LINEAR)
    return ((resized - MEAN) / STD).transpose(2, 0, 1)[None].astype(np.float32)


def postprocess(boxes: np.ndarray, logits: np.ndarray, width: int, height: int, num_select: int) -> list[Detection]:
    """boxes [Q,4] normalised cxcywh, logits [Q,C] -> detections sorted by descending score."""
    scores = 1.0 / (1.0 + np.exp(-logits))
    flat = scores.reshape(-1)
    order = np.argsort(-flat, kind="stable")[: min(num_select, flat.size)]
    queries, labels = np.divmod(order, logits.shape[1])
    cx, cy, w, h = boxes[queries].T
    xyxy = np.stack([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], axis=1) * [width, height, width, height]
    return [Detection(int(c), float(b[0]), float(b[1]), float(b[2]), float(b[3]), float(s))
            for c, b, s in zip(labels.tolist(), xyxy, flat[order].tolist())]


class RfdetrOnnxDetector:
    """Thin onnxruntime wrapper; CPU provider unless another available provider is requested."""

    def __init__(self, model_path: str | Path, num_select: int = 300, providers: list[str] | None = None,
                 intra_op_threads: int = 0):
        import onnxruntime as ort

        options = ort.SessionOptions()
        if intra_op_threads:
            options.intra_op_num_threads = intra_op_threads
        self.session = ort.InferenceSession(str(model_path), options,
                                            providers=providers or ["CPUExecutionProvider"])
        self.input = self.session.get_inputs()[0]
        self.size = int(self.input.shape[2])
        self.output_names = [o.name for o in self.session.get_outputs()]
        self.num_select = num_select
        self.model_sha256 = sha256_file(model_path)

    def raw(self, tensor: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        boxes, logits = self.session.run(self.output_names, {self.input.name: tensor})
        return boxes, logits

    def detect(self, image_bgr: np.ndarray) -> list[Detection]:
        height, width = image_bgr.shape[:2]
        boxes, logits = self.raw(preprocess(image_bgr, self.size))
        return postprocess(boxes[0], logits[0], width, height, self.num_select)
