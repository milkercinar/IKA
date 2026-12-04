#!/usr/bin/env python3
"""Offline colored map from a recorded drive (r17_drive_record.py), with and without motion compensation.

Every scan is colorized with the nearest image of each rig camera (fisheye faces used as their pinhole renders),
moved into the world with the recorded base pose and accumulated in voxels. Reported: painted share of the LiDAR
voxels (all, and within 4 m of the driven path), and how much the scans disagree about a voxel's colour (spread;
misalignment and timing errors raise it). Colours are appearance only: never a ground-safety statement.
Usage: r17_drive_map.py REC_DIR OUT_DIR [--voxel 0.1] [--max-dt 0.3] [--modes comp,nocomp] [--body-mask URDF]
"""

import argparse
import json
import os
import sys

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))

from rover_colorization import bodymask, drive, rig as rigmod  # noqa: E402
from rover_colorization.camera import rpy_matrix  # noqa: E402
from rover_colorization.colorize import colorize  # noqa: E402


def load_images(rec, names):
    out = {}
    for n in names:
        d = os.path.join(rec, "images", n)
        files = sorted(os.listdir(d)) if os.path.isdir(d) else []
        out[n] = ([int(f[:-4]) * 1e-9 for f in files], [os.path.join(d, f) for f in files])
    return out


def build_masks(cams, urdf_path, T_bl, out_dir):
    """Body masks (bodymask.py) from the vehicle URDF: the pixels where each camera sees the rover itself."""
    os.makedirs(out_dir, exist_ok=True)
    shapes = bodymask.shapes_from_urdf(open(urdf_path, encoding="utf-8").read())
    masks = {}
    for n, cam in cams.items():
        masks[n] = bodymask.mask(cam, shapes, T_bl)
        bodymask.save(os.path.join(out_dir, f"{n}_mask.png"), masks[n])
    return masks


def run(rec, mode, args, cams, T_bl, scans, track, imgs, foot, masks=None):
    import cv2
    vox = drive.VoxelColors(args.voxel)
    used, gaps, path = 0, [], []
    for f in scans:
        ts = int(f[:-4]) * 1e-9
        T_wb = track.at(ts)
        if T_wb is None:
            continue
        pts = np.load(os.path.join(rec, "scans", f)).reshape(-1, 3)
        pts = pts[np.isfinite(pts).all(1)]
        pb = pts @ T_bl[:3, :3].T + T_bl[:3, 3]
        self_hit = (pb[:, 0] > foot[0]) & (pb[:, 0] < foot[1]) & (np.abs(pb[:, 1]) < foot[2]) & (pb[:, 2] > -0.05)
        pts = pts[~self_hit]
        sc, si = {}, {}
        for n, cam in cams.items():
            stamps, files = imgs[n]
            j = drive.nearest(stamps, ts, args.max_dt)
            if j is None:
                continue
            T_wb_img = track.at(stamps[j])
            if T_wb_img is None:
                continue
            gaps.append(abs(stamps[j] - ts))
            T = drive.compensated(cam.T_lidar_cam, T_bl, T_wb, T_wb_img) if mode == "comp" else cam.T_lidar_cam
            sc[n] = cam.with_extrinsic(T)
            si[n] = cv2.imread(files[j])[:, :, ::-1]
        rgb, src, _, _ = colorize(pts, sc, si, masks=masks)
        T_wl = T_wb @ T_bl
        vox.add(pts @ T_wl[:3, :3].T + T_wl[:3, 3], rgb, src >= 0)
        path.append(T_wb[:3, 3])
        used += 1
    return vox.result(), used, gaps, np.array(path)


def topdown(c, rgb, painted, path, out, res=0.05):
    import cv2
    lo, hi = c[:, :2].min(0), c[:, :2].max(0)
    W, H = (np.ceil((hi - lo) / res).astype(int) + 1)
    img = np.full((H, W, 3), 255, np.uint8)
    order = np.argsort(c[:, 2])                         # higher voxels drawn last
    ij = ((c[order, :2] - lo) / res).astype(int)
    col = np.where(painted[order, None], rgb[order], np.array([[60, 60, 60]], np.uint8))
    img[H - 1 - ij[:, 1], ij[:, 0]] = col
    img = img[:, :, ::-1].copy()
    for p in ((path[:, :2] - lo) / res).astype(int):
        cv2.circle(img, (int(p[0]), int(H - 1 - p[1])), 2, (0, 0, 255), -1)
    cv2.imwrite(out, img)


