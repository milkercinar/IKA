"""/perception/detections -> MQTT perception/detections data (MVP R11, AI part; pure function, no I/O).

ADR 2026-11-24 "R11/R15 Algılama" (work split): AI/Perception writes this translation and its
tests; Rover Core wires it into the Gateway (subscription, camera_info, version parameters, rate,
enable flag) and owns the Gazebo end-to-end test.

Wire format: interfaces/schemas/perception_detections.schema.json 1.0.0 (the Gateway adds the
envelope: schema_version, message_id, rover_id, timestamp). Reference payloads:
ai/samples/ground_station_v0.1/detections.jsonl, produced by the same node.

Inputs the Detection2DArray does not carry, passed by the caller:
- image width/height in pixels: from /sensors/camera/front/camera_info;
- model_version/dataset_version: the read-only parameters of /perception_detector (re-read
  when the node restarts; never hard-coded).

Rules (nothing is invented or completed):
- a message in another frame, or without image size or version labels, sends nothing (None);
- an empty array is sent as an empty `detections` list, so the operator sees "no detection"
  rather than silence;
- of several hypotheses of one detection, the highest score is used; a detection without a
  hypothesis, with an empty class or with a non-positive box size is left out;
- confidence is clamped to [0, 1]; a box centre is clamped to >= 0 (schema minimum).
"""

from __future__ import annotations

import math

SENSOR = "camera_front"                   # schema const data.source.sensor
FRAME_ID = "camera_front_optical_frame"   # schema const data.source.frame_id; topic contract frame


def _finite(*values) -> bool:
    return all(isinstance(v, (int, float)) and math.isfinite(v) for v in values)


def detections_data(msg, width_px: int, height_px: int, model_version: str, dataset_version: str) -> dict | None:
    """vision_msgs/Detection2DArray -> perception_detections `data`, or None when it must not be sent."""
    if msg.header.frame_id != FRAME_ID:
        return None
    if not all(isinstance(v, int) and not isinstance(v, bool) and v >= 1 for v in (width_px, height_px)):  # bool is an int
        return None
    if not model_version or not dataset_version:
        return None
    items = []
    for det in msg.detections:
        if not det.results:
            continue
        best = max(det.results, key=lambda r: r.hypothesis.score)
        class_id = best.hypothesis.class_id
        score = best.hypothesis.score
        cx, cy = det.bbox.center.position.x, det.bbox.center.position.y
        w, h = det.bbox.size_x, det.bbox.size_y
        if not class_id or not _finite(score, cx, cy, w, h):
            continue
        width, height = round(float(w), 2), round(float(h), 2)
        if width <= 0 or height <= 0:   # also a positive size that rounds to 0 (schema: > 0)
            continue
        items.append({
            "class_id": class_id,
            "confidence": round(min(max(float(score), 0.0), 1.0), 4),
            "bbox_px": {"center_x": round(max(float(cx), 0.0), 2), "center_y": round(max(float(cy), 0.0), 2),
                        "width": width, "height": height},
        })
    return {
        "source": {"sensor": SENSOR, "frame_id": FRAME_ID,
                   "model_version": model_version, "dataset_version": dataset_version},
        "image": {"width_px": width_px, "height_px": height_px},
        "detections": items,
    }
