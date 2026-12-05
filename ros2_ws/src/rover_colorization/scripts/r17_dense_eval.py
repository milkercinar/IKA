#!/usr/bin/env python3
"""EXP_COLOR_007: dense (camera-resolution) colour cloud against painting only the LiDAR points (simulation only).

Two inputs, one report each:
  yard  CAPTURE_DIR  colour yard capture (r17_run_yard.sh): colour accuracy with the r17_evaluate colour metric (one
                     shared set of class colours, from the per-point painting), points per scan, depth hold-out error
  drive DRIVE_DIR    recorded drive (r17_drive_run.sh, rig.yaml + rec/): over every --every-th scan: points per scan,
                     coloured points per m2 of ground 2-8 m around the rover, depth hold-out error, time per scan;
                     plus top-down views of the accumulated maps (points 0.1 m voxels, dense 0.05 m voxels)
Hold-out (depth completion check): the odd LiDAR rings are removed, the depth is completed from the even rings
only and compared with the removed rings where they are the nearest surface (twice the real ring spacing, so a
harder case than the full scan). Dense points are appearance data only, never a ground-safety statement.
Usage: r17_dense_eval.py {yard|drive} IN OUT.json [--layouts R1_zedgs_4,...] [--step 2] [--every 10]
"""

import argparse
import json
import os
import sys
import time

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

from rover_colorization import bodymask, colorize, dense, drive, rig as rigmod  # noqa: E402
from rover_colorization.camera import rpy_matrix  # noqa: E402
import r17_evaluate as ev  # noqa: E402


def sky_share(rgb):
    """Share of blue-dominant colours (the simulated sky; the survey field has almost no blue surface)."""
    if not len(rgb):
        return None
    c = rgb.astype(int)
    return round(float(((c[:, 2] >= c[:, 0] + 15) & (c[:, 2] >= c[:, 1] + 8)).mean()), 4)


def mesh_kw(a, T_bl):
    up = None if a.flat_deg <= 0 else T_bl[:3, :3].T @ np.array([0.0, 0.0, 1.0])
    return dict(edge_abs=a.edge_abs, edge_rel=a.edge_rel, up=up, flat_deg=a.flat_deg, flat_max_edge=a.flat_max_edge)


def organized(scan, keep_mask=None):
    """The scan as rings x columns x 3 with dropped points as NaN (the grid mesh needs the ring structure)."""
    S = np.array(scan, dtype=float)
    if keep_mask is not None:
        flat = S.reshape(-1, 3)
        flat[~keep_mask] = np.nan
    return S


def holdout(cams, scan, masks, step, kw):
    if scan.ndim != 3:
        return None
    errs, covs = [], []
    for n, cam in cams.items():
        e, cv = dense.holdout_error_grid(cam, scan, step, mask=(masks or {}).get(n), **kw)
        errs.append(e)
        covs.append(cv)
    e = np.concatenate(errs) if errs else np.zeros(0)
    return e, float(np.mean(covs)) if covs else 0.0


def stats(e):
    if e is None or not len(e):
        return None
    return {"n": int(len(e)), "median_m": round(float(np.median(e)), 4), "p90_m": round(float(np.percentile(e, 90)), 4),
            "share_over_0.2m": round(float(np.mean(e > 0.2)), 4)}


