#!/usr/bin/env python3
"""Operator POV demo from a fisheye drive recording (simulation only): what the real cameras deliver and what the
ground station would show.

For one scan of an r17_drive_run.sh recording it writes
  lens_<camera>.png  the real lens image each fisheye gives (e.g. IMX219-200: a 200 deg circle, black corners),
                     composed from the 90 deg render faces (rover_colorization.virtual.compose);
  pov_front.png      a flat virtual camera (default 100 deg, 1280 x 720) looking forward, drawn from those lens
                     images with the LiDAR range per direction (rover_colorization.panorama.view);
  pov_<yaw>.png      extra views for --yaws;
  panorama.png       the 360 x 180 equirectangular view;
  sheet.png          all of them on one sheet.
Nothing here defines a ground-station topic or format (contract 1.6.0 waits for the camera choice, R17 ADR).
Usage: r17_pov_demo.py DRIVE_DIR OUT_DIR [--scan 40] [--hfov 100] [--pitch -10] [--yaws 60,-60]
"""

import argparse
import os
import sys

import cv2
import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))

from rover_colorization import drive, panorama, rig as rigmod, virtual  # noqa: E402
from rover_colorization.camera import rpy_matrix  # noqa: E402


def label(img, text):
    img = img.copy()
    cv2.putText(img, text, (12, 34), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 3, cv2.LINE_AA)
    cv2.putText(img, text, (12, 34), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 1, cv2.LINE_AA)
    return img


def fit(img, w):
    return cv2.resize(img, (w, int(round(img.shape[0] * w / img.shape[1]))), interpolation=cv2.INTER_AREA)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("drive")
    ap.add_argument("out")
    ap.add_argument("--scan", type=int, default=40)
    ap.add_argument("--hfov", type=float, default=100.0)
    ap.add_argument("--pitch", type=float, default=-10.0)
    ap.add_argument("--yaws", default="60,-60")
    ap.add_argument("--max-dt", type=float, default=0.3)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    dims = yaml.safe_load(open(os.path.join(ROOT, "config/simulation/sandbox_dimensions.yaml"), encoding="utf-8"))
    cfg = yaml.safe_load(open(os.path.join(ROOT, "docs/15_research/r17_camera_layouts.yaml"), encoding="utf-8"))
    T_bl = rigmod.base_lidar(dims)
    rd = yaml.safe_load(open(os.path.join(a.drive, "rig.yaml"), encoding="utf-8"))
    lens, _, _ = rigmod.build(cfg["layouts"][rd["layout"]], cfg, dims)
    faces = {c["name"]: rigmod.render_camera({**c, "R": rpy_matrix(*c["rpy"])}, T_bl) for c in rd["cameras"]}
    owner = {c["name"]: c["camera"] for c in rd["cameras"]}
    rec = os.path.join(a.drive, "rec")
    scans = sorted(os.listdir(os.path.join(rec, "scans")))
    f = scans[min(a.scan, len(scans) - 1)]
    ts = int(f[:-4]) * 1e-9
    S = np.load(os.path.join(rec, "scans", f)).reshape(-1, 3)
    pts = S[np.isfinite(S).all(1)]
    imgs = {}
    for n in faces:
        d = os.path.join(rec, "images", n)
        fs = sorted(os.listdir(d)) if os.path.isdir(d) else []
        j = drive.nearest([int(x[:-4]) * 1e-9 for x in fs], ts, a.max_dt)
        if j is not None:
            imgs[n] = cv2.imread(os.path.join(d, fs[j]))[:, :, ::-1]
    lens_imgs, tiles = {}, []
    for name, cam in lens.items():
        fc = {n: c for n, c in faces.items() if owner[n] == name}
        img = virtual.compose(cam, fc, imgs, seam_px=1.0)
        lens_imgs[name] = img
        cv2.imwrite(os.path.join(a.out, f"lens_{name}.png"), img[:, :, ::-1])
        tiles.append(label(fit(img, 640), f"{name} lens image {cam.width}x{cam.height}"))
    front, _, _ = panorama.view(lens, lens_imgs, T_bl, 0.0, a.pitch, a.hfov, 1280, 720, pts_lidar=pts)
    cv2.imwrite(os.path.join(a.out, "pov_front.png"), front[:, :, ::-1])
    views = [label(front, f"POV front {a.hfov:.0f} deg")]
    for y in [float(v) for v in a.yaws.split(",") if v]:
        img, _, _ = panorama.view(lens, lens_imgs, T_bl, y, a.pitch, a.hfov, 1280, 720, pts_lidar=pts)
        cv2.imwrite(os.path.join(a.out, f"pov_{y:+.0f}.png"), img[:, :, ::-1])
        views.append(label(img, f"POV yaw {y:+.0f} deg"))
    pano, _, _ = panorama.render(lens, lens_imgs, T_bl, 1440, 720, pts_lidar=pts)
    cv2.imwrite(os.path.join(a.out, "panorama.png"), pano[:, :, ::-1])
    top = np.concatenate(tiles, 1) if len(tiles) > 1 else tiles[0]
    W = top.shape[1]
    rows = [top, fit(views[0], W)]
    if len(views) > 1:
        rows.append(fit(np.concatenate(views[1:], 1), W))
    rows.append(label(fit(pano, W), "360 panorama"))
    cv2.imwrite(os.path.join(a.out, "sheet.png"), np.concatenate(rows, 0)[:, :, ::-1])
    print(f"scan {f}: {len(imgs)} face images -> {a.out}")


if __name__ == "__main__":
    main()
