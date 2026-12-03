"""Live 3D map -> MQTT mapping/cloud data (ADR 2026-12-03 "Canlı 3B harita yer istasyonunda").

Pure functions, no I/O. The /mapping/points voxel centres (map frame) are thinned to one point per
voxel_size_m cube, capped at max_points (an even stride, `truncated` says so) and packed as unsigned
16-bit centimetres from the cloud's minimum corner (`origin`), little endian, x y z per point, base64.
A 655 m span per axis fits; points beyond it are dropped (the live map grid is 60 m). Geometry only:
the colorized map is not streamed live (ADR 2026-11-28 item 3, piecewise upload T5). A sparse
navigation map: never a survey, clearance or safety product.
"""

from __future__ import annotations

import base64

import numpy as np

ENCODING = "uint16le_xyz_cm"
SCALE_M = 0.01
MAX_SPAN_M = 65535 * SCALE_M


def thin(xyz: np.ndarray, voxel_size_m: float, max_points: int) -> tuple[np.ndarray, bool]:
    """One point (the first) per voxel_size_m cube, then an even stride down to max_points."""
    xyz = np.asarray(xyz, dtype=np.float64).reshape(-1, 3)
    xyz = xyz[np.isfinite(xyz).all(axis=1)]
    if voxel_size_m > 0.0 and len(xyz):
        keys = np.floor(xyz / voxel_size_m).astype(np.int64)
        _, first = np.unique(keys, axis=0, return_index=True)
        xyz = xyz[np.sort(first)]
    truncated = len(xyz) > max_points
    if truncated:
        xyz = xyz[np.linspace(0, len(xyz) - 1, max_points).round().astype(np.int64)]
    return xyz, truncated


def cloud_data(xyz: np.ndarray, map_stamp: str, voxel_size_m: float, max_points: int) -> dict:
    """mapping_cloud `data` for the voxel centres xyz (N x 3, map frame metres)."""
    source = int(np.asarray(xyz).reshape(-1, 3).shape[0])
    points, truncated = thin(xyz, voxel_size_m, max_points)
    origin = np.round(points.min(axis=0), 3) if len(points) else np.zeros(3)  # mm, as published
    q = np.clip(np.round((points - origin) / SCALE_M), 0, None)
    keep = (q <= 65535).all(axis=1)
    truncated = truncated or not keep.all()
    q = q[keep].astype("<u2")
    return {
        "frame_id": "map",
        "map_stamp": map_stamp,
        "voxel_size_m": float(voxel_size_m),
        "source_point_count": source,
        "point_count": int(len(q)),
        "truncated": bool(truncated),
        "encoding": ENCODING,
        "scale_m": SCALE_M,
        "origin": {"x_m": float(origin[0]), "y_m": float(origin[1]), "z_m": float(origin[2])},
        "points_b64": base64.b64encode(q.tobytes()).decode("ascii"),
    }


def decode_points(data: dict) -> np.ndarray:
    """Inverse of cloud_data for consumers and tests: N x 3 map-frame metres."""
    raw = np.frombuffer(base64.b64decode(data["points_b64"]), dtype="<u2").reshape(-1, 3)
    o = data["origin"]
    return raw.astype(np.float64) * data["scale_m"] + np.array([o["x_m"], o["y_m"], o["z_m"]])
