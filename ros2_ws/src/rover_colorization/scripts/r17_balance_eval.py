#!/usr/bin/env python3
"""Cross-camera colour balance test on a calibration dataset (dataset.py format; simulation or real).

Simulation cameras are identical, so the test gives each camera a known random gain per channel (up to
+-SPREAD), then measures the seam error (median colour difference between two cameras on shared points) for:
original images, mis-balanced images and balanced (balance.py) images, plus how well the relative gains are
recovered. On real data (--no-perturb) it reports the seam error before and after balancing only.
Gain error is measured over the cameras linked by shared points; a camera that shares no point with another
(e.g. the rear unit) is listed as not observable.
Usage: r17_balance_eval.py DATASET_DIR OUT.json [--spread 0.2] [--seed 1] [--no-perturb]
"""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from rover_colorization import balance  # noqa: E402
from rover_colorization.dataset import Dataset  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("out")
    ap.add_argument("--spread", type=float, default=0.2)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--no-perturb", action="store_true")
    a = ap.parse_args()
    ds = Dataset(a.dataset)
    pts = ds.points
    res = {"dataset": os.path.abspath(a.dataset), "points": int(len(pts)), "cameras": sorted(ds.images)}
    base = balance.shared_samples(pts, ds.cameras, ds.images)
    res["seam_original"] = round(balance.seam_error(base), 2)
    imgs = ds.images
    true = None
    if not a.no_perturb:
        rng = np.random.default_rng(a.seed)
        true = {n: rng.uniform(1 - a.spread, 1 + a.spread, 3) for n in ds.images}
        imgs = {n: np.clip(im.astype(float) * true[n], 0, 255).astype(np.uint8) for n, im in ds.images.items()}
        res["seam_misbalanced"] = round(balance.seam_error(balance.shared_samples(pts, ds.cameras, imgs)), 2)
    samples = balance.shared_samples(pts, ds.cameras, imgs)
    gains, pairs, linked = balance.solve_gains(samples)
    fixed = balance.apply(imgs, gains)
    res["pairs"] = int(pairs)
    res["seam_balanced"] = round(balance.seam_error(balance.shared_samples(pts, ds.cameras, fixed)), 2)
    res["gains"] = {n: [round(float(v), 4) for v in g] for n, g in gains.items()}
    res["linked"] = sorted(linked)
    res["not_observable"] = sorted(set(ds.images) - set(linked))      # no shared points with any other camera
    if true and linked:
        # gains are relative within the linked set (log-mean zero over it)
        ref = np.exp(np.mean([np.log(true[n]) for n in linked], axis=0))
        err = {n: float(np.max(np.abs(gains[n] / (true[n] / ref) - 1))) for n in linked}
        res["gain_error_max_pct"] = round(100 * max(err.values()), 2)
        res["gain_error_per_camera_pct"] = {n: round(100 * e, 2) for n, e in err.items()}
    json.dump(res, open(a.out, "w"), indent=2)
    print(json.dumps({k: v for k, v in res.items() if k not in ("gains", "gain_error_per_camera_pct")}))


if __name__ == "__main__":
    main()
