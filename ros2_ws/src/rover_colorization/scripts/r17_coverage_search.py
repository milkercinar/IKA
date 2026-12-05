#!/usr/bin/env python3
"""Which cameras colour the whole LiDAR hemisphere? Greedy layout search for real budget lenses (simulation only).

The dome-forward LiDAR (sim mount, pitch 90 deg) sees the hemisphere in front of its sensor plane. Coverage is
the share of LiDAR returns that at least one camera sees (projection + per-camera depth buffer + the rover body
mask from the URDF), the same rule as colorize.colorize. Point sets:
  hemi   synthetic: uniform directions over the LiDAR field of view, each ray to 6 m or to the ground plane
  yard   a colour-yard scan (organized .npy)               (optional, --yard)
  drive  every Nth scan of a recorded drive (rec/scans)    (optional, --drive)
Own-body returns are removed (lidar_self_filter box). Candidates: every lens of --lenses at every mount of
--mounts, yaw/elevation on a grid, roll 0 or 90. Greedy: each step adds the candidate that colours most of the
points not yet coloured (hemi weighs as much as all scans together). Cameras render at --scale of the real size
(coverage does not need full resolution). Lens fields of view come from r17_real_cameras.yaml budget products;
IMX219-160/200 horizontal/vertical are derived from the published diagonal (equidistant model).
Usage: r17_coverage_search.py ROBOT.urdf OUT.json [--yard SCAN.npy] [--drive REC_DIR] [--max-cams 6]
"""

import argparse
import itertools
import json
import os
import sys
import time

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))

from rover_colorization import bodymask, rig as rigmod  # noqa: E402
from rover_colorization.camera import Camera, camera_extrinsic  # noqa: E402
from rover_colorization.colorize import unmasked, visible  # noqa: E402

LENSES = {   # name: (model, hfov deg, sensor px) - see docs/15_research/r17_real_cameras.yaml budget_tr
    "imx219_160": ("equidistant", 128.0, (1640, 1232)),
    "imx219_170": ("equidistant", 136.0, (1640, 1232)),
    "imx219_200": ("equidistant", 160.0, (1640, 1232)),
    "imx179_usb": ("equidistant", 115.0, (1644, 1256)),     # 145 deg diagonal, 3288x2512 binned (derived)
    "imx335_usb": ("pinhole", 92.6, (1920, 1080)),
}
MOUNTS = {   # base_link xyz; placeholders on the LiDAR mast and the hull front, nothing designed or measured
    "mast_l": (0.60, 0.10, 0.50), "mast_r": (0.60, -0.10, 0.50), "mast_top": (0.62, 0.0, 0.56),
    "mast_low": (0.74, 0.0, 0.36), "front_l": (0.84, 0.18, 0.28), "front_r": (0.84, -0.18, 0.28),
}
SELF_BOX = ((-0.70, 0.90), (-0.436, 0.436))


def hemisphere(T_bl, n=40000, reach=6.0, z_ground=-0.12, seed=0):
    rng = np.random.default_rng(seed)
    az = rng.uniform(-np.pi, np.pi, n)
    el = np.arcsin(rng.uniform(0.0, 1.0, n))                 # uniform over the hemisphere (el 0..90 deg)
    d = np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], 1)   # LiDAR frame
    db = d @ T_bl[:3, :3].T
    o = T_bl[:3, 3]
    t = np.full(n, reach)
    down = db[:, 2] < -1e-6
    t[down] = np.minimum(reach, (z_ground - o[2]) / db[down, 2])
    return d * t[:, None]


