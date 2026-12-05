"""360 virtual camera: every calibrated camera seen as one very wide camera (Oğuzhan, 2026-12-04).

An equirectangular image around the LiDAR origin, axes of base_link (x forward, y left, z up): column = azimuth
(+180 left edge ... 0 forward centre ... -180 right edge), row = elevation (+90 top ... -90 bottom). Each pixel
is a direction; its 3D point is placed at the LiDAR range in that direction when a scan is given (so near objects
do not double through parallax) or at a fixed distance. The point is drawn from the camera that images it
closest to its centre. Directions no camera sees stay black. This is a viewing product for the operator and the
mechanical team; the colorizer never paints points from it.
"""

from __future__ import annotations

import numpy as np

from .colorize import sample


def directions(width: int, height: int) -> np.ndarray:
    az = np.radians(180.0 - (np.arange(width) + 0.5) * 360.0 / width)
    el = np.radians(90.0 - (np.arange(height) + 0.5) * 180.0 / height)
    A, E = np.meshgrid(az, el)
    return np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1)


def range_image(pts_base: np.ndarray, origin_base: np.ndarray, width: int, height: int, default_m: float,
                grow: int = 6) -> np.ndarray:
    """Per-pixel range from the LiDAR origin (nearest return per pixel, holes grown from neighbours)."""
    from scipy.ndimage import grey_erosion
    d = pts_base - origin_base
    r = np.linalg.norm(d, axis=1)
    keep = r > 1e-6
    d, r = d[keep], r[keep]
    az = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    el = np.degrees(np.arcsin(np.clip(d[:, 2] / r, -1, 1)))
    col = np.clip(((180.0 - az) / 360.0 * width).astype(int), 0, width - 1)
    row = np.clip(((90.0 - el) / 180.0 * height).astype(int), 0, height - 1)
    img = np.full((height, width), np.inf)
    np.minimum.at(img, (row, col), r)
    for _ in range(grow):                      # fill gaps between scan rings with the nearest neighbour range
        filled = grey_erosion(img, size=(3, 3))
        img = np.where(np.isfinite(img), img, filled)
    return np.where(np.isfinite(img), img, default_m)


def render(cameras: dict, images: dict, T_base_lidar: np.ndarray, width: int = 1440, height: int = 720,
           pts_lidar: np.ndarray | None = None, default_m: float = 20.0, margin: float = 0.0):
    """Return (equirectangular RGB uint8 (height, width, 3), source camera index map (-1 = none), names)."""
    return _sample(cameras, images, T_base_lidar, directions(width, height).reshape(-1, 3), width, height,
                   pts_lidar, default_m, margin, (width, height))


def view_directions(yaw_deg: float, pitch_deg: float, hfov_deg: float, width: int, height: int) -> np.ndarray:
    """(height, width, 3) base_link unit directions of a level virtual pinhole camera turned by yaw (left +) and
    pitch (up +), square pixels, hfov over the width."""
    f = (width / 2) / np.tan(np.radians(hfov_deg) / 2)
    u = (np.arange(width) + 0.5 - width / 2) / f
    v = (np.arange(height) + 0.5 - height / 2) / f
    U, V = np.meshgrid(u, v)
    d = np.stack([np.ones_like(U), -U, -V], -1)                    # x forward, y left, z up
    p, y = np.radians(pitch_deg), np.radians(yaw_deg)
    Ry = np.array([[np.cos(p), 0, -np.sin(p)], [0, 1, 0], [np.sin(p), 0, np.cos(p)]])
    Rz = np.array([[np.cos(y), -np.sin(y), 0], [np.sin(y), np.cos(y), 0], [0, 0, 1]])
    d = d @ (Rz @ Ry).T
    return d / np.linalg.norm(d, axis=-1, keepdims=True)


def view(cameras: dict, images: dict, T_base_lidar: np.ndarray, yaw_deg: float = 0.0, pitch_deg: float = 0.0,
         hfov_deg: float = 100.0, width: int = 1280, height: int = 720, pts_lidar: np.ndarray | None = None,
         default_m: float = 20.0, margin: float = 0.0):
    """Operator POV: a flat (pinhole) virtual camera at the LiDAR origin looking yaw/pitch, drawn from the real
    (e.g. circular fisheye) camera images like render(). Returns (RGB uint8 (height, width, 3), source map, names)."""
    return _sample(cameras, images, T_base_lidar, view_directions(yaw_deg, pitch_deg, hfov_deg, width,
                   height).reshape(-1, 3), width, height, pts_lidar, default_m, margin, (1440, 720))


def _sample(cameras, images, T_base_lidar, dirs, width, height, pts_lidar, default_m, margin, range_px):
    origin = T_base_lidar[:3, 3]
    if pts_lidar is not None and len(pts_lidar):
        pts_base = pts_lidar @ T_base_lidar[:3, :3].T + origin
        rw, rh = range_px                                       # range image on its own equirectangular grid
        rimg = range_image(pts_base, origin, rw, rh, default_m)
        az = np.degrees(np.arctan2(dirs[:, 1], dirs[:, 0]))
        el = np.degrees(np.arcsin(np.clip(dirs[:, 2], -1, 1)))
        col = np.clip(((180.0 - az) / 360.0 * rw).astype(int), 0, rw - 1)
        row = np.clip(((90.0 - el) / 180.0 * rh).astype(int), 0, rh - 1)
        rng = rimg[row, col]
    else:
        rng = np.full(len(dirs), default_m)
    world = origin + dirs * rng[:, None]                        # base_link
    Tl = np.linalg.inv(T_base_lidar)
    pts = world @ Tl[:3, :3].T + Tl[:3, 3]                       # LiDAR frame
    out = np.zeros((len(dirs), 3))
    src = np.full(len(dirs), -1, int)
    best = np.full(len(dirs), -1.0)
    names = [n for n in cameras if n in images]
    for k, n in enumerate(names):
        cam = cameras[n]
        uv, _, inside = cam.project(pts, margin)
        w = np.where(inside, cam.center_weight(uv), -1.0)
        take = w > best
        if take.any():
            out[take] = sample(images[n], uv[take])
            src[take] = k
            best[take] = w[take]
    return (np.clip(np.round(out), 0, 255).astype(np.uint8).reshape(height, width, 3),
            src.reshape(height, width), names)