def yard(a, dims, cfg, T_bl):
    y = yaml.safe_load(open(os.path.join(a.inp, "world", "yard.yaml")))
    renders = yaml.safe_load(open(os.path.join(a.inp, "world", "renders.yaml")))
    scan = np.load(os.path.join(a.inp, "scan.npy"))
    P = scan.reshape(-1, 3)
    ok = np.isfinite(P).all(1)
    Pb = P @ T_bl[:3, :3].T + T_bl[:3, 3]
    (x0, x1), (y0, y1) = ev.SELF_BOX
    keep = ok & ~((Pb[:, 0] >= x0) & (Pb[:, 0] <= x1) & (Pb[:, 1] >= y0) & (Pb[:, 1] <= y1))
    pts = P[keep]
    cls_all = ev.truth_classes(Pb[keep], y, exclude_ground_band=True)
    ncls = len(y["objects"]) + 1
    colour_of = np.array([o["color"] for o in y["objects"]] + ["ground"])
    shapes = ev.body_shapes(y, dims)
    out = {}
    for key in a.layouts.split(","):
        layout = cfg["layouts"][key]
        cams, _, _ = rigmod.build(layout, cfg, dims)
        rmap = []
        for r in renders:
            cam = r["camera"]
            if cam.startswith(f"{key}_"):
                cam = cam[len(key) + 1:]
            elif any(x["camera"] == f"{key}_{cam}" for x in renders):
                continue
            if cam in cams:
                rmap.append({**r, "camera": cam})
        imgs = ev.images_for(cams, rmap, a.inp, T_bl)
        cams = {n: c for n, c in cams.items() if n in imgs}
        masks = {n: bodymask.mask(c, shapes, T_bl) for n, c in cams.items()}
        t = time.time()
        rgb, src, _, _ = colorize.colorize(pts, cams, imgs, margin=a.margin, masks=masks)
        t_pts = time.time() - t
        use = cls_all >= 0
        pred, med = ev.classify(rgb[use], src[use], cls_all[use], ncls)
        painted = src[use] >= 0
        acc_pts = float(((colour_of[pred] == colour_of[cls_all[use]]) & painted).sum() / max(painted.sum(), 1))
        t = time.time()
        dp, dc, dk = dense.dense_points_grid(organized(scan, keep), cams, imgs, step=a.step, masks=masks,
                                             **mesh_kw(a, T_bl))
        t_dense = time.time() - t
        db = dp @ T_bl[:3, :3].T + T_bl[:3, 3]
        dcls = ev.truth_classes(db, y, exclude_ground_band=True)
        du = dcls >= 0
        f = dc[du].astype(float)
        feat = np.concatenate([f / np.maximum(f.sum(1, keepdims=True), 1) * 3, f.mean(1, keepdims=True) / 255], 1)
        okm = ~np.isnan(med).any(1)
        d = np.linalg.norm(feat[:, None, :] - np.where(okm[:, None], med, 1e9)[None], axis=2)
        dpred = np.argmin(d, axis=1)
        acc_dense = float((colour_of[dpred] == colour_of[dcls[du]]).mean()) if du.any() else None
        ho = holdout(cams, organized(scan, keep), masks, a.step, mesh_kw(a, T_bl))
        front = {n: c for n, c in cams.items() if not layout["cameras"][n].get("rear")}
        cov = dense.coverage_mesh(organized(scan, keep), front, step=2, masks=masks, margin=a.margin, **mesh_kw(a, T_bl))
        out[key] = {"coverage_mesh": round(float(cov[keep].mean()), 4),"points_painted": int((src >= 0).sum()), "dense_points": int(len(dp)),
                    "ratio": round(len(dp) / max(int((src >= 0).sum()), 1), 2),
                    "accuracy_points": round(acc_pts, 4), "accuracy_dense": round(acc_dense, 4) if acc_dense else None,
                    "dense_points_with_truth": int(du.sum()), "time_points_s": round(t_pts, 3),
                    "time_dense_s": round(t_dense, 3), "holdout": stats(ho[0]) if ho else None,
                    "holdout_coverage": round(ho[1], 3) if ho else None}
        print(key, json.dumps(out[key], ensure_ascii=False), flush=True)
    return out


def ground_density(pts_base, z_ground, r0=2.0, r1=8.0, tol=0.08):
    h = np.hypot(pts_base[:, 0], pts_base[:, 1])
    g = (np.abs(pts_base[:, 2] - z_ground) <= tol) & (h >= r0) & (h <= r1)
    return float(g.sum() / (np.pi * (r1 ** 2 - r0 ** 2)))


def topdown(c, rgb, out, res=0.05, bounds=None):
    """Top-down view (highest voxel drawn last); bounds (xmin, ymin, xmax, ymax) to compare maps on one window."""
    import cv2
    if not len(c):
        return
    lo, hi = (np.array(bounds[:2]), np.array(bounds[2:])) if bounds else (c[:, :2].min(0), c[:, :2].max(0))
    W, H = (np.round((hi - lo) / res).astype(int) + 1)
    img = np.full((H, W, 3), 255, np.uint8)
    inb = np.all((c[:, :2] >= lo) & (c[:, :2] <= hi), axis=1)
    c, rgb = c[inb], rgb[inb]
    order = np.argsort(c[:, 2])
    ij = np.round((c[order, :2] - lo) / res - 0.5).astype(int)
    ij = np.clip(ij, 0, [W - 1, H - 1])
    img[H - 1 - ij[:, 1], ij[:, 0]] = rgb[order]
    cv2.imwrite(out, img[:, :, ::-1])


