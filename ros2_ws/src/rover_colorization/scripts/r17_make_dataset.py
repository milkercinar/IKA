#!/usr/bin/env python3
"""Turn a colour-yard capture into a calibration dataset for one layout (dataset.py format).

Fisheye cameras are composed from their render faces; body masks (<camera>_mask.png) come from the yard rig body. With --perturb DEG every camera's extrinsic is rotated by
DEG about a fixed random axis (a "bad mount drawing" start for the calibration tool test); the true calibration is
kept as calibration_true.yaml next to it.
Usage: r17_make_dataset.py CAPTURE_DIR LAYOUT OUT_DIR [--perturb DEG]
"""

import argparse
import os
import sys

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

from rover_colorization import bodymask, dataset, rig as rigmod  # noqa: E402
from rover_colorization.camera import save_calibration  # noqa: E402
import r17_evaluate as ev  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("capture")
    ap.add_argument("layout")
    ap.add_argument("out")
    ap.add_argument("--perturb", type=float, default=0.0)
    a = ap.parse_args()
    dims = ev.load("config/simulation/sandbox_dimensions.yaml")
    cfg = ev.load("docs/15_research/r17_camera_layouts.yaml")
    layout = cfg["layouts"][a.layout]
    renders = yaml.safe_load(open(os.path.join(a.capture, "world", "renders.yaml")))
    cams, _, T_bl = rigmod.build(layout, cfg, dims)
    rmap = [r for r in renders if r["camera"] in cams]
    imgs = ev.images_for(cams, rmap, a.capture, T_bl)
    cams = {n: c for n, c in cams.items() if n in imgs}
    start = ev.rotate_all(cams, a.perturb) if a.perturb else cams
    yard = yaml.safe_load(open(os.path.join(a.capture, "world", "yard.yaml")))
    shapes = ev.body_shapes(yard, dims)
    masks = {n: bodymask.mask(c, shapes, T_bl) for n, c in cams.items()}       # mask follows the true mount
    dataset.write(a.out, np.load(os.path.join(a.capture, "scan.npy")), imgs, start, T_bl,
                  {"platform": "simulation_r17_color_yard", "layout": a.layout,
                   "start": f"true rotated {a.perturb} deg" if a.perturb else "true",
                   "rear": [n for n, c in layout["cameras"].items() if c.get("rear")],
                   "self_box_xy": [list(v) for v in ev.SELF_BOX]}, masks=masks)
    if a.perturb:
        save_calibration(os.path.join(a.out, "calibration_true.yaml"), cams, {"platform": "simulation_r17_color_yard"})
    print(f"{len(imgs)} cameras -> {a.out}")


if __name__ == "__main__":
    main()
