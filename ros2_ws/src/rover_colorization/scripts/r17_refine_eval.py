#!/usr/bin/env python3
"""Calibration-tool check on any dataset whose calibration.yaml is the truth (simulation): every non-rear camera
is rotated by DEG about a random axis (seeded), then fixed by edge alignment alone and by the rig step
(calibrate.refine_rig). Reported per seed: angle error before/after per camera, median, method, anchors.
Usage: r17_refine_eval.py DATASET OUT.json [--seeds 7,1,2,3,4,5] [--deg 2]
"""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

from rover_colorization import calibrate, dataset  # noqa: E402
import r17_evaluate as ev  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("out")
    ap.add_argument("--seeds", default="7,1,2,3,4,5")
    ap.add_argument("--deg", type=float, default=2.0)
    a = ap.parse_args()
    ds = dataset.Dataset(a.dataset)
    rear = set(ds.meta.get("rear", []))
    true = {n: c for n, c in ds.cameras.items() if n not in rear and n in ds.images}
    pts = ds.points
    pb = pts @ ds.T_base_lidar[:3, :3].T + ds.T_base_lidar[:3, 3]
    (x0, x1), (y0, y1) = ev.SELF_BOX
    pts = pts[~((pb[:, 0] >= x0) & (pb[:, 0] <= x1) & (pb[:, 1] >= y0) & (pb[:, 1] <= y1))]
    edges = calibrate.lidar_edges(ds.organized())
    err = lambda c, n: round(calibrate.extrinsic_error(c.T_lidar_cam, true[n].T_lidar_cam)[0], 2)
    out = {"dataset": a.dataset, "layout": ds.meta.get("layout"), "deg": a.deg, "cameras": list(true), "seeds": {}}
    for sd in [int(s) for s in a.seeds.split(",") if s]:
        bad = ev.rotate_all(true, a.deg, seed=sd)
        edge = {n: calibrate.refine(c, edges, ds.images[n], mask=ds.masks.get(n))[0] for n, c in bad.items()}
        rig, rep = calibrate.refine_rig(bad, edges, pts, ds.images, masks=ds.masks)
        cams = [{"camera": n, "before": err(bad[n], n), "edge": err(edge[n], n), "rig": err(rig[n], n),
                 "method": rep[n]["method"], "edge_quality": rep[n]["edge_quality"]} for n in bad]
        r = {"cameras": cams, "median_edge": float(np.median([c["edge"] for c in cams])),
             "median_rig": float(np.median([c["rig"] for c in cams])),
             "all_improved_rig": all(c["rig"] < c["before"] for c in cams),
             "anchors": [n for n in rep if rep[n]["anchor"]]}
        out["seeds"][str(sd)] = r
        print(f"seed {sd}: median edge {r['median_edge']:.2f} rig {r['median_rig']:.2f} all improved "
              f"{r['all_improved_rig']} | " + ", ".join(f"{c['camera']} {c['before']}->{c['rig']}"
                                                    f"{'[f]' if c['method'] == 'photometric' else ''}" for c in cams),
              flush=True)
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
