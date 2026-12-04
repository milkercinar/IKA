#!/usr/bin/env python3
"""Calibration dataset (dataset.py format) from a recorded R17 drive, at a moment the rover stands still.

A second, independent scene for the calibration tool (the colour yard is the first): the survey field seen by
the sim tank's own rig. The first scan with no base motion within +-HOLD s is taken with, for every camera, the
nearest image (fisheye cameras composed from their faces). The true calibration comes from the rig; body masks
from the vehicle URDF written by r17_drive_run.sh.
Usage: r17_drive_dataset.py DRIVE_DIR OUT_DIR [--hold 1.0] [--max-dt 0.3] [--after SIM_S]
"""

import argparse
import os
import sys

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

from rover_colorization import bodymask, dataset, drive, rig as rigmod, virtual  # noqa: E402
from rover_colorization.camera import Camera, rpy_matrix  # noqa: E402
from r17_evaluate import SELF_BOX  # noqa: E402


def still_scan(rec_dir, track, hold, after=0.0):
    for f in sorted(os.listdir(os.path.join(rec_dir, "scans"))):
        t = int(f[:-4]) * 1e-9
        if t < after:
            continue
        a, b, c = track.at(t - hold), track.at(t), track.at(t + hold)
        if a is None or b is None or c is None:
            continue
        if max(np.abs(a - b).max(), np.abs(c - b).max()) < 1e-3:
            return f, t
    return None, None


def nearest_image(rec_dir, name, t, max_dt):
    d = os.path.join(rec_dir, "images", name)
    if not os.path.isdir(d):
        return None
    files = sorted(os.listdir(d))
    ts = np.array([int(f[:-4]) * 1e-9 for f in files])
    if not len(ts):
        return None
    i = int(np.argmin(np.abs(ts - t)))
    return os.path.join(d, files[i]) if abs(ts[i] - t) <= max_dt else None


def main():
    import cv2
    ap = argparse.ArgumentParser()
    ap.add_argument("drive")
    ap.add_argument("out")
    ap.add_argument("--hold", type=float, default=1.0)
    ap.add_argument("--max-dt", type=float, default=0.3)
    ap.add_argument("--after", type=float, default=0.0, help="first still scan after this sim time (s)")
    a = ap.parse_args()
    load = lambda p: yaml.safe_load(open(os.path.join(ROOT, p), encoding="utf-8"))
    dims, cfg = load("config/simulation/sandbox_dimensions.yaml"), load("docs/15_research/r17_camera_layouts.yaml")
    rec_dir = os.path.join(a.drive, "rec")
    rig = yaml.safe_load(open(os.path.join(a.drive, "rig.yaml"), encoding="utf-8"))
    layout = cfg["layouts"][rig["layout"]]
    T_bl = rigmod.base_lidar(dims)
    track = drive.PoseTrack(np.load(os.path.join(rec_dir, "poses.npy")))
    f, t = still_scan(rec_dir, track, a.hold, a.after)
    if f is None:
        sys.exit("no still scan")
    renders = {c["name"]: rigmod.render_camera({**c, "R": rpy_matrix(*c["rpy"])}, T_bl) for c in rig["cameras"]}
    full, _, _ = rigmod.build(layout, cfg, dims)
    cams, imgs, faces = {}, {}, {}
    for c in rig["cameras"]:
        p = nearest_image(rec_dir, c["name"], t, a.max_dt)
        if p is None:
            continue
        im = cv2.imread(p)[:, :, ::-1]
        if c["name"] == c["camera"]:
            cams[c["name"]], imgs[c["name"]] = renders[c["name"]], im
        else:
            faces.setdefault(c["camera"], ({}, {}))
            faces[c["camera"]][0][c["name"]], faces[c["camera"]][1][c["name"]] = renders[c["name"]], im
    for name, (fc, fi) in faces.items():
        if len(fc) < 5:
            continue                           # a fisheye needs all its faces
        fx = full[name]
        s = 0.5                                 # faces are 512 px: compose at half the sensor size
        w, h = int(fx.width * s) // 2 * 2, int(fx.height * s) // 2 * 2
        hfov = layout["cameras"][name]["fov_deg"][0]
        cams[name] = Camera.from_fov(name, "equidistant", w, h, hfov, fx.T_lidar_cam)
        imgs[name] = virtual.compose(cams[name], fc, fi)
    shapes = bodymask.shapes_from_urdf(open(os.path.join(a.drive, "robot.urdf"), encoding="utf-8").read())
    masks = {n: bodymask.mask(c, shapes, T_bl) for n, c in cams.items()}
    scan = np.load(os.path.join(rec_dir, "scans", f))
    rear = [n for n, c in layout["cameras"].items() if c.get("rear")]
    dataset.write(a.out, scan, imgs, cams, T_bl,
                  {"platform": "simulation_r17_drive_still", "layout": rig["layout"], "scan": f, "time_s": round(t, 3),
                   "rear": rear, "start": "true", "self_box_xy": [list(v) for v in SELF_BOX]}, masks=masks)
    print(f"{rig['layout']}: scan {f} t={t:.2f} s, {len(cams)} cameras -> {a.out}")


if __name__ == "__main__":
    main()
