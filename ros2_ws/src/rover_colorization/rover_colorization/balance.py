"""Colour consistency between cameras (R17.3): per-camera, per-channel gains from the points two cameras share.

Even identical camera models differ in exposure and white balance (Sensors 2025, arXiv 2509.25859); unbalanced,
the colored map shows seams where the chosen camera changes. Model: a camera sees gain_k * true colour per
channel. For every LiDAR point visible in cameras a and b, log c_a - log c_b = g_a - g_b. The gains are the
least-squares solution with their log mean held at zero (no absolute colour is invented: only the cameras are
made to agree). Near-black and saturated samples are skipped.
"""

from __future__ import annotations

import numpy as np

from .colorize import sample, unmasked, visible


def shared_samples(pts: np.ndarray, cameras: dict, images: dict, margin: float = 0.05, masks: dict | None = None,
                   **vis_kw):
    """{name: (visible mask (N,), rgb (N, 3) float, nan where not visible)} for every camera with an image."""
    out = {}
    for n, cam in cameras.items():
        if n not in images:
            continue
        uv, vis = visible(cam, pts, margin, **vis_kw)
        vis = unmasked(vis, uv, (masks or {}).get(n))
        rgb = np.full((len(pts), 3), np.nan)
        if vis.any():
            rgb[vis] = sample(images[n], uv[vis])
        out[n] = (vis, rgb)
    return out


def solve_gains(samples: dict, lo: float = 12.0, hi: float = 243.0, max_pairs: int = 20000, seed: int = 0):
    """(gains {name: (3,) array}, pairs used, linked camera names). Gains are relative within the linked set
    (cameras joined by shared points); a camera without overlap keeps gain 1 and is not linked: its gain is
    not observable from the data."""
    names = list(samples)
    k = {n: i for i, n in enumerate(names)}
    rows, rhs = [], []
    rng = np.random.default_rng(seed)
    pairs = 0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            both = samples[a][0] & samples[b][0]
            ca, cb = samples[a][1][both], samples[b][1][both]
            ok = ((ca > lo) & (ca < hi) & (cb > lo) & (cb < hi)).all(1)
            ca, cb = ca[ok], cb[ok]
            if len(ca) < 30:
                continue
            if len(ca) > max_pairs:
                sel = rng.choice(len(ca), max_pairs, replace=False)
                ca, cb = ca[sel], cb[sel]
            # one robust equation per pair (median of the log ratios) keeps big overlaps from dominating
            rows.append((k[a], k[b], len(ca)))
            rhs.append(np.median(np.log(ca) - np.log(cb), axis=0))
            pairs += len(ca)
    gains = {n: np.ones(3) for n in names}
    if not rows:
        return gains, 0, []
    linked = sorted({r[0] for r in rows} | {r[1] for r in rows})
    col = {c: j for j, c in enumerate(linked)}
    A = np.zeros((len(rows) + 1, len(linked)))
    w = np.zeros(len(rows) + 1)
    for r, (a, b, cnt) in enumerate(rows):
        A[r, col[a]], A[r, col[b]] = 1.0, -1.0
        w[r] = np.sqrt(np.log1p(cnt))
    A[-1, :] = 1.0                                      # log-mean zero
    w[-1] = 10.0
    B = np.vstack([np.array(rhs), np.zeros((1, 3))])
    g, *_ = np.linalg.lstsq(A * w[:, None], B * w[:, None], rcond=None)
    for c, j in col.items():
        gains[names[c]] = np.exp(g[j])
    return gains, pairs, [names[c] for c in linked]


def apply(images: dict, gains: dict) -> dict:
    return {n: np.clip(np.asarray(im, float) / gains.get(n, np.ones(3)), 0, 255).astype(np.uint8)
            for n, im in images.items()}


def seam_error(samples: dict, lo: float = 12.0, hi: float = 243.0) -> float:
    """Median absolute colour difference (0-255, mean over channels) between two cameras seeing the same point."""
    names, diffs = list(samples), []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            both = samples[a][0] & samples[b][0]
            ca, cb = samples[a][1][both], samples[b][1][both]
            ok = ((ca > lo) & (ca < hi) & (cb > lo) & (cb < hi)).all(1)
            if ok.sum():
                diffs.append(np.abs(ca[ok] - cb[ok]).mean(1))
    return float(np.median(np.concatenate(diffs))) if diffs else float("nan")
