#!/usr/bin/env python3
"""Check r17_intrinsic_calib.py on synthetic checkerboard images through a known fisheye lens (simulation only).

The IMX219-200 projection is not published (r17_real_cameras.yaml night_check: equidistant would crop the 200 deg
circle top/bottom, equisolid would fit it whole). This script ray-traces a flat checkerboard (anti-aliased, slight
blur and noise) through a ground-truth lens of either kind, runs the same calibration as for the real camera and
reports how well the fitted Kannala-Brandt model reproduces the true lens: angle error over the field, focal
length, principal point and the measured image circle.
Usage: r17_intrinsic_sim.py OUT_DIR [--truth equisolid|equidistant] [--f 388.4] [--size 1640x1232] [--circle 200]
       [--n 30] [--seed 1]
"""

import argparse
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def theta_of_r(model, r, f):
    if model == "equidistant":
        return r / f
    return 2.0 * np.arcsin(np.clip(r / (2.0 * f), -1.0, 1.0))


def r_of_theta(model, th, f):
    return f * th if model == "equidistant" else 2.0 * f * np.sin(th / 2.0)


def rot(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def render(model, f, W, H, cx, cy, tmax, R, t, cols, rows, sq, rng, ss=3):
    """Image of a board (cols+1 x rows+1 squares, one white square margin) at camera pose x_cam = R x_board + t."""
    img = np.zeros((H, W))
    n = R[:, 2]                                   # board normal in the camera frame
    for oy in range(ss):
        for ox in range(ss):
            v, u = np.mgrid[0:H, 0:W].astype(float)
            u += (ox + 0.5) / ss - 0.5
            v += (oy + 0.5) / ss - 0.5
            x, y = (u - cx), (v - cy)
            r = np.hypot(x, y)
            th = theta_of_r(model, r, f)
            phi = np.arctan2(y, x)
            d = np.stack([np.sin(th) * np.cos(phi), np.sin(th) * np.sin(phi), np.cos(th)], -1)
            den = d @ n
            s = (t @ n) / np.where(np.abs(den) > 1e-9, den, 1e-9)
            p = d * s[..., None] - t                  # camera point minus t
            pb = p @ R                                # board coordinates (R^T (x - t))
            X, Y = pb[..., 0], pb[..., 1]
            onb = (s > 0) & (X >= -sq) & (X <= (cols + 1) * sq) & (Y >= -sq) & (Y <= (rows + 1) * sq)
            chk = ((np.floor(X / sq) + np.floor(Y / sq)) % 2 == 0)
            inner = (X >= 0) & (X <= (cols + 1) * sq) & (Y >= 0) & (Y <= (rows + 1) * sq)
            val = np.where(onb, np.where(inner & chk, 25.0, 230.0), 110.0)
            val = np.where(th > tmax, 0.0, val)
            img += val
    img /= ss * ss
    img = cv2.GaussianBlur(img, (0, 0), 0.6)
    img += rng.normal(0, 2.0, img.shape)
    return np.clip(np.round(img), 0, 255).astype(np.uint8)


def corners_cam(R, t, cols, rows, sq):
    g = np.mgrid[1:cols + 1, 1:rows + 1].T.reshape(-1, 2) * sq     # inner corners in board coordinates
    pb = np.concatenate([g, np.zeros((len(g), 1))], 1)
    return pb @ R.T + t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--truth", default="equisolid", choices=("equisolid", "equidistant"))
    ap.add_argument("--f", type=float, default=388.4)
    ap.add_argument("--size", default="1640x1232")
    ap.add_argument("--circle", type=float, default=200.0)
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--cols", type=int, default=9)
    ap.add_argument("--rows", type=int, default=6)
    ap.add_argument("--square", type=float, default=0.05)
    a = ap.parse_args()
    W, H = (int(v) for v in a.size.split("x"))
    cx, cy = W / 2 - 0.5 + 3.7, H / 2 - 0.5 - 2.1          # a slightly off-centre principal point (realistic)
    tmax = math.radians(a.circle / 2)
    rng = np.random.default_rng(a.seed)
    img_dir = os.path.join(a.out, "images")
    os.makedirs(img_dir, exist_ok=True)
    k = 0
    tries = 0
    while k < a.n and tries < 5000:
        tries += 1
        # Board centre direction up to 85 deg off axis, 0.3-0.8 m away; the board turned towards the camera +-50 deg.
        th = math.radians(rng.uniform(0, 85) if k % 3 else rng.uniform(0, 40))
        ph = rng.uniform(-math.pi, math.pi)
        dist = rng.uniform(0.3, 0.8)
        dirc = np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
        centre = dirc * dist
        z = -dirc                                         # board normal faces the camera
        up = np.array([0.0, 1.0, 0.0]) if abs(z[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
        xax = np.cross(up, z)
        xax /= np.linalg.norm(xax)
        yax = np.cross(z, xax)
        R0 = np.stack([xax, yax, z], 1)
        R = R0 @ rot(rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(-math.pi, math.pi))
        size = np.array([(a.cols + 1) * a.square, (a.rows + 1) * a.square, 0.0])
        t = centre - R @ (size / 2)
        pc = corners_cam(R, t, a.cols, a.rows, a.square)
        rr = np.linalg.norm(pc, axis=1)
        thc = np.arccos(np.clip(pc[:, 2] / rr, -1, 1))
        if (thc > tmax - math.radians(3)).any():
            continue
        if np.dot(R[:, 2], -centre / np.linalg.norm(centre)) < 0.35:       # too oblique to see
            continue
        rc = r_of_theta(a.truth, thc, a.f)
        phc = np.arctan2(pc[:, 1], pc[:, 0])
        u, v = cx + rc * np.cos(phc), cy + rc * np.sin(phc)
        if (u < 8).any() or (u > W - 9).any() or (v < 8).any() or (v > H - 9).any():
            continue
        img = render(a.truth, a.f, W, H, cx, cy, tmax, R, t, a.cols, a.rows, a.square, rng)
        cv2.imwrite(os.path.join(img_dir, f"board_{k:03d}.png"), img)
        k += 1
    truth = {"model": a.truth, "f": a.f, "cx": cx, "cy": cy, "width": W, "height": H, "circle_deg": a.circle,
             "images": k}
    yaml.safe_dump(truth, open(os.path.join(a.out, "truth.yaml"), "w"))
    calib = os.path.join(a.out, "calib.yaml")
    rc_ = subprocess.run([sys.executable, os.path.join(HERE, "r17_intrinsic_calib.py"), img_dir, calib, "--cols",
                          str(a.cols), "--rows", str(a.rows), "--square", str(a.square)], capture_output=True, text=True)
    print(rc_.stdout.strip(), rc_.stderr.strip()[-500:])
    if rc_.returncode:
        raise SystemExit(rc_.returncode)
    c = yaml.safe_load(open(calib))
    K = c["kb_k"]

    def fit_r(th):
        t2 = th * th
        return c["fx"] * th * (1 + t2 * (K[0] + t2 * (K[1] + t2 * (K[2] + t2 * K[3]))))

    ths = np.radians(np.arange(0.5, a.circle / 2 + 1e-6, 0.5))
    err_px = np.abs(fit_r(ths) - r_of_theta(a.truth, ths, a.f))
    px_per_deg = np.gradient(r_of_theta(a.truth, ths, a.f), np.degrees(ths))
    err_deg = err_px / px_per_deg
    lim = lambda deg: float(err_deg[np.degrees(ths) <= deg].max())
    res = {"truth": truth, "rms_px": c["rms_px"], "images_used": c["images_used"],
           "f_fit": [c["fx"], c["fy"]], "f_true": a.f,
           "centre_error_px": float(math.hypot(c["cx"] - cx, c["cy"] - cy)),
           "angle_error_max_deg": {"<=60": lim(60), "<=80": lim(80), "<=90": lim(90), "<=100": lim(a.circle / 2)},
           "circle_fit_deg": c["max_theta_deg"] * 2 if c["max_theta_deg"] else None, "circle_true_deg": a.circle, "kb_k": K}
    json.dump(res, open(os.path.join(a.out, "result.json"), "w"), indent=1)
    print("R17 intrinsic sim " + json.dumps(res))


if __name__ == "__main__":
    main()
