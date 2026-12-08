#!/usr/bin/env python3
"""Mountable full-hemisphere layouts: symmetric camera pairs (left/right mirror) and centre cameras, scored by the
scan-mesh coverage (rover_colorization.dense.coverage_mesh: a LiDAR point counts when a camera images it, off the
rover body, and the scan mesh is not in front of it). Simulation only.

Units: a mirrored pair on (mast_l, mast_r) or (front_l, front_r), yaw +-a, elevation e, roll r; or one centre
camera on mast_top / mast_low, yaw 0. Greedy over units up to --max-cams cameras (pairs count 2), each step the
unit with the best coverage gain per camera; scenes: the colour-yard scan and every Nth scan of the drives.
--limit caps cameras per lens (e.g. CSI ports). Usage:
r17_symmetric_search.py ROBOT.urdf OUT.json --yard SCAN.npy --drive REC[,REC...] [--lenses imx219_160] [--max-cams 4]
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

from rover_colorization import bodymask, dense, rig as rigmod  # noqa: E402
from rover_colorization.camera import Camera, camera_extrinsic  # noqa: E402

import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("cs", os.path.join(HERE, "r17_coverage_search.py"))
cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urdf")
    ap.add_argument("out")
    ap.add_argument("--yard", required=True)
    ap.add_argument("--drive", required=True)
    ap.add_argument("--every", type=int, default=20)
    ap.add_argument("--lenses", default="imx219_160")
    ap.add_argument("--limit", default="")
    ap.add_argument("--max-cams", type=int, default=4)
    ap.add_argument("--step", type=int, default=4)
    ap.add_argument("--scale", type=float, default=0.5)
    a = ap.parse_args()
    dims = yaml.safe_load(open(os.path.join(ROOT, "config/simulation/sandbox_dimensions.yaml"), encoding="utf-8"))
    T_bl = rigmod.base_lidar(dims)
    shapes = bodymask.shapes_from_urdf(open(a.urdf, encoding="utf-8").read())
    up = T_bl[:3, :3].T @ np.array([0.0, 0.0, 1.0])
    kw = dict(edge_abs=0.2, edge_rel=0.03, up=up, flat_deg=20.0, flat_max_edge=3.0)

    def organized_self(S):
        S = np.array(S, float)
        flat = S.reshape(-1, 3)
        fin = np.isfinite(flat).all(1)
        Pb = np.where(fin[:, None], flat, 0.0) @ T_bl[:3, :3].T + T_bl[:3, 3]
        (x0, x1), (y0, y1) = cs.SELF_BOX
        self_hit = (Pb[:, 0] >= x0) & (Pb[:, 0] <= x1) & (Pb[:, 1] >= y0) & (Pb[:, 1] <= y1)
        flat[~fin | self_hit] = np.nan
        return S

    scenes = [("yard", organized_self(np.load(a.yard)))]
    for rec in a.drive.split(","):
        fs = sorted(os.listdir(os.path.join(rec, "scans")))[5::a.every]
        scenes += [(f"drive:{os.path.basename(os.path.dirname(rec))}:{f[:-4]}",
                    organized_self(np.load(os.path.join(rec, "scans", f)))) for f in fs]
    fins = [np.isfinite(S.reshape(-1, 3)).all(1) for _, S in scenes]
    print(f"scenes {len(scenes)}: " + ", ".join(f"{n.split(':')[-1][:8]} {int(f.sum())}" for (n, _), f in
                                                zip(scenes, fins)), flush=True)
    meshes = [dense.grid_triangles(S, **kw) for _, S in scenes]

    def cam_cov(lens, xyz, yaw, elev, roll):
        model, hfov, (W, H) = cs.LENSES[lens]
        cam = Camera.from_fov("c", model, int(W * a.scale), int(H * a.scale), hfov,
                              camera_extrinsic(xyz, yaw, elev, T_bl, roll))
        m = bodymask.mask(cam, shapes, T_bl, grow_px=2)
        out = []
        for (name, S), fin, (P, tris) in zip(scenes, fins, meshes):
            pts = S.reshape(-1, 3)[fin]
            uv, rng, inside = cam.project(pts, 0.02)
            R = dense.render_range(cam, P, tris, a.step)
            gi = np.clip(np.floor(uv[:, 1] / a.step).astype(int), 0, R.shape[0] - 1)
            gj = np.clip(np.floor(uv[:, 0] / a.step).astype(int), 0, R.shape[1] - 1)
            rm = np.where(inside, R[gi, gj], np.nan)
            ok = inside & ~(rm < rng - (0.10 + 0.03 * rng))
            vi = np.clip(np.round(uv[:, 1]).astype(int), 0, m.shape[0] - 1)
            ui = np.clip(np.round(uv[:, 0]).astype(int), 0, m.shape[1] - 1)
            out.append(ok & ~m[vi, ui])
        return np.concatenate(out), float(m.mean())

    owner = np.concatenate([np.full(int(f.sum()), i) for i, f in enumerate(fins)])
    w = np.where(owner == 0, 0.5 / fins[0].sum(), 0.5 / max(len(owner) - fins[0].sum(), 1))
    units, V = [], []
    t0 = time.time()
    for lens in a.lenses.split(","):
        for (ml, mr), yaw, elev, roll in itertools.product((("mast_l", "mast_r"), ("front_l", "front_r")),
                                                          (30, 45, 60, 75, 90), (-45, -30, -15, 0, 15, 30, 45),
                                                          (0, 90)):
            vl, bl = cam_cov(lens, cs.MOUNTS[ml], yaw, elev, roll)
            vr, br = cam_cov(lens, cs.MOUNTS[mr], -yaw, elev, -roll)
            units.append({"lens": lens, "n": 2, "cams": [
                {"mount": ml, "xyz": list(cs.MOUNTS[ml]), "yaw_deg": yaw, "elev_deg": elev, "roll_deg": roll},
                {"mount": mr, "xyz": list(cs.MOUNTS[mr]), "yaw_deg": -yaw, "elev_deg": elev, "roll_deg": -roll}],
                "body_mask": round(max(bl, br), 3)})
            V.append(vl | vr)
        for mc, elev, roll in itertools.product(("mast_top", "mast_low"), (-60, -45, -30, -15, 0, 15, 30, 45, 60),
                                                (0, 90)):
            v, b = cam_cov(lens, cs.MOUNTS[mc], 0, elev, roll)
            units.append({"lens": lens, "n": 1, "cams": [
                {"mount": mc, "xyz": list(cs.MOUNTS[mc]), "yaw_deg": 0, "elev_deg": elev, "roll_deg": roll}],
                "body_mask": round(b, 3)})
            V.append(v)
        print(f"{lens}: {len(units)} units, {time.time() - t0:.0f} s", flush=True)
    V = np.array(V)
    limits = {k: int(v) for k, v in (x.split(":") for x in a.limit.split(",") if x)}

    def rep(sel):
        cov = V[sel].any(0) if sel else np.zeros(V.shape[1], bool)
        d = owner > 0
        per = [float(cov[owner == i].mean()) for i in range(1, len(scenes))]
        return {"yard": round(float(cov[owner == 0].mean()), 4), "drive": round(float(cov[d].mean()), 4),
                "drive_min_scan": round(min(per), 4) if per else None, "cameras": int(sum(units[j]["n"] for j in sel))}

    results = []
    # exhaustive over combinations of up to 3 units within the camera budget (greedy misses symmetric pairs)
    best = {}
    nU = len(units)
    gain1 = V @ w
    top = list(np.argsort(-gain1)[:60])
    for k in (1, 2, 3):
        for combo in itertools.combinations(top, k):
            ncam = sum(units[j]["n"] for j in combo)
            if ncam > a.max_cams:
                continue
            per_lens = {}
            for j in combo:
                per_lens[units[j]["lens"]] = per_lens.get(units[j]["lens"], 0) + units[j]["n"]
            if any(per_lens.get(l, 0) > lim for l, lim in limits.items()):
                continue
            score = float(V[list(combo)].any(0) @ w)
            if score > best.get(ncam, (-1, None))[0]:
                best[ncam] = (score, combo)
    for ncam in sorted(best):
        score, combo = best[ncam]
        r = rep(list(combo))
        results.append({"cameras": ncam, "score": round(score, 4), "coverage": r,
                        "units": [units[j] for j in combo]})
        print(f"{ncam} cams: {r} <- " + "; ".join(
            f"{units[j]['lens']} " + ", ".join(f"{c['mount']} yaw {c['yaw_deg']} elev {c['elev_deg']} roll "
                                              f"{c['roll_deg']}" for c in units[j]["cams"]) for j in combo), flush=True)
    json.dump({"lenses": a.lenses, "limit": a.limit, "results": results}, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
