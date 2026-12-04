#!/usr/bin/env python3
"""R17.2 check: one front camera, R17 colorizer (rover_colorization) against the R15 front colorizer
(rover_perception.colorize, used read-only with its node defaults) on the same colour-yard capture and points.

Reported per method: coverage (painted share of the points the camera images), accuracy with the colour metric of
r17_evaluate (--metric colour: right colour class, ground band left out), and the same in the near-object region.
Usage: r17_r15_compare.py CAPTURE_DIR OUT.json [--layout C_4_units --camera front]
"""

import argparse
import json
import os
import sys

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "rover_perception"))

from rover_colorization import colorize, rig as rigmod  # noqa: E402
from rover_perception import colorize as r15  # noqa: E402
import r17_evaluate as ev  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("capture")
    ap.add_argument("out")
    ap.add_argument("--layout", default="C_4_units")
    ap.add_argument("--camera", default="front")
    a = ap.parse_args()
    dims = ev.load("config/simulation/sandbox_dimensions.yaml")
    cfg = ev.load("docs/15_research/r17_camera_layouts.yaml")
    yard = yaml.safe_load(open(os.path.join(a.capture, "world", "yard.yaml")))
    renders = yaml.safe_load(open(os.path.join(a.capture, "world", "renders.yaml")))
    scan = np.load(os.path.join(a.capture, "scan.npy"))
    T_bl = rigmod.base_lidar(dims)
    P = scan.reshape(-1, 3)
    ok = np.isfinite(P).all(1)
    Pb = P @ T_bl[:3, :3].T + T_bl[:3, 3]
    (x0, x1), (y0, y1) = ev.SELF_BOX
    keep = ok & ~((Pb[:, 0] >= x0) & (Pb[:, 0] <= x1) & (Pb[:, 1] >= y0) & (Pb[:, 1] <= y1))
    pts, pb = P[keep], Pb[keep]
    cls = ev.truth_classes(pb, yard, exclude_ground_band=True)
    use = cls >= 0
    pts, pb, cls = pts[use], pb[use], cls[use]
    ncls = len(yard["objects"]) + 1
    colour_of = np.array([o["color"] for o in yard["objects"]] + ["ground"])
    cams, _, _ = rigmod.build(cfg["layouts"][a.layout], cfg, dims)
    cam = cams[a.camera]
    rmap = [r for r in renders if r["camera"] == a.camera]
    img = ev.images_for({a.camera: cam}, rmap, a.capture, T_bl)[a.camera]
    reg = ev.regions(pb, T_bl[:3, 3], cls, ncls - 1)
    _, _, inside = cam.project(pts)

    # R17: single camera, depth buffer, nearest-centre rule trivially this camera
    rgb17, src17, _, _ = colorize.colorize(pts, {a.camera: cam}, {a.camera: img})
    # R15: node defaults (min depth 0.1 m, 4 px cells, 0.2 m + 5 % tolerance), nearest-pixel colour
    K = np.array([[cam.fx, 0, cam.cx], [0, cam.fy, cam.cy], [0, 0, 1]])
    intr = r15.Intrinsics(cam.width, cam.height, K, np.zeros(0), "")
    res = r15.colorize(pts, np.linalg.inv(cam.T_lidar_cam), np.eye(4), np.ascontiguousarray(img[:, :, ::-1]), intr)
    pc = r15.transform(np.linalg.inv(cam.T_lidar_cam), pts)
    uv, ins = r15.project(pc, intr, 0.1)
    vis15 = r15.visible(uv, pc[:, 2], ins, intr.width, 4, 0.2, 0.05)
    packed = r15.sample_rgb(np.ascontiguousarray(img[:, :, ::-1]), uv[vis15])
    rgb15 = np.zeros((len(pts), 3), np.uint8)
    rgb15[vis15] = np.stack([(packed >> 16) & 255, (packed >> 8) & 255, packed & 255], 1).astype(np.uint8)
    src15 = np.where(vis15, 0, -1)
    assert int(vis15.sum()) == res.visible

    out = {"layout": a.layout, "camera": a.camera, "points_in_image": int(inside.sum()), "methods": {}}
    # one shared set of class colours (from R17's painting) so both are judged by the same yardstick
    _, med = ev.classify(rgb17, src17, cls, ncls)
    for name, rgb, src in (("R17", rgb17, src17), ("R15", rgb15, src15)):
        f = rgb.astype(float)
        feat = np.concatenate([f / np.maximum(f.sum(1, keepdims=True), 1) * 3, f.mean(1, keepdims=True) / 255], 1)
        okm = ~np.isnan(med).any(1)
        d = np.linalg.norm(feat[:, None, :] - np.where(okm[:, None], med, 1e9)[None], axis=2)
        pred = np.argmin(d, axis=1)
        painted = src >= 0
        correct = painted & (colour_of[pred] == colour_of[cls])
        per = {}
        for rn, m in reg.items():
            m = m & inside
            n = int(m.sum())
            per[rn] = {"n": n, "coverage": float(painted[m].mean()) if n else None,
                       "accuracy": float(correct[m].sum() / max(painted[m].sum(), 1)) if n else None}
        out["methods"][name] = per
        print(name, json.dumps({k: per[k] for k in ("tümü", "yakın nesne ≤1.5 m")}), flush=True)
    json.dump(out, open(a.out, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
