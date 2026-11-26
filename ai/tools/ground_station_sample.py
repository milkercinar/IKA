"""Helpers for the Ground Station sample package (MVP I11): MQTT detection payloads and PLY clouds.

Pure Python (struct only), so the host-side validator can read the files without numpy. The
payload builder follows interfaces/schemas/perception_detections.schema.json 1.0.0 exactly; the
PLY files are binary little-endian with x, y, z (float32, metres, `map` frame, z up) and red,
green, blue (uchar), a layout most viewers (CloudCompare, MeshLab, three.js PLYLoader) read.
"""

from __future__ import annotations

import datetime
import struct
import uuid

PLY_FIELDS = "property float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\n"
RECORD = struct.Struct("<fffBBB")


def detection_payload(detections, width_px: int, height_px: int, model_version: str, dataset_version: str,
                      rover_id: str, when: datetime.datetime, message_id: str | None = None) -> dict:
    """detections: iterable of (class_id, confidence, center_x, center_y, width, height) in image pixels."""
    return {
        "schema_version": "1.0.0",
        "message_id": message_id or str(uuid.uuid4()),
        "rover_id": rover_id,
        "timestamp": when.astimezone(datetime.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "data": {
            "source": {"sensor": "camera_front", "frame_id": "camera_front_optical_frame",
                       "model_version": model_version, "dataset_version": dataset_version},
            "image": {"width_px": int(width_px), "height_px": int(height_px)},
            "detections": [
                {"class_id": c, "confidence": round(float(s), 4),
                 "bbox_px": {"center_x": round(max(0.0, float(cx)), 2), "center_y": round(max(0.0, float(cy)), 2),
                             "width": round(float(w), 2), "height": round(float(h), 2)}}
                for c, s, cx, cy, w, h in detections
            ],
        },
    }


def write_ply(path, points, colours) -> int:
    """points: iterable of (x, y, z); colours: iterable of packed 0x00RRGGBB ints. Returns the count."""
    rows = [RECORD.pack(float(x), float(y), float(z), (int(c) >> 16) & 255, (int(c) >> 8) & 255, int(c) & 255)
            for (x, y, z), c in zip(points, colours)]
    header = f"ply\nformat binary_little_endian 1.0\ncomment IKA simulated sample (Gazebo), frame map, metres\nelement vertex {len(rows)}\n{PLY_FIELDS}end_header\n"
    with open(path, "wb") as stream:
        stream.write(header.encode("ascii"))
        stream.write(b"".join(rows))
    return len(rows)


def read_ply(path) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]], list[str]]:
    """Read a PLY written by write_ply: (points, rgb triples, comment lines)."""
    with open(path, "rb") as stream:
        data = stream.read()
    end = data.index(b"end_header\n") + len(b"end_header\n")
    header = data[:end].decode("ascii").splitlines()
    if header[1] != "format binary_little_endian 1.0" or "".join(l + "\n" for l in header if l.startswith("property")) != PLY_FIELDS:
        raise ValueError(f"{path}: unexpected PLY layout")
    count = int(next(l for l in header if l.startswith("element vertex")).split()[-1])
    body = data[end:]
    if len(body) != count * RECORD.size:
        raise ValueError(f"{path}: {len(body)} bytes for {count} vertices")
    rows = [RECORD.unpack_from(body, i * RECORD.size) for i in range(count)]
    return [r[:3] for r in rows], [r[3:] for r in rows], [l[8:] for l in header if l.startswith("comment ")]
