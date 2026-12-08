#!/usr/bin/env python3
"""Write the rover camera rig file for one R17 layout (simulation only; read by r17_cameras.xacro and sim.launch.py).

Pinhole cameras render as themselves, fisheye cameras as five 90 deg faces (rig.py). Driving needs less than the
static yard, so faces and images are smaller and slower by default. Values are layout placeholders, not products.
Usage: r17_rig_renders.py LAYOUT OUT.yaml [--face-px 512] [--scale 0.5] [--rate 2]
"""

import argparse
import math
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))

from rover_colorization import rig as rigmod  # noqa: E402


def rpy_from_R(R):
    return (math.atan2(R[2, 1], R[2, 2]), -math.asin(max(-1.0, min(1.0, R[2, 0]))), math.atan2(R[1, 0], R[0, 0]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("layout")
    ap.add_argument("out")
    ap.add_argument("--face-px", type=int, default=512)
    ap.add_argument("--scale", type=float, default=0.5, help="pinhole image size factor")
    ap.add_argument("--rate", type=float, default=2.0)
    a = ap.parse_args()
    load = lambda p: yaml.safe_load(open(os.path.join(ROOT, p), encoding="utf-8"))
    dims = load("config/simulation/sandbox_dimensions.yaml")
    cfg = load("docs/15_research/r17_camera_layouts.yaml")
    _, renders, _ = rigmod.build(cfg["layouts"][a.layout], cfg, dims, face_px=a.face_px)
    cams = []
    for r in renders:
        pin = r["name"] == r["camera"]
        w, h = (int(round(r["width"] * a.scale / 2) * 2), int(round(r["height"] * a.scale / 2) * 2)) if pin \
            else (r["width"], r["height"])
        cams.append({"name": r["name"], "camera": r["camera"], "xyz": [float(v) for v in r["xyz"]],
                     "rpy": [round(float(v), 6) for v in rpy_from_R(r["R"])],
                     "hfov_rad": round(math.radians(r["hfov_deg"]), 6), "hfov_deg": float(r["hfov_deg"]),
                     "width": w, "height": h, "rate_hz": a.rate})
    doc = {"status": "simulation_only", "layout": a.layout,
           "note": "R17 placeholder rig (docs/15_research/r17_camera_layouts.yaml); not a product or mount decision",
           "cameras": cams}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    yaml.safe_dump(doc, open(a.out, "w", encoding="utf-8"), sort_keys=False)
    print(f"{len(cams)} render cameras ({a.layout}) -> {a.out}")


if __name__ == "__main__":
    main()
