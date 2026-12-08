"""Camera rigs from the R17 layout file (docs/15_research/r17_camera_layouts.yaml) and the simulation mounts.

A rig is the set of cameras of one layout with their true (simulation) intrinsics and extrinsics. For Gazebo each
camera becomes one or more pinhole render sensors: a pinhole camera renders as itself, a fisheye as five 90 deg
faces at its centre (virtual.py). Every value is a placeholder from the layout file, not a product.
"""

from __future__ import annotations

import dataclasses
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
        roll = c.get("roll_deg", 0.0)
        T = camera_extrinsic(c["xyz"], c["yaw_deg"], c["elev_deg"], T_bl, roll)
        if c["model"] == "pinhole":
            # A real product (r17_real_cameras.yaml) keeps its own sensor size; square pixels and the horizontal FOV
            # set f, as Gazebo renders it (ZED X One GS: 1920 x 1200 at 110 deg gives ~83.5 deg vertical vs 80 listed).
            w, h = c["sensor_px"] if "sensor_px" in c else pinhole_size(cfg["sensor_px"], c["fov_deg"])
            cams[name] = Camera.from_fov(name, "pinhole", w, h, c["fov_deg"][0], T)
            renders.append({"name": name, "camera": name, "xyz": list(c["xyz"]),
                            "R": link_rotation(c["yaw_deg"], c["elev_deg"], roll), "hfov_deg": c["fov_deg"][0],
                            "width": w, "height": h})
        else:
            w, h = c.get("sensor_px", cfg["sensor_px"])
            # Square pixels: the lens' horizontal FOV sets f; the sensor height crops the vertical (1920 x 1200 and
            # 190 deg give ~119 deg); corners past the 190 deg image circle stay black.
            if "focal_px" in c:
                # A circular fisheye (IMX219-200: 0.87 mm on 2.24 um binned pixels): f from the lens, the image
                # circle (circle_deg) limits the angle off the axis; the sensor crops the circle where it is smaller.
                hfov = math.degrees(w / c["focal_px"])
                cams[name] = dataclasses.replace(Camera.from_fov(name, "equidistant", w, h, hfov, T),
                                                 max_theta=math.radians(c["circle_deg"]) / 2)
            else:
                cams[name] = Camera.from_fov(name, "equidistant", w, h, c["fov_deg"][0], T)
            Ra = link_rotation(c["yaw_deg"], c["elev_deg"], roll)
            for suffix, dyaw, delev in FACES:
                Rf = Ra @ rpy_matrix(0.0, -math.radians(delev), math.radians(dyaw))
                # face_px in the layout: render at the lens' own angular resolution (a 90 deg face of f * pi / 2 px)
                fp = int(c.get("face_px", face_px))
                renders.append({"name": f"{name}_{suffix}", "camera": name, "xyz": list(c["xyz"]), "R": Rf,
                                "hfov_deg": 90.0, "width": fp, "height": fp})
    return cams, renders, T_bl


def render_camera(r: dict, T_base_lidar: np.ndarray) -> Camera:
    """The pinhole Camera model of one render sensor (Gazebo camera: square pixels, hfov over the width)."""
    T_base_opt = transform(r["R"] @ LINK_FROM_OPTICAL, r["xyz"])
    return Camera.from_fov(r["name"], "pinhole", r["width"], r["height"], r["hfov_deg"],
                           np.linalg.inv(T_base_lidar) @ T_base_opt)


def lens_masks(rig_doc: dict, cfg: dict, dims: dict) -> dict:
    """{render name: (H, W) bool, True outside the lens image} for the faces of fisheye cameras. A fisheye renders
    as five 90 deg faces (about a hemisphere and more); a narrower lens (IMX219-160: 128 x 96 deg) images only part
    of them, so face pixels outside the lens' equidistant sensor rectangle must not be used (drive data, live node).
    Rigs of unknown layouts and pinhole renders get no entry."""
    layout = cfg.get("layouts", {}).get(rig_doc.get("layout"))
    if layout is None:
        return {}
    lens, _, T_bl = build(layout, cfg, dims)
    out = {}
    for r in rig_doc["cameras"]:
        if r["name"] == r["camera"] or r["camera"] not in lens:
            continue
        face = render_camera({**r, "R": rpy_matrix(*r["rpy"])}, T_bl)
        v, u = np.mgrid[0:face.height, 0:face.width]
        d = face.rays(np.stack([u.ravel(), v.ravel()], axis=1).astype(float))
        P = (d * 10.0) @ face.T_lidar_cam[:3, :3].T + face.T_lidar_cam[:3, 3]
        _, _, inside = lens[r["camera"]].project(P)
        out[r["name"]] = ~inside.reshape(face.height, face.width)
    return out
