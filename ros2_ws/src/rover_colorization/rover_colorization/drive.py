"""Colorizing while driving: pair each LiDAR scan with the nearest image of every camera and move the camera to
the scan time with the base poses (motion compensation).

A camera that exposed at t_img sees the world from T_world_base(t_img) @ T_base_cam. In the LiDAR frame of the
scan taken at t_scan that camera sits at inv(T_world_lidar(t_scan)) @ T_world_lidar(t_img) @ T_lidar_cam.
Without the poses (compensate=False) the camera is assumed where it is at scan time: a rover moving 0.5 m/s with
a 0.25 s gap paints colours 12 cm off. Poses come from any source (simulation ground truth, LIO, EKF).
"""

from __future__ import annotations

import bisect

import numpy as np


def quat_matrix(qx, qy, qz, qw) -> np.ndarray:
    n = np.sqrt(qx * qx + qy * qy + qz * qz + qw * qw)
    x, y, z, w = qx / n, qy / n, qz / n, qw / n
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _slerp(q0, q1, a):
    d = float(np.dot(q0, q1))
    if d < 0.0:
        q1, d = -q1, -d
    if d > 0.9995:
        q = q0 + a * (q1 - q0)
        return q / np.linalg.norm(q)
    th = np.arccos(d)
    return (np.sin((1 - a) * th) * q0 + np.sin(a * th) * q1) / np.sin(th)


class PoseTrack:
    """Base poses (t, x, y, z, qx, qy, qz, qw) sorted by time; interpolated, never extrapolated."""

    def __init__(self, rows: np.ndarray, max_gap: float = 0.2):
        self.max_gap = max_gap
        rows = np.asarray(rows, float)
        self.rows = rows[np.argsort(rows[:, 0])]
        self.t = self.rows[:, 0].tolist()

    def at(self, t: float) -> np.ndarray | None:
        i = bisect.bisect_left(self.t, t)
        if i == 0 or i == len(self.t):
            if self.t and abs(self.t[min(i, len(self.t) - 1)] - t) < 1e-6:
                r = self.rows[min(i, len(self.t) - 1)]
                return _T(r[1:4], r[4:8])
            return None
        r0, r1 = self.rows[i - 1], self.rows[i]
        if r1[0] - r0[0] > self.max_gap:
            return None
        a = (t - r0[0]) / max(r1[0] - r0[0], 1e-9)
        return _T(r0[1:4] + a * (r1[1:4] - r0[1:4]), _slerp(r0[4:8], r1[4:8], a))


def _T(p, q) -> np.ndarray:
    T = np.eye(4)
    T[:3, :3] = quat_matrix(*q)
    T[:3, 3] = p
    return T


def nearest(stamps: list, t: float, max_dt: float):
    """Index of the stamp nearest to t within max_dt (stamps sorted), else None."""
    i = bisect.bisect_left(stamps, t)
    best = None
    for j in (i - 1, i):
        if 0 <= j < len(stamps) and abs(stamps[j] - t) <= max_dt and (best is None or
                                                                     abs(stamps[j] - t) < abs(stamps[best] - t)):
            best = j
    return best


def compensated(T_lidar_cam: np.ndarray, T_base_lidar: np.ndarray, T_wb_scan: np.ndarray,
                T_wb_img: np.ndarray) -> np.ndarray:
    """The camera's pose in the scan's LiDAR frame when it exposed at another time."""
    T_wl_scan = T_wb_scan @ T_base_lidar
    T_wl_img = T_wb_img @ T_base_lidar
    return np.linalg.inv(T_wl_scan) @ T_wl_img @ T_lidar_cam


class VoxelColors:
    """Per-voxel colour over all scans: each scan contributes one mean colour per voxel; the spread is the colour
    standard deviation between scans (misalignment and timing errors raise it)."""

    def __init__(self, voxel: float):
        self.voxel = voxel
        self.parts = []

    def add(self, pts_world: np.ndarray, rgb: np.ndarray, painted: np.ndarray) -> None:
        keys = np.floor(pts_world / self.voxel).astype(np.int64)
        uk, inv, cnt = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
        inv = inv.ravel()
        npaint = np.bincount(inv, weights=painted.astype(float), minlength=len(uk))
        mean = np.zeros((len(uk), 3))
        for c in range(3):
            mean[:, c] = np.bincount(inv, weights=np.where(painted, rgb[:, c].astype(float), 0.0),
                                     minlength=len(uk))
        mean /= np.maximum(npaint, 1)[:, None]
        self.parts.append((uk, mean, npaint > 0, cnt))

    def result(self):
        """(centres (M, 3), mean rgb (M, 3) uint8, painted (M,) bool, spread (M,) rgb std, hits (M,))."""
        keys = np.concatenate([p[0] for p in self.parts])
        mean = np.concatenate([p[1] for p in self.parts])
        pnt = np.concatenate([p[2] for p in self.parts]).astype(float)
        hits = np.concatenate([p[3] for p in self.parts]).astype(float)
        uk, inv = np.unique(keys, axis=0, return_inverse=True)
        inv = inv.ravel()
        n = np.bincount(inv, weights=pnt, minlength=len(uk))
        s = np.stack([np.bincount(inv, weights=mean[:, c] * pnt, minlength=len(uk)) for c in range(3)], 1)
        ss = np.stack([np.bincount(inv, weights=mean[:, c] ** 2 * pnt, minlength=len(uk)) for c in range(3)], 1)
        m = s / np.maximum(n, 1)[:, None]
        var = np.maximum(ss / np.maximum(n, 1)[:, None] - m ** 2, 0).mean(1)
        return ((uk + 0.5) * self.voxel, np.clip(np.round(m), 0, 255).astype(np.uint8), n > 0,
                np.where(n >= 2, np.sqrt(var), np.nan), np.bincount(inv, weights=hits, minlength=len(uk)))
