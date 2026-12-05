#!/usr/bin/env python3
"""Intrinsic calibration of a fisheye camera from checkerboard images (R17.4; for the real IMX219-200 when it arrives).

Model: Kannala-Brandt / OpenCV cv2.fisheye (fx, fy, cx, cy, k1..k4), the model rover_colorization.camera.Camera
uses for fisheye lenses. It covers equidistant and equisolid lenses alike, so the open question of the IMX219-200
projection (r17_real_cameras.yaml night_check) is answered by the fit, not assumed. The image circle (largest angle
that is imaged) is measured from the images: the radius inside which pixels are not black.

Take 20-40 sharp images of a flat checkerboard at 0.3-1.5 m, covering the centre AND the outer ring of the circle
(tilted boards, all four sides). Use the sensor mode the colorizer will use (e.g. 3264 x 2464 for C2f).

Output YAML (merge into the hemisphere calibration file; the LiDAR extrinsic comes from calibrate.py):
  width, height, fx, fy, cx, cy, kb_k [4], max_theta_rad, rms_px, images_used, per_image_rms_px
Usage: r17_intrinsic_calib.py IMAGE_DIR OUT.yaml --cols 9 --rows 6 --square 0.05 [--circle-thresh 12]
"""

import argparse
import glob
import math
import os

import cv2
import numpy as np
import yaml


def detect(path, cols, rows):
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        return None, None
    ok, corners = cv2.findChessboardCornersSB(img, (cols, rows), flags=cv2.CALIB_CB_EXHAUSTIVE | cv2.CALIB_CB_ACCURACY)
    return img, (corners.reshape(-1, 1, 2).astype(np.float64) if ok else None)


def circle_theta(images, K, D, thresh):
    """Largest imaged angle: radius (99.5th percentile) of the non-black area around the principal point."""
    acc = None
    for im in images:
        m = im > thresh
        acc = m if acc is None else (acc | m)
    v, u = np.nonzero(acc)
    r = np.hypot((u - K[0, 2]) / K[0, 0], (v - K[1, 2]) / K[1, 1])
    rd = float(np.percentile(r, 99.5))
    # theta_d -> theta with the fitted distortion, on the rising part of the polynomial only (past the boards'
    # angles the fit may turn over; then the circle is beyond the calibrated range and reported as None).
    th = np.linspace(0.0, math.pi, 6284)
    t2 = th * th
    td = th * (1 + t2 * (D[0] + t2 * (D[1] + t2 * (D[2] + t2 * D[3]))))
    rising = np.concatenate([[True], np.cumprod(np.diff(td) > 0).astype(bool)])
    hit = np.nonzero(rising & (td >= rd))[0]
    return (float(th[hit[0]]) if len(hit) else None), rd


def calibrate(obj, img_pts, size):
    K = np.eye(3)
    D = np.zeros((4, 1))
    flags = cv2.fisheye.CALIB_RECOMPUTE_EXTRINSIC | cv2.fisheye.CALIB_FIX_SKEW
    crit = (cv2.TERM_CRITERIA_COUNT + cv2.TERM_CRITERIA_EPS, 200, 1e-9)
    rms, K, D, rvecs, tvecs = cv2.fisheye.calibrate(obj, img_pts, size, K, D, flags=flags, criteria=crit)
    per = []
    for o, p, rv, tv in zip(obj, img_pts, rvecs, tvecs):
        q, _ = cv2.fisheye.projectPoints(o, rv, tv, K, D)
        per.append(float(np.sqrt(np.mean(np.sum((q.reshape(-1, 2) - p.reshape(-1, 2)) ** 2, axis=1)))))
    return rms, K, D.ravel(), per


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images")
    ap.add_argument("out")
    ap.add_argument("--cols", type=int, required=True, help="inner corners along the board width")
    ap.add_argument("--rows", type=int, required=True, help="inner corners along the board height")
    ap.add_argument("--square", type=float, required=True, help="square size in metres")
    ap.add_argument("--circle-thresh", type=int, default=12, help="grey level below which a pixel is black")
    ap.add_argument("--outlier-px", type=float, default=2.0,
                    help="drop images whose rms exceeds this and 5 x the median, then refit (wide-angle boards can "
                         "start from a wrong pose in cv2.fisheye and pull the fit); 0 keeps every image")
    a = ap.parse_args()
    files = sorted(f for e in ("png", "jpg", "jpeg", "bmp") for f in glob.glob(os.path.join(a.images, f"*.{e}")))
    grid = np.zeros((a.rows * a.cols, 1, 3))
    grid[:, 0, :2] = np.mgrid[0:a.cols, 0:a.rows].T.reshape(-1, 2) * a.square
    obj, pts, used, imgs, size = [], [], [], [], None
    for f in files:
        img, c = detect(f, a.cols, a.rows)
        if img is None:
            continue
        imgs.append(img)
        size = (img.shape[1], img.shape[0])
        if c is not None:
            obj.append(grid.copy())
            pts.append(c)
            used.append(os.path.basename(f))
    if len(obj) < 6:
        raise SystemExit(f"only {len(obj)} of {len(files)} images with a detected board; need >= 6")
    rms, K, D, per = calibrate(obj, pts, size)
    dropped = []
    for _ in range(3):
        if a.outlier_px <= 0:
            break
        lim = max(a.outlier_px, 5 * float(np.median(per)))
        keep = [i for i, e in enumerate(per) if e <= lim]
        if len(keep) == len(per) or len(keep) < 6:
            break
        dropped += [(used[i], round(per[i], 2)) for i in range(len(per)) if per[i] > lim]
        obj, pts, used = [obj[i] for i in keep], [pts[i] for i in keep], [used[i] for i in keep]
        rms, K, D, per = calibrate(obj, pts, size)
    max_theta, rd = circle_theta(imgs, K, D, a.circle_thresh)
    doc = {"schema": "ika_fisheye_intrinsics_v0", "model": "equidistant", "note": "Kannala-Brandt (cv2.fisheye)",
           "width": size[0], "height": size[1], "fx": float(K[0, 0]), "fy": float(K[1, 1]),
           "cx": float(K[0, 2]), "cy": float(K[1, 2]), "kb_k": [float(v) for v in D],
           "max_theta_rad": max_theta, "max_theta_deg": math.degrees(max_theta) if max_theta else None,
           "circle_theta_d": rd,
           "rms_px": float(rms), "images_used": len(used), "images_total": len(files),
           "dropped_outliers": [f"{n} ({e} px)" for n, e in dropped],
           "per_image_rms_px": {u: round(e, 3) for u, e in zip(used, per)}}
    yaml.safe_dump(doc, open(a.out, "w", encoding="utf-8"), sort_keys=False)
    print(f"{len(used)}/{len(files)} images ({len(dropped)} outliers dropped), rms {rms:.3f} px, f {K[0, 0]:.1f}/{K[1, 1]:.1f}, "
          f"c ({K[0, 2]:.1f}, {K[1, 2]:.1f}), k {np.round(D, 5).tolist()}, "
          f"circle {f'{math.degrees(2 * max_theta):.1f} deg' if max_theta else 'beyond the calibrated range'}")


if __name__ == "__main__":
    main()
