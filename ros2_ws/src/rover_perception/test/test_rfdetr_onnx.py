"""Unit tests for the shared RF-DETR ONNX pre/post-processing (no model file needed)."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rover_perception.rfdetr_onnx import MEAN, STD, postprocess, preprocess  # noqa: E402


def test_preprocess_shape_dtype_and_normalisation():
    image = np.zeros((720, 1280, 3), dtype=np.uint8)
    image[:, :] = (0, 128, 255)  # BGR
    tensor = preprocess(image, 384)
    assert tensor.shape == (1, 3, 384, 384)
    assert tensor.dtype == np.float32
    rgb = np.array([255, 128, 0], dtype=np.float32) / 255.0
    expected = (rgb - MEAN) / STD
    assert np.allclose(tensor[0, :, 10, 10], expected, atol=1e-5)


def test_postprocess_topk_query_class_and_box_scaling():
    queries, classes = 3, 91
    logits = np.full((queries, classes), -10.0, dtype=np.float32)
    logits[1, 1] = 4.0    # query 1, COCO person: highest score
    logits[2, 27] = 2.0   # query 2, COCO backpack
    boxes = np.array([[0.5, 0.5, 0.1, 0.1], [0.25, 0.5, 0.5, 1.0], [0.75, 0.25, 0.2, 0.2]], dtype=np.float32)
    detections = postprocess(boxes, logits, width=200, height=100, num_select=2)
    assert [d.category_id for d in detections] == [1, 27]
    first = detections[0]
    assert np.allclose([first.x1, first.y1, first.x2, first.y2], [0.0, 0.0, 100.0, 100.0], atol=1e-4)
    assert abs(first.score - 1.0 / (1.0 + np.exp(-4.0))) < 1e-6
    assert detections[0].score >= detections[1].score


def test_postprocess_is_stable_for_ties():
    logits = np.zeros((2, 2), dtype=np.float32)
    boxes = np.tile(np.array([[0.5, 0.5, 0.2, 0.2]], dtype=np.float32), (2, 1))
    detections = postprocess(boxes, logits, 10, 10, num_select=4)
    assert [d.category_id for d in detections] == [0, 1, 0, 1]
