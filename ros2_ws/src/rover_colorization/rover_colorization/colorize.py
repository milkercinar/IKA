"""Hemisphere colorization: paint each LiDAR point from the best camera that sees it (R17.2 core).

Design (docs/15_research/HEMISPHERE_RGB_COLORIZATION.md 3.2): no stitched panorama in the loop; every point is
projected into every camera, kept only where that camera actually sees it (per-camera depth buffer, so a point
behind a nearer object does not take the object's colour), and the camera that images it closest to its centre
wins. A point no camera sees stays uncoloured (never invented).
"""

from __future__ import annotations

import numpy as np

from .camera import Camera

UNCOLORED = -1


def visible(cam: Camera, pts: np.ndarray, margin: float = 0.02, splat_px: int = 3, rel_tol: float = 0.03,
            abs_tol: float = 0.05):
    """(uv, inside & visible) for points in the LiDAR frame.

    Depth buffer: each projected point writes its range into a (2 * splat_px + 1)^2 window (LiDAR points are
    sparse, so a single pixel would let far points shine through gaps); a point is visible when its range is
    within rel_tol * range + abs_tol of the buffer minimum at its own pixel. The camera centre is not the LiDAR
    centre, so this is the parallax/occlusion test."""
    uv, rng, inside = cam.project(pts, margin)
    vis = np.zeros(len(pts), bool)
    idx = np.nonzero(inside)[0]
    if len(idx) == 0:
        return uv, vis
    u = np.clip(np.round(uv[idx, 0]).astype(int), 0, cam.width - 1)
    v = np.clip(np.round(uv[idx, 1]).astype(int), 0, cam.height - 1)
    import cv2
    zbuf = np.full((cam.height, cam.width), np.inf)
    r = rng[idx]
    np.minimum.at(zbuf, (v, u), r)             # nearest range per pixel, then the splat as a window minimum
    if splat_px > 0:
        zbuf = cv2.erode(zbuf, np.ones((2 * splat_px + 1, 2 * splat_px + 1), np.uint8),
                         borderType=cv2.BORDER_CONSTANT, borderValue=np.inf)
    vis[idx] = r <= zbuf[v, u] * (1.0 + rel_tol) + abs_tol
    return uv, vis


def sample(image: np.ndarray, uv: np.ndarray) -> np.ndarray:
    """Bilinear RGB sample (float) at pixel coordinates."""
    h, w = image.shape[:2]
    x = np.clip(uv[:, 0], 0, w - 1.001)
    y = np.clip(uv[:, 1], 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    g = lambda yy, xx: image[yy, xx].astype(float)  # only the sampled pixels, not the whole image
    return (g(y0, x0) * (1 - fx) * (1 - fy) + g(y0, x0 + 1) * fx * (1 - fy)
            + g(y0 + 1, x0) * (1 - fx) * fy + g(y0 + 1, x0 + 1) * fx * fy)


def unmasked(vis: np.ndarray, uv: np.ndarray, mask) -> np.ndarray:
    """Drop points that fall on masked pixels (the camera sees the rover's own body there: self-mask)."""
    if mask is None or not vis.any():
        return vis
    h, w = mask.shape
    i = np.nonzero(vis)[0]
    u = np.clip(np.round(uv[i, 0]).astype(int), 0, w - 1)
    v = np.clip(np.round(uv[i, 1]).astype(int), 0, h - 1)
    out = vis.copy()
    out[i[mask[v, u]]] = False
    return out


def colorize(pts: np.ndarray, cameras: dict, images: dict, margin: float = 0.02, masks: dict | None = None,
             **vis_kw):
    """Return (rgb uint8 (N, 3), source camera index (N,), -1 = uncoloured, camera names, visible count (N,)).

    Selection weight: how close to its image centre a camera sees the point (lens edges are softest and least
    calibrated) - the R17 rule "optical axis first"."""
    names = [n for n in cameras if n in images]
    best_w = np.full(len(pts), -1.0)
    src = np.full(len(pts), UNCOLORED, int)
    rgb = np.zeros((len(pts), 3))
    nvis = np.zeros(len(pts), int)
    for k, name in enumerate(names):
        cam = cameras[name]
        uv, vis = visible(cam, pts, margin, **vis_kw)
        vis = unmasked(vis, uv, (masks or {}).get(name))
        nvis += vis
        w = np.where(vis, cam.center_weight(uv), -1.0)
        take = w > best_w
        if take.any():
            rgb[take] = sample(images[name], uv[take])
            src[take] = k
            best_w[take] = w[take]
    return np.clip(np.round(rgb), 0, 255).astype(np.uint8), src, names, nvis
