"""Free-space carving of colour-map voxels with the rays of an organized LiDAR scan (EXP_COLOR_019, simulation display).

A far scan's rings skip a pit or trench, so the scan mesh bridges it at the rim level and the colour map keeps that
false "skin" over the hole for good (the map only accumulates). A nearer scan looks into the hole: its rays pass
through the skin and hit the floor. A voxel counts as passed through by a scan when all four rays around its direction
(two rings x two columns) hit clearly beyond it; at grazing ground the lower ring hits the ground in front of the
voxel, so level ground is not carved by a neighbouring ray. A voxel passed through by --carve-min-free scans is removed
from the map and its key is remembered, so a later far scan cannot draw the skin again. A voxel with a map voxel
straight under it (supported) is a layer of a surface and is never removed: rays grazing level ground towards a pit
pass just over the noisy upper ground layer, and removing it showed the paler lower layer as streaks (EXP_COLOR_019).
Appearance only: removing a voxel says nothing about traversability or ground safety. Numpy only (no ROS).
"""

import numpy as np


def scan_layout(scan: np.ndarray, min_range: float = 0.3):
    """Ring elevations and a column azimuth fit of one organized scan (rings x columns x 3, NaN = no return).

    Returns (ring_el, a0, da): ring_el[i] the median elevation (rad) of ring i (rings without a return are
    interpolated), column j looks at azimuth a0 + da * j (da: median step between neighbouring columns). None if the
    scan has too few returns or the ring elevations are not monotonic (not an organized scan)."""
    H, W = scan.shape[:2]
    r = np.linalg.norm(scan, axis=2)
    ok = np.isfinite(r) & (r > min_range)
    if ok.sum() < 3 * max(H, 2) or H < 2 or W < 2:
        return None
    el = np.full(scan.shape[:2], np.nan)
    el[ok] = np.arcsin(np.clip(scan[ok][:, 2] / r[ok], -1.0, 1.0))
    with np.errstate(all="ignore"):
        ring = np.array([np.nanmedian(el[i]) if ok[i].any() else np.nan for i in range(H)])
    have = np.isfinite(ring)
    if have.sum() < 2:
        return None
    idx = np.arange(H)
    ring = np.interp(idx, idx[have], ring[have])
    d = np.diff(ring)
    if not (np.all(d > 0) or np.all(d < 0)):
        return None
    rows, cols = np.nonzero(ok)                            # row-major, the order of scan[ok]
    az = np.arctan2(scan[ok][:, 1], scan[ok][:, 0])
    nxt = (np.diff(rows) == 0) & (np.diff(cols) == 1)
    if not nxt.any():
        return None
    da = float(np.median(np.angle(np.exp(1j * np.diff(az)))[nxt]))
    if abs(da) < 1e-6:
        return None
    a0 = float(np.angle(np.mean(np.exp(1j * (az - da * cols)))))
    return ring, a0, da


def passed_through(points: np.ndarray, scan: np.ndarray, T_ml: np.ndarray, layout, abs_m: float = 0.15,
                   rel: float = 0.03) -> np.ndarray:
    """Bool per map point: all four scan rays around its direction hit farther than its range + (abs_m + rel * hit).

    points (N, 3) in the map frame, T_ml the map <- LiDAR transform of the scan."""
    out = np.zeros(len(points), bool)
    if layout is None or not len(points):
        return out
    ring, a0, da = layout
    H, W = scan.shape[:2]
    p = (points - T_ml[:3, 3]) @ T_ml[:3, :3]               # map -> LiDAR frame
    r = np.linalg.norm(p, axis=1)
    el = np.arcsin(np.clip(p[:, 2] / np.maximum(r, 1e-9), -1.0, 1.0))
    asc = ring[-1] > ring[0]
    re = ring if asc else ring[::-1]
    inside = (el >= re[0]) & (el <= re[-1])
    rf = np.interp(el, re, np.arange(H, dtype=float))
    if not asc:
        rf = (H - 1) - rf
    full = abs(da) * W > 2.0 * np.pi - 1.5 * abs(da)      # a 360 deg scan: the last column neighbours the first
    cf = np.mod((np.arctan2(p[:, 1], p[:, 0]) - a0) * np.sign(da), 2.0 * np.pi) / abs(da)
    if full:
        cf = np.mod(cf, W)
    r0 = np.clip(np.floor(rf).astype(int), 0, H - 2)
    c0 = np.floor(cf).astype(int)
    ok = inside & (full | ((c0 >= 0) & (c0 + 1 < W)))
    c0 = np.mod(c0, W)
    rmin = np.full(len(points), np.inf)
    for dr in (0, 1):
        for dc in (0, 1):
            rr = np.linalg.norm(scan[r0 + dr, (c0 + dc) % W], axis=1)
            fin = np.isfinite(rr)
            ok &= fin                                      # no return (sky, absorbed): no evidence
            rmin = np.minimum(rmin, np.where(fin, rr, -np.inf))
    out[ok] = r[ok] < rmin[ok] - (abs_m + rel * rmin[ok])
    return out


def supported(keys: np.ndarray, sorted_keys: np.ndarray, below: int = 2, z_step: int = 1) -> np.ndarray:
    """Bool per key: a voxel 1..below voxels straight under it exists in sorted_keys (z is the key's lowest field,
    one voxel down = key - z_step)."""
    s = np.zeros(len(keys), bool)
    if not len(sorted_keys):
        return s
    for k in range(1, below + 1):
        q = keys - k * z_step
        i = np.clip(np.searchsorted(sorted_keys, q), 0, len(sorted_keys) - 1)
        s |= sorted_keys[i] == q
    return s