def self_filter(P, T_bl):
    Pb = P @ T_bl[:3, :3].T + T_bl[:3, 3]
    s = (Pb[:, 0] >= SELF_BOX[0][0]) & (Pb[:, 0] <= SELF_BOX[0][1]) & (Pb[:, 1] >= SELF_BOX[1][0]) & \
        (Pb[:, 1] <= SELF_BOX[1][1])
    return P[~s]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urdf")
    ap.add_argument("out")
    ap.add_argument("--yard")
    ap.add_argument("--drive")
    ap.add_argument("--every", type=int, default=15)
    ap.add_argument("--lenses", default="imx219_160")
    ap.add_argument("--mounts", default=",".join(MOUNTS))
    ap.add_argument("--max-cams", type=int, default=6)
    ap.add_argument("--per-scan", type=int, default=15000, help="random points kept per yard/drive scan")
    ap.add_argument("--scale", type=float, default=0.25)
    ap.add_argument("--yaw-step", type=float, default=15.0)
    ap.add_argument("--limit", default="", help="per-lens camera limits, e.g. imx219_160:2 (CSI ports)")
    ap.add_argument("--elev", default="-60,-45,-30,-15,0,15,30,45,60")
    a = ap.parse_args()
    dims = yaml.safe_load(open(os.path.join(ROOT, "config/simulation/sandbox_dimensions.yaml"), encoding="utf-8"))
    T_bl = rigmod.base_lidar(dims)
    shapes = bodymask.shapes_from_urdf(open(a.urdf, encoding="utf-8").read())
    sets = {"hemi": self_filter(hemisphere(T_bl), T_bl)}
    if a.yard:
        S = np.load(a.yard).reshape(-1, 3)
        sets["yard"] = self_filter(S[np.isfinite(S).all(1)], T_bl)
    if a.drive:
        fs = sorted(os.listdir(os.path.join(a.drive, "scans")))[::a.every]
        for f in fs:
            S = np.load(os.path.join(a.drive, "scans", f)).reshape(-1, 3)
            sets[f"drive_{f[:-4]}"] = self_filter(S[np.isfinite(S).all(1)], T_bl)
    rs = np.random.default_rng(1)
    for k in list(sets):
        if k != "hemi" and len(sets[k]) > a.per_scan:
            sets[k] = sets[k][rs.choice(len(sets[k]), a.per_scan, replace=False)]
    names = list(sets)
    P = np.concatenate([sets[k] for k in names])
    owner = np.concatenate([np.full(len(sets[k]), i) for i, k in enumerate(names)])
    w = np.where(owner == 0, 1.0 / len(sets["hemi"]), 1.0 / max(len(P) - len(sets["hemi"]), 1))
    print(f"points: {', '.join(f'{k} {len(v)}' for k, v in sets.items())}", flush=True)

    cands, vis = [], []
    t0 = time.time()
    yaws = np.arange(-180.0, 180.0, a.yaw_step)
    elevs = [float(e) for e in a.elev.split(",")]
    for lens, mount in itertools.product(a.lenses.split(","), a.mounts.split(",")):
        model, hfov, (W, H) = LENSES[lens]
        w_, h_ = int(W * a.scale), int(H * a.scale)
        for yaw, elev, roll in itertools.product(yaws, elevs, (0.0, 90.0)):
            T = camera_extrinsic(MOUNTS[mount], yaw, elev, T_bl, roll)
            cam = Camera.from_fov("c", model, w_, h_, hfov, T)
            m = bodymask.mask(cam, shapes, T_bl, grow_px=1)
            if m.mean() > 0.6:
                continue
            v = np.zeros(len(P), bool)
            for i in range(len(names)):           # one depth buffer per scene: scenes must not hide each other
                sel = owner == i
                uv, vi = visible(cam, P[sel], margin=0.02, splat_px=1)
                v[sel] = unmasked(vi, uv, m)
            if not v.any():
                continue
            cands.append({"lens": lens, "mount": mount, "xyz": list(MOUNTS[mount]), "yaw_deg": float(yaw),
                          "elev_deg": elev, "roll_deg": roll, "body_mask": round(float(m.mean()), 3)})
            vis.append(np.packbits(v))
        print(f"{lens} @ {mount}: {len(cands)} candidates, {time.time() - t0:.0f} s", flush=True)
    V = np.array([np.unpackbits(x)[:len(P)].astype(bool) for x in vis])

    def report(chosen):
        cov = V[chosen].any(0) if chosen else np.zeros(len(P), bool)
        out = {k: round(float(cov[owner == i].mean()), 4) for i, k in enumerate(names) if not k.startswith("drive_")}
        d = owner >= (2 if a.yard else 1)
        if d.any():
            out["drive"] = round(float(cov[d].mean()), 4)
        return out

    limits = {k: int(v) for k, v in (x.split(":") for x in a.limit.split(",") if x)}
    lens_of = np.array([c["lens"] for c in cands])

    def allowed(sel):
        ok = np.ones(len(cands), bool)
        for lens, lim in limits.items():
            if sum(cands[j]["lens"] == lens for j in sel) >= lim:
                ok &= lens_of != lens
        return ok

    chosen, steps = [], []
    covered = np.zeros(len(P), bool)
    for k in range(a.max_cams):
        gain = (V & ~covered) @ w
        gain[~allowed(chosen)] = -1
        if chosen:
            gain[chosen] = -1
        j = int(np.argmax(gain))
        chosen.append(j)
        covered |= V[j]
        steps.append({"n": k + 1, "added": cands[j], "coverage": report(chosen)})
        print(f"{k + 1} cams: +{cands[j]['lens']} {cands[j]['mount']} yaw {cands[j]['yaw_deg']:.0f} "
              f"elev {cands[j]['elev_deg']:.0f} roll {cands[j]['roll_deg']:.0f} -> {steps[-1]['coverage']}", flush=True)
    # 1-swap polish of the greedy set at every size: replace one camera when it raises the weighted coverage
    polished = []
    for n in range(1, a.max_cams + 1):
        sel = [s for s in chosen[:n]]
        best = float(V[sel].any(0) @ w)
        improved = True
        while improved:
            improved = False
            for i in range(n):
                rest = sel[:i] + sel[i + 1:]
                base = V[rest].any(0) if rest else np.zeros(len(P), bool)
                gain = (V | base) @ w
                gain[~allowed(rest)] = -1
                j = int(np.argmax(gain))
                if gain[j] > best + 1e-6 and j not in sel:
                    sel[i], best, improved = j, float(gain[j]), True
        polished.append({"n": n, "cameras": [cands[j] for j in sel], "coverage": report(sel)})
        print(f"polished {n}: {polished[-1]['coverage']}", flush=True)
    json.dump({"lenses": a.lenses, "mounts": a.mounts, "points": {k: len(v) for k, v in sets.items()},
               "greedy": steps, "polished": polished}, open(a.out, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
