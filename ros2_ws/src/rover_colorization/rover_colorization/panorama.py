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
    origin = T_base_lidar[:3, 3]
    dirs = directions(width, height).reshape(-1, 3)
    if pts_lidar is not None and len(pts_lidar):
        pts_base = pts_lidar @ T_base_lidar[:3, :3].T + origin
        rng = range_image(pts_base, origin, width, height, default_m).reshape(-1)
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