def write_ply(path, c, rgb, painted):
    with open(path, "w") as f:
        f.write(f"ply\nformat ascii 1.0\nelement vertex {int(painted.sum())}\nproperty float x\nproperty float y\n"
                "property float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n")
        for p, q in zip(c[painted], rgb[painted]):
            f.write(f"{p[0]:.3f} {p[1]:.3f} {p[2]:.3f} {q[0]} {q[1]} {q[2]}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rec")
    ap.add_argument("out")
    ap.add_argument("--voxel", type=float, default=0.1)
    ap.add_argument("--max-dt", type=float, default=0.3)
    ap.add_argument("--modes", default="comp,nocomp")
    ap.add_argument("--body-mask", default=None, metavar="URDF",
                    help="mask the pixels where each camera sees the rover (bodymask.py) from this URDF")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    dims = yaml.safe_load(open(os.path.join(ROOT, "config/simulation/sandbox_dimensions.yaml"), encoding="utf-8"))
    env = dims["base_envelope"]
    fp = np.array(env["navigation_footprint_xy_m"])
    foot = (fp[:, 0].min() - 0.1, fp[:, 0].max() + 0.1, np.abs(fp[:, 1]).max() + 0.1)
    rec = yaml.safe_load(open(os.path.join(args.rec, "record.yaml")))
    rig = yaml.safe_load(open(rec["rig"], encoding="utf-8"))
    T_bl = rigmod.base_lidar(dims)
    cams = {c["name"]: rigmod.render_camera({**c, "R": rpy_matrix(*c["rpy"])}, T_bl) for c in rig["cameras"]}
    scans = sorted(os.listdir(os.path.join(args.rec, "scans")))
    track = drive.PoseTrack(np.load(os.path.join(args.rec, "poses.npy")))
    imgs = load_images(args.rec, cams)
    results = {"layout": rig.get("layout"), "scans": len(scans), "voxel_m": args.voxel, "max_dt_s": args.max_dt}
    masks = build_masks(cams, args.body_mask, T_bl, os.path.join(args.out, "masks")) if args.body_mask else None
    if masks is not None:
        results["body_mask_pct"] = {n: round(100 * float(m.mean()), 1) for n, m in masks.items()}
    for mode in args.modes.split(","):
        (c, rgb, painted, spread, hits), used, gaps, path = run(args.rec, mode, args, cams, T_bl, scans, track,
                                                                imgs, foot, masks)
        d = np.min(np.linalg.norm(c[:, None, :2] - path[None, ::5, :2], axis=2), axis=1) if len(path) else \
            np.full(len(c), np.inf)
        near = d <= 4.0
        s = spread[np.isfinite(spread)]
        sn = spread[near & np.isfinite(spread)]
        results[mode] = {
            "scans_used": used, "voxels": int(len(c)), "painted_pct": round(100 * painted.mean(), 1),
            "voxels_near_path_4m": int(near.sum()), "painted_near_path_pct": round(100 * painted[near].mean(), 1),
            "spread_median": round(float(np.median(s)), 1) if len(s) else None,
            "spread_p90": round(float(np.percentile(s, 90)), 1) if len(s) else None,
            "spread_near_median": round(float(np.median(sn)), 1) if len(sn) else None,
            "image_gap_median_s": round(float(np.median(gaps)), 3) if gaps else None,
            "image_gap_max_s": round(float(np.max(gaps)), 3) if gaps else None}
        topdown(c, rgb, painted, path, os.path.join(args.out, f"{mode}_topdown.png"))
        write_ply(os.path.join(args.out, f"{mode}_map.ply"), c, rgb, painted)
        print(mode, results[mode])
    json.dump(results, open(os.path.join(args.out, "results.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
