"""3D position and range of camera detections from LiDAR points (MVP I10, EXP_FUSION_002).

For each detection box, the scan points that project inside the (shrunk) box and pass the same
occlusion test as the colorizer are taken; points far behind the nearest surface (background seen
past the object's outline) are dropped; the median of the rest is the object's position in the
requested frame. Measurement only: no ROS topic or schema carries this position today.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from rover_perception.colorize import Intrinsics, project, transform, visible


@dataclass
class Localized:
    points: int                    # supporting points after the depth window
    position: np.ndarray | None    # (3,) in the target frame, None when unsupported
    range_m: float | None          # horizontal distance from the camera origin, target frame


def localize(points_lidar: np.ndarray, boxes_xyxy: list[tuple[float, float, float, float]],
             lidar_to_camera: np.ndarray, lidar_to_target: np.ndarray, intrinsics: Intrinsics,
             shrink: float = 0.25, depth_window_m: float = 1.0, near_percentile: float = 5.0,
             min_points: int = 5, min_depth: float = 0.1, cell_px: int = 4, tolerance_m: float = 0.2,
             tolerance_rel: float = 0.05) -> list[Localized]:
    points_cam = transform(lidar_to_camera, points_lidar)
    uv, inside = project(points_cam, intrinsics, min_depth)
    seen = visible(uv, points_cam[:, 2], inside, intrinsics.width, cell_px, tolerance_m, tolerance_rel)
    points_target = transform(lidar_to_target, points_lidar)
    camera_origin = transform(lidar_to_target @ np.linalg.inv(lidar_to_camera), np.zeros((1, 3)))[0]
    results = []
    for x1, y1, x2, y2 in boxes_xyxy:
        dx, dy = (x2 - x1) * shrink, (y2 - y1) * shrink
        in_box = seen & (uv[:, 0] >= x1 + dx) & (uv[:, 0] <= x2 - dx) & (uv[:, 1] >= y1 + dy) & (uv[:, 1] <= y2 - dy)
        depth = points_cam[in_box, 2]
        if depth.size == 0:
            results.append(Localized(0, None, None))
            continue
        near = depth <= np.percentile(depth, near_percentile) + depth_window_m
        chosen = points_target[in_box][near]
        if len(chosen) < min_points:
            results.append(Localized(int(len(chosen)), None, None))
            continue
        position = np.median(chosen, axis=0)
        results.append(Localized(int(len(chosen)), position, float(np.hypot(*(position - camera_origin)[:2]))))
    return results
