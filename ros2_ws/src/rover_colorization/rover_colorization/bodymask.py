"""Body mask from the vehicle geometry: the pixels where a camera sees the rover itself.

The LiDAR does not see most of its own vehicle, so the depth buffer cannot stop a ground point behind the hull
from taking the hull's colour (seen in EXP_COLOR_003: downward fisheye faces see hull, tracks and front module).
The vehicle's boxes and cylinders (URDF visuals, all fixed joints) are sampled densely on their surfaces,
projected into the camera and the hit pixels closed and grown. Simulation: from the generated URDF. Real tank:
the same from the CAD-based URDF or drawn by hand in the calibration tool, saved as <camera>_mask.png.
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET

import numpy as np

from .camera import rpy_matrix, transform


def _origin(el) -> np.ndarray:
    o = el.find("origin") if el is not None else None
    if o is None:
        return np.eye(4)
    xyz = [float(v) for v in o.get("xyz", "0 0 0").split()]
    rpy = [float(v) for v in o.get("rpy", "0 0 0").split()]
    return transform(rpy_matrix(*rpy), xyz)


def shapes_from_urdf(urdf_xml: str, root_link: str = "base_link") -> list:
    """[(T_root_shape, kind, dims)] for box (size xyz) and cylinder (radius, length) visuals of fixed-joint links."""
    r = ET.fromstring(urdf_xml)
    parent = {}
    for j in r.findall("joint"):
        if j.get("type") == "fixed":
            parent[j.find("child").get("link")] = (j.find("parent").get("link"), _origin(j))

    def pose(link):
        T = np.eye(4)
        while link != root_link:
            if link not in parent:
                return None
            p, Tj = parent[link]
            T = Tj @ T
            link = p
        return T

    # the root may itself be a child (e.g. base_footprint -> base_link): express everything in root_link
    out = []
    for l in r.findall("link"):
        T_l = pose(l.get("name"))
        if T_l is None:
            continue
        for v in l.findall("visual"):
            g = v.find("geometry")[0]
            T = T_l @ _origin(v)
            if g.tag == "box":
                out.append((T, "box", [float(x) for x in g.get("size").split()]))
            elif g.tag == "cylinder":
                out.append((T, "cylinder", [float(g.get("radius")), float(g.get("length"))]))
    return out


def surface_points(kind: str, dims, step: float = 0.005) -> np.ndarray:
    if kind == "box":
        sx, sy, sz = dims
        pts = []
        for ax in range(3):
            for sgn in (-0.5, 0.5):
                a, b = [i for i in range(3) if i != ax]
                ua = np.arange(-dims[a] / 2, dims[a] / 2 + 1e-9, step)
                ub = np.arange(-dims[b] / 2, dims[b] / 2 + 1e-9, step)
                A, B = np.meshgrid(ua, ub)
                p = np.zeros((A.size, 3))
                p[:, a], p[:, b], p[:, ax] = A.ravel(), B.ravel(), sgn * dims[ax]
                pts.append(p)
        return np.concatenate(pts)
    rad, length = dims
    th = np.arange(0, 2 * math.pi, step / max(rad, 1e-3))
    z = np.arange(-length / 2, length / 2 + 1e-9, step)
    T, Z = np.meshgrid(th, z)
    side = np.stack([rad * np.cos(T.ravel()), rad * np.sin(T.ravel()), Z.ravel()], 1)
    rr = np.arange(0, rad + 1e-9, step)
    R, TT = np.meshgrid(rr, th)
    disk = np.stack([R.ravel() * np.cos(TT.ravel()), R.ravel() * np.sin(TT.ravel())], 1)
    caps = [np.c_[disk, np.full(len(disk), s * length / 2)] for s in (-1, 1)]
    return np.concatenate([side] + caps)


def mask(cam, shapes: list, T_base_lidar: np.ndarray, grow_px: int = 4, step: float = 0.005) -> np.ndarray:
    """Boolean (H, W) mask, True where the camera sees the vehicle (shapes in the base frame)."""
    import cv2
    T_lb = np.linalg.inv(T_base_lidar)
    m = np.zeros((cam.height, cam.width), np.uint8)
    for T, kind, dims in shapes:
        p = surface_points(kind, dims, step)
        p = p @ T[:3, :3].T + T[:3, 3]
        p = p @ T_lb[:3, :3].T + T_lb[:3, 3]
        uv, _, inside = cam.project(p)
        uv = uv[inside]
        if len(uv):
            u = np.clip(np.round(uv[:, 0]).astype(int), 0, cam.width - 1)
            v = np.clip(np.round(uv[:, 1]).astype(int), 0, cam.height - 1)
            m[v, u] = 1
    k = 2 * grow_px + 1
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    m = cv2.dilate(m, np.ones((k, k), np.uint8))
    return m.astype(bool)


def save(path: str, m: np.ndarray) -> None:
    import cv2
    cv2.imwrite(path, m.astype(np.uint8) * 255)


def load(path: str) -> np.ndarray:
    import cv2
    return cv2.imread(path, cv2.IMREAD_GRAYSCALE) > 127
