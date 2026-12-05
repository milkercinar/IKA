"""Camera rigs from the R17 layout file (docs/15_research/r17_camera_layouts.yaml) and the simulation mounts.

A rig is the set of cameras of one layout with their true (simulation) intrinsics and extrinsics. For Gazebo each
camera becomes one or more pinhole render sensors: a pinhole camera renders as itself, a fisheye as five 90 deg
faces at its centre (virtual.py). Every value is a placeholder from the layout file, not a product.
"""

from __future__ import annotations

import math

import numpy as np

from .camera import Camera, LINK_FROM_OPTICAL, camera_extrinsic, link_rotation, lidar_pose_in_base, rpy_matrix, transform
from .virtual import FACES


def base_lidar(dims: dict) -> np.ndarray:
    m = dims["sensor_mounts"]["lidar_link"]
    return lidar_pose_in_base(m["xyz"], m["rpy"])


def pinhole_size(px, fov_deg):
    """Image size for a pinhole with both FOVs and square pixels: the width is kept, the height follows."""
    w = int(px[0])
    h = int(round(w * math.tan(math.radians(fov_deg[1]) / 2) / math.tan(math.radians(fov_deg[0]) / 2)))
    return w, h + (h % 2)


def build(layout: dict, cfg: dict, dims: dict, face_px: int = 1024, include_rear: bool = True):
    """Return (cameras {name: Camera}, render list [{name, xyz, R_base_link, hfov_deg, width, height,
    camera (target name)}], T_base_lidar)."""
    T_bl = base_lidar(dims)
    cams, renders = {}, []
    for name, c in layout["cameras"].items():
        if c.get("rear") and not include_rear:
            continue
        T = camera_extrinsic(c["xyz"], c["yaw_deg"], c["elev_deg"], T_bl)
        if c["model"] == "pinhole":
            # A real product (r17_real_cameras.yaml) keeps its own sensor size; square pixels and the horizontal FOV
            # set f, as Gazebo renders it (ZED X One GS: 1920 x 1200 at 110 deg gives ~83.5 deg vertical vs 80 listed).
            w, h = c["sensor_px"] if "sensor_px" in c else pinhole_size(cfg["sensor_px"], c["fov_deg"])
            cams[name] = Camera.from_fov(name, "pinhole", w, h, c["fov_deg"][0], T)
            renders.append({"name": name, "camera": name, "xyz": list(c["xyz"]),
                            "R": link_rotation(c["yaw_deg"], c["elev_deg"]), "hfov_deg": c["fov_deg"][0],
                            "width": w, "height": h})
        else:
            w, h = c.get("sensor_px", cfg["sensor_px"])
            # Square pixels: the lens' horizontal FOV sets f; the sensor height crops the vertical (1920 x 1200 and
            # 190 deg give ~119 deg); corners past the 190 deg image circle stay black.
            cams[name] = Camera.from_fov(name, "equidistant", w, h, c["fov_deg"][0], T)
            Ra = link_rotation(c["yaw_deg"], c["elev_deg"])
            for suffix, dyaw, delev in FACES:
                Rf = Ra @ rpy_matrix(0.0, -math.radians(delev), math.radians(dyaw))
                renders.append({"name": f"{name}_{suffix}", "camera": name, "xyz": list(c["xyz"]), "R": Rf,
                                "hfov_deg": 90.0, "width": face_px, "height": face_px})
    return cams, renders, T_bl


def render_camera(r: dict, T_base_lidar: np.ndarray) -> Camera:
    """The pinhole Camera model of one render sensor (Gazebo camera: square pixels, hfov over the width)."""
    T_base_opt = transform(r["R"] @ LINK_FROM_OPTICAL, r["xyz"])
    return Camera.from_fov(r["name"], "pinhole", r["width"], r["height"], r["hfov_deg"],
                           np.linalg.inv(T_base_lidar) @ T_base_opt)
