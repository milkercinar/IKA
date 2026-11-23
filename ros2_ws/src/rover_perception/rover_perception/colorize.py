"""Front-camera RGB-LiDAR colorization math (MVP I6), independent of ROS.

Points already expressed in the camera optical frame (z forward, x right, y down) are projected
with the camera_info intrinsics, kept only when in front of the camera, inside the image and not
occluded, and given the image colour at their pixel. PointCloud2 parsing/packing helpers keep the
node free of per-point Python loops.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

SUPPORTED_DISTORTION = ("", "plumb_bob", "rational_polynomial")


@dataclass
class Intrinsics:
    width: int
    height: int
    k: np.ndarray        # 3x3
    d: np.ndarray        # distortion coefficients (may be empty)
    model: str


def intrinsics_from_camera_info(width: int, height: int, k: list[float], d: list[float], model: str) -> Intrinsics:
    """Validate camera_info content; raise ValueError when it cannot be used for projection."""
    k = np.asarray(k, dtype=np.float64).reshape(3, 3)
    if width <= 0 or height <= 0:
        raise ValueError("camera_info has no image size")
    if k[0, 0] <= 0 or k[1, 1] <= 0:
        raise ValueError("camera_info K has non-positive focal length")
    if model not in SUPPORTED_DISTORTION:
        raise ValueError(f"unsupported distortion model {model!r}")
    return Intrinsics(int(width), int(height), k, np.asarray(d, dtype=np.float64), model)


def quaternion_matrix(translation, rotation_xyzw) -> np.ndarray:
    """4x4 homogeneous transform from a translation and an (x, y, z, w) quaternion."""
    x, y, z, w = rotation_xyzw
    matrix = np.eye(4)
    matrix[:3, :3] = [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]
    matrix[:3, 3] = translation
    return matrix


def transform(matrix: np.ndarray, points: np.ndarray) -> np.ndarray:
    return points @ matrix[:3, :3].T + matrix[:3, 3]


def project(points_cam: np.ndarray, intrinsics: Intrinsics, min_depth: float) -> tuple[np.ndarray, np.ndarray]:
    """Pixel coordinates (N, 2) and a mask of points in front of the camera and inside the image."""
    z = points_cam[:, 2]
    front = z > min_depth
    uv = np.full((len(points_cam), 2), -1.0)
    if front.any():
        if intrinsics.d.size and np.any(intrinsics.d != 0):
            import cv2
            projected, _ = cv2.projectPoints(points_cam[front].reshape(-1, 1, 3), np.zeros(3), np.zeros(3),
                                             intrinsics.k, intrinsics.d)
            uv[front] = projected.reshape(-1, 2)
        else:
            k = intrinsics.k
            uv[front, 0] = k[0, 0] * points_cam[front, 0] / z[front] + k[0, 2]
            uv[front, 1] = k[1, 1] * points_cam[front, 1] / z[front] + k[1, 2]
    inside = front & (uv[:, 0] >= 0) & (uv[:, 0] < intrinsics.width) & (uv[:, 1] >= 0) & (uv[:, 1] < intrinsics.height)
    return uv, inside


def visible(uv: np.ndarray, depth: np.ndarray, candidates: np.ndarray, width: int, cell_px: int,
            tolerance_m: float, tolerance_rel: float) -> np.ndarray:
    """Occlusion test: keep candidates no deeper than the nearest point of their image cell (+ tolerance)."""
    keep = np.zeros(len(depth), dtype=bool)
    index = np.flatnonzero(candidates)
    if index.size == 0:
        return keep
    cells_x = (width + cell_px - 1) // cell_px
    cell = (uv[index, 1] // cell_px).astype(np.int64) * cells_x + (uv[index, 0] // cell_px).astype(np.int64)
    nearest = np.full(cell.max() + 1, np.inf)
    np.minimum.at(nearest, cell, depth[index])
    limit = nearest[cell] * (1.0 + tolerance_rel) + tolerance_m
    keep[index[depth[index] <= limit]] = True
    return keep


def sample_rgb(image_bgr: np.ndarray, uv: np.ndarray) -> np.ndarray:
    """Packed 0x00RRGGBB colours (uint32) at the given pixel coordinates (nearest pixel)."""
    u = np.clip(uv[:, 0].astype(np.int64), 0, image_bgr.shape[1] - 1)
    v = np.clip(uv[:, 1].astype(np.int64), 0, image_bgr.shape[0] - 1)
    bgr = image_bgr[v, u].astype(np.uint32)
    return (bgr[:, 2] << 16) | (bgr[:, 1] << 8) | bgr[:, 0]


@dataclass
class Colorized:
    points_map: np.ndarray   # (M, 3) float32
    rgb: np.ndarray          # (M,) uint32
    in_front: int
    in_image: int
    visible: int


def colorize(points_lidar: np.ndarray, lidar_to_camera: np.ndarray, lidar_to_map: np.ndarray, image_bgr: np.ndarray,
             intrinsics: Intrinsics, min_depth: float = 0.1, cell_px: int = 4, tolerance_m: float = 0.2,
             tolerance_rel: float = 0.05) -> Colorized:
    """Colour the scan points visible in the image; return them in the map frame."""
    if image_bgr.shape[1] != intrinsics.width or image_bgr.shape[0] != intrinsics.height:
        raise ValueError("image size differs from camera_info")
    points_cam = transform(lidar_to_camera, points_lidar)
    uv, inside = project(points_cam, intrinsics, min_depth)
    keep = visible(uv, points_cam[:, 2], inside, intrinsics.width, cell_px, tolerance_m, tolerance_rel)
    return Colorized(transform(lidar_to_map, points_lidar[keep]).astype(np.float32), sample_rgb(image_bgr, uv[keep]),
                     int((points_cam[:, 2] > min_depth).sum()), int(inside.sum()), int(keep.sum()))


# ----------------------------------------------------------------------------- PointCloud2 helpers

_DATATYPES = {1: "i1", 2: "u1", 3: "i2", 4: "u2", 5: "i4", 6: "u4", 7: "f4", 8: "f8"}


def xyz_from_cloud(fields, data: bytes, point_step: int, count: int, is_bigendian: bool) -> np.ndarray:
    """Finite x, y, z (N, 3 float64) from PointCloud2 fields/data without per-point Python code."""
    if is_bigendian:
        raise ValueError("big-endian PointCloud2 is not supported")
    by_name = {f.name: f for f in fields}
    if not all(axis in by_name for axis in "xyz"):
        raise ValueError("PointCloud2 has no x/y/z fields")
    dtype = np.dtype({"names": list("xyz"), "formats": [_DATATYPES[by_name[a].datatype] for a in "xyz"],
                      "offsets": [by_name[a].offset for a in "xyz"], "itemsize": point_step})
    raw = np.frombuffer(data, dtype=dtype, count=count)
    xyz = np.stack([raw["x"], raw["y"], raw["z"]], axis=1).astype(np.float64)
    return xyz[np.isfinite(xyz).all(axis=1)]


def xyzrgb_bytes(points: np.ndarray, rgb: np.ndarray) -> bytes:
    """Interleaved x, y, z, rgb float32 records (16 bytes each; rgb is the packed uint32 bit pattern)."""
    record = np.empty(len(points), dtype=np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("rgb", "<u4")]))
    record["x"], record["y"], record["z"] = points[:, 0], points[:, 1], points[:, 2]
    record["rgb"] = rgb
    return record.tobytes()