def drive_eval(a, dims, cfg, T_bl):
    import cv2
    rec = os.path.join(a.inp, "rec")
    rig = yaml.safe_load(open(os.path.join(a.inp, "rig.yaml"), encoding="utf-8"))
    cams = {c["name"]: rigmod.render_camera({**c, "R": rpy_matrix(*c["rpy"])}, T_bl) for c in rig["cameras"]}
    urdf = os.path.join(a.inp, "robot.urdf")
    masks = None
    if os.path.exists(urdf):
        shapes = bodymask.shapes_from_urdf(open(urdf, encoding="utf-8").read())
        masks = {n: bodymask.mask(c, shapes, T_bl) for n, c in cams.items()}
    lm = rigmod.lens_masks(rig, cfg, dims)            # fisheye faces: only the part inside the real lens image
    if lm:
        masks = masks or {}
        for n, m in lm.items():
            masks[n] = m | masks[n] if masks.get(n) is not None else m
    env = dims["base_envelope"]
    fp = np.array(env["navigation_footprint_xy_m"])
    foot = (fp[:, 0].min() - 0.1, fp[:, 0].max() + 0.1, np.abs(fp[:, 1]).max() + 0.1)
    z_ground = -dims["tracked_base"]["base_link_height_above_ground_m"]
    track = drive.PoseTrack(np.load(os.path.join(rec, "poses.npy")))
    scans = sorted(os.listdir(os.path.join(rec, "scans")))
    stamps = {}
    for n in cams:
        d = os.path.join(rec, "images", n)
        fs = sorted(os.listdir(d)) if os.path.isdir(d) else []
        stamps[n] = ([int(f[:-4]) * 1e-9 for f in fs], [os.path.join(d, f) for f in fs])
    vp, vd = drive.VoxelColors(0.1), drive.VoxelColors(0.05)
    rows, errs, covs = [], [], []
    for i, f in enumerate(scans):
        ts = int(f[:-4]) * 1e-9
        T_wb = track.at(ts)
        if T_wb is None:
            continue
        S = np.load(os.path.join(rec, "scans", f))
        Pall = S.reshape(-1, 3)
        fin = np.isfinite(Pall).all(1)
        pb = np.where(fin[:, None], Pall, 0.0) @ T_bl[:3, :3].T + T_bl[:3, 3]
        self_hit = (pb[:, 0] > foot[0]) & (pb[:, 0] < foot[1]) & (np.abs(pb[:, 1]) < foot[2]) & (pb[:, 2] > -0.05)
        S = organized(S, fin & ~self_hit) if S.ndim == 3 else S
        P = Pall[fin & ~self_hit]
        sc, si = {}, {}
        for n, cam in cams.items():
            st, files = stamps[n]
            j = drive.nearest(st, ts, a.max_dt)
            if j is None:
                continue
            T_wb_img = track.at(st[j])
            if T_wb_img is None:
                continue
            sc[n] = cam.with_extrinsic(drive.compensated(cam.T_lidar_cam, T_bl, T_wb, T_wb_img))
            si[n] = cv2.imread(files[j])[:, :, ::-1]
        if not sc:
            continue
        sm = {n: masks[n] for n in sc} if masks else None
        t = time.time()
        rgb, src, _, _ = colorize.colorize(P, sc, si, margin=a.margin, masks=sm)
        t_pts = time.time() - t
        t = time.time()
        dp, dc, _ = dense.dense_points_grid(S, sc, si, step=a.step, masks=sm, **mesh_kw(a, T_bl))
        t_dense = time.time() - t
        T_wl = T_wb @ T_bl
        painted = src >= 0
        vp.add(P @ T_wl[:3, :3].T + T_wl[:3, 3], rgb, painted)
        if len(dp):
            vd.add(dp @ T_wl[:3, :3].T + T_wl[:3, 3], dc.astype(float), np.ones(len(dp), bool))
        if i % a.every:
            continue
        db = dp @ T_bl[:3, :3].T + T_bl[:3, 3]
        pbk = P @ T_bl[:3, :3].T + T_bl[:3, 3]
        row = {"scan": f, "points_painted": int(painted.sum()), "dense_points": int(len(dp)),
               "ground_per_m2_points": round(ground_density(pbk[painted], z_ground), 1),
               "ground_per_m2_dense": round(ground_density(db, z_ground), 1),
               "time_points_s": round(t_pts, 3), "time_dense_s": round(t_dense, 3), "cameras": len(sc),
               "sky_share_points": sky_share(rgb[painted]), "sky_share_dense": sky_share(dc)}
        if S.ndim == 3:
            fin_s = np.isfinite(S.reshape(-1, 3)).all(1)
            row["coverage_mesh"] = round(float(dense.coverage_mesh(S, sc, step=2, masks=sm, margin=a.margin, **mesh_kw(a, T_bl))[fin_s]
                                                .mean()), 4)
        ho = holdout(sc, S, sm, a.step, mesh_kw(a, T_bl))
        if ho:
            errs.append(ho[0])
            covs.append(ho[1])
        rows.append(row)
        print(json.dumps(row), flush=True)
    e = np.concatenate(errs) if errs else None
    med = lambda k: float(np.median([r[k] for r in rows])) if rows else None
    out = {"layout": rig.get("layout"), "scans_evaluated": len(rows), "step": a.step,
           "median_points_painted": med("points_painted"), "median_dense_points": med("dense_points"),
           "median_ratio": round(float(np.median([r["dense_points"] / max(r["points_painted"], 1) for r in rows])), 2)
           if rows else None,
           "median_ground_per_m2_points": med("ground_per_m2_points"), "median_ground_per_m2_dense": med("ground_per_m2_dense"),
           "median_time_points_s": med("time_points_s"), "median_time_dense_s": med("time_dense_s"),
           "median_coverage_mesh": med("coverage_mesh") if rows and "coverage_mesh" in rows[0] else None,
           "min_coverage_mesh": min(r["coverage_mesh"] for r in rows) if rows and "coverage_mesh" in rows[0] else None,
           "median_sky_share_points": med("sky_share_points"), "median_sky_share_dense": med("sky_share_dense"),
           "p90_time_dense_s": float(np.percentile([r["time_dense_s"] for r in rows], 90)) if rows else None,
           "holdout": stats(e), "holdout_coverage": round(float(np.mean(covs)), 3) if covs else None, "rows": rows}
    odir = os.path.splitext(a.out)[0]
    os.makedirs(odir, exist_ok=True)
    path = np.array([track.at(int(f[:-4]) * 1e-9)[:2, 3] for f in scans if track.at(int(f[:-4]) * 1e-9) is not None])
    mid = path.mean(0) if len(path) else np.zeros(2)
    bounds = (mid[0] - 12, mid[1] - 12, mid[0] + 12, mid[1] + 12)          # the same 24 m window for both maps
    for name, v in (("points_0.1m", vp), ("dense_0.05m", vd)):
        if v.parts:
            c, col, painted, _, _ = v.result()
            vres = 0.1 if name.startswith("points") else 0.05
            topdown(c[painted], col[painted], os.path.join(odir, f"{name}_topdown.png"), res=vres, bounds=bounds)
            out[f"map_voxels_{name}"] = int(painted.sum())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("yard", "drive"))
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--layouts", default="R1_zedgs_4,R2_isx031_fish_2,R3_mixed_4")
    ap.add_argument("--step", type=int, default=2)
    ap.add_argument("--margin", type=float, default=0.02,
                    help="image-border margin for point painting and coverage (0 for cube faces: seams are internal)")
    ap.add_argument("--every", type=int, default=10)
    ap.add_argument("--max-dt", type=float, default=0.3)
    ap.add_argument("--edge-abs", type=float, default=0.2)
    ap.add_argument("--edge-rel", type=float, default=0.03)
    ap.add_argument("--flat-deg", type=float, default=20.0, help="> 0: level triangles may be up to --flat-max-edge")
    ap.add_argument("--flat-max-edge", type=float, default=3.0)
    a = ap.parse_args()
    dims, cfg = ev.load("config/simulation/sandbox_dimensions.yaml"), ev.load("docs/15_research/r17_camera_layouts.yaml")
    T_bl = rigmod.base_lidar(dims)
    res = yard(a, dims, cfg, T_bl) if a.mode == "yard" else drive_eval(a, dims, cfg, T_bl)
    res = {"mode": a.mode, "input": a.inp, "step": a.step, "edge_abs": a.edge_abs, "edge_rel": a.edge_rel,
           "flat_deg": a.flat_deg, "flat_max_edge": a.flat_max_edge, "result": res}
    json.dump(res, open(a.out, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
