"""Synthesize a wide (fisheye) image from co-located pinhole faces.

Gazebo Fortress (ign-sensors 6) has no wide-angle/fisheye camera sensor, so the simulation renders each fisheye
as up to five 90 x 90 deg pinhole faces sharing its optical centre (front, left, right, up, down of its axis) and
this module resamples them into the equidistant image a real fisheye would give. The centres coincide, so the
result is exact up to resampling (no parallax).
"""

from __future__ import annotations

import numpy as np

from .colorize import sample


def compose(target, faces: dict, images: dict, seam_px: float = 0.0) -> np.ndarray:
    """RGB image (target.height, target.width, 3) of camera `target` from pinhole `faces` with the same centre.
    seam_px > 0 lets a face lend pixels this far past its border (closes the 1 px black lines on the face seams; the
    default 0 keeps the images of earlier experiments)."""
    v, u = np.mgrid[0:target.height, 0:target.width]
    uv = np.stack([u.ravel() + 0.5, v.ravel() + 0.5], axis=1)
    rays_opt = target.rays(uv)
    if target.model != "pinhole":
        x = (uv[:, 0] - target.cx) / target.fx
        y = (uv[:, 1] - target.cy) / target.fy
        outside = np.hypot(x, y) > target.max_theta
    else:
        outside = np.zeros(len(uv), bool)
    R = target.T_lidar_cam[:3, :3]
    dirs = rays_opt @ R.T                                          # LiDAR-frame directions
    pts = target.T_lidar_cam[:3, 3] + dirs * 10.0                  # any distance: centres coincide
    out = np.zeros((len(uv), 3))
    done = outside.copy()
    for name, face in faces.items():
        if name not in images:
            continue
        fuv, _, inside = face.project(pts, -seam_px / face.width)
        take = inside & ~done
        if take.any():
            out[take] = sample(images[name], fuv[take])
            done |= take
    return np.clip(np.round(out), 0, 255).astype(np.uint8).reshape(target.height, target.width, 3)


# Face directions relative to the fisheye axis: (name suffix, yaw offset deg, elevation offset deg).
FACES = (("f", 0.0, 0.0), ("l", 90.0, 0.0), ("r", -90.0, 0.0), ("u", 0.0, 90.0), ("d", 0.0, -90.0))
