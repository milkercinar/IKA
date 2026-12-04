"""LiDAR-camera extrinsic refinement by edge alignment (R17.4, the calibration tool's automatic fine step).

Targetless: LiDAR depth discontinuities (a point much nearer than its neighbour on the same scan ring, i.e. an
object's silhouette) should land on image edges. The cost is the mean, truncated distance from each projected
LiDAR edge point to the nearest image edge (distance transform of a Canny edge map). A 6-DoF correction (three
small rotations, three translations) is searched coarse-to-fine from the initial guess (CAD/mount drawing or the
user's slider setting). The same cost is the live "alignment score" the GUI shows while the user adjusts.
"""

from __future__ import annotations

import math

import numpy as np

from .camera import Camera, rpy_matrix, transform


def lidar_edges(pts_rings: np.ndarray, jump_m: float = 0.3, rel: float = 0.1,
                max_range_m: float | None = None) -> np.ndarray:
    """Silhouette points of an organized scan (rings x columns x 3, nan = no return): the nearer side of each
    range jump along a ring. With max_range_m, farther points are dropped: at grazing angles far ground returns thin out
    and the "no return" neighbours make false edges along the horizon that no image edge matches (EXP_COLOR_002);
    far edges also carry little pixel precision. Off by default: in EXP_COLOR_002 exploration a 12 m cap helped
    some cameras and hurt others (sparse edges make the search unstable)."""
    r = np.linalg.norm(pts_rings, axis=2)
    edge = np.zeros(r.shape, bool)
    for shift in (1, -1):
        nb = np.roll(r, shift, axis=1)
        jump = (nb - r) > np.maximum(jump_m, rel * r)
        edge |= jump | (np.isfinite(r) & ~np.isfinite(nb))
    edge &= np.isfinite(r)
    if max_range_m is not None:
        edge &= r <= max_range_m
    return pts_rings[edge]


def edge_distance(image: np.ndarray, low: int = 50, high: int = 150, mask=None) -> np.ndarray:
    """Distance (px) to the nearest image edge. With a body mask (bodymask.py), edges on the rover itself and on
    its silhouette are dropped: the LiDAR does not see the rover, so they only pull the fit away."""
    import cv2
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY) if image.ndim == 3 else image
    edges = cv2.Canny(gray, low, high)
    if mask is not None:
        grown = cv2.dilate(mask.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
        edges[grown] = 0
    return cv2.distanceTransform(255 - edges, cv2.DIST_L2, 3)


def alignment_cost(cam: Camera, edge_pts: np.ndarray, dist: np.ndarray, trunc_px: float = 20.0,
                   margin: float = 0.02, mask=None) -> float:
    """Mean truncated pixel distance of projected LiDAR edges to image edges (lower is better); uses only points
    in the image. Fewer than 30 such points scores trunc_px (no evidence)."""
    uv, _, inside = cam.project(edge_pts, margin)
    if inside.sum() < 30:
        return trunc_px
    u = np.clip(np.round(uv[inside, 0]).astype(int), 0, cam.width - 1)
    v = np.clip(np.round(uv[inside, 1]).astype(int), 0, cam.height - 1)
    if mask is not None:                       # LiDAR edges hidden behind the rover in this camera
        keep = ~mask[v, u]
        if keep.sum() < 30:
            return trunc_px
        u, v = u[keep], v[keep]
    return float(np.mean(np.minimum(dist[v, u], trunc_px)))


def perturb(T: np.ndarray, rot_deg, trans_m) -> np.ndarray:
    """Apply a correction in the camera's own optical frame: rotation (rx, ry, rz deg) and translation (m)."""
    D = transform(rpy_matrix(*np.radians(rot_deg)), trans_m)
    return T @ D


def refine(cam: Camera, edge_pts: np.ndarray, image: np.ndarray, rot_range_deg: float = 4.0,
           trans_range_m: float = 0.06, rounds: int = 6, dof: str = "rot", mask=None):
    """Coordinate search over the correction parameters, halving the step each round.

    dof "rot" (default) corrects only the three rotations: a few centimetres of mount translation shift colours
    far less than a degree does, and from edges alone translation trades off against rotation (a synthetic test
    with both free made the angle worse while the edge cost fell). Translation comes from the mount drawing;
    "all" frees it too. Returns (refined camera, initial cost, final cost)."""
    dist = edge_distance(image, mask=mask)
    x = np.zeros(6)
    cost = lambda p: alignment_cost(cam.with_extrinsic(perturb(cam.T_lidar_cam, p[:3], p[3:])), edge_pts, dist,
                                    mask=mask)
    c0 = best = cost(x)
    step = np.array([rot_range_deg / 2] * 3 + [trans_range_m / 2] * 3)
    for _ in range(rounds):
        improved = True
        while improved:
            improved = False
            for i in (range(3) if dof == "rot" else range(6)):
                for s in (-1.0, 1.0):
                    y = x.copy()
                    y[i] += s * step[i]
                    if abs(y[i]) > (rot_range_deg if i < 3 else trans_range_m) * 2:
                        continue
                    c = cost(y)
                    if c < best - 1e-6:
                        x, best, improved = y, c, True
        step /= 2
    return cam.with_extrinsic(perturb(cam.T_lidar_cam, x[:3], x[3:])), c0, best


def extrinsic_error(T_est: np.ndarray, T_true: np.ndarray):
    """(rotation error deg, translation error m) between two optical->LiDAR transforms."""
    D = np.linalg.inv(T_true) @ T_est
    ang = math.degrees(math.acos(np.clip((np.trace(D[:3, :3]) - 1) / 2, -1.0, 1.0)))
    return ang, float(np.linalg.norm(D[:3, 3]))
