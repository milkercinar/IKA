#!/usr/bin/env python3
"""Calibration-tool check on any dataset whose calibration.yaml is the truth (simulation): every non-rear camera
is rotated by DEG about a random axis (seeded; with --cm also shifted by CM along another), then fixed by edge alignment alone and by the rig step
(calibrate.refine_rig). Reported per seed: angle error before/after per camera, median, method, anchors.
Reported also: position error (cm) per camera; --position runs refine_rig with position=True.
Usage: r17_refine_eval.py DATASET OUT.json [--seeds 7,1,2,3,4,5] [--deg 2] [--cm 0] [--position]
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
    ap.add_argument("--cm", type=float, default=0.0)
    ap.add_argument("--position", action="store_true")
    a = ap.parse_args()
    ds = dataset.Dataset(a.dataset)
    rear = set(ds.meta.get("rear", []))
    true = {n: c for n, c in ds.cameras.items() if n not in rear and n in ds.images}
    pts = ds.points
    pb = pts @ ds.T_base_lidar[:3, :3].T + ds.T_base_lidar[:3, 3]
    (x0, x1), (y0, y1) = ev.SELF_BOX
    pts = pts[~((pb[:, 0] >= x0) & (pb[:, 0] <= x1) & (pb[:, 1] >= y0) & (pb[:, 1] <= y1))]
    edges = calibrate.lidar_edges(ds.organized(), T_base_lidar=ds.T_base_lidar,
                                  self_box_xy=ds.meta.get("self_box_xy", ev.SELF_BOX))
    err = lambda c, n: round(calibrate.extrinsic_error(c.T_lidar_cam, true[n].T_lidar_cam)[0], 2)
    cm = lambda c, n: round(100 * calibrate.extrinsic_error(c.T_lidar_cam, true[n].T_lidar_cam)[1], 1)
    out = {"dataset": a.dataset, "layout": ds.meta.get("layout"), "deg": a.deg, "cm": a.cm, "position": a.position, "cameras": list(true), "seeds": {}}
    for sd in [int(s) for s in a.seeds.split(",") if s]:
        if a.cm:
            from r17_trans_eval import perturb_all
            bad = perturb_all(true, a.deg, a.cm, sd)
        else:
            bad = ev.rotate_all(true, a.deg, seed=sd)
        edge = {n: calibrate.refine(c, edges, ds.images[n], mask=ds.masks.get(n))[0] for n, c in bad.items()}
        rig, rep = calibrate.refine_rig(bad, edges, pts, ds.images, masks=ds.masks, position=a.position)
        cams = [{"camera": n, "before": err(bad[n], n), "edge": err(edge[n], n), "rig": err(rig[n], n), "cm_before": cm(bad[n], n), "cm_rig": cm(rig[n], n),
                 "method": rep[n]["method"], "edge_quality": rep[n]["edge_quality"],
                 "photometric_quality": rep[n].get("photometric_quality")} for n in bad]
        obs = [c for c in cams if c["method"] != "unobservable"]
        r = {"cameras": cams, "median_edge": float(np.median([c["edge"] for c in cams])),
             "median_rig": float(np.median([c["rig"] for c in cams])),
             "median_rig_observable": float(np.median([c["rig"] for c in obs])) if obs else None,
             "unobservable": [c["camera"] for c in cams if c["method"] == "unobservable"],
             "unobservable_unchanged": all(abs(c["rig"] - c["before"]) < 1e-6 for c in cams if c["method"] == "unobservable"),
             "all_improved_rig": all(c["rig"] < c["before"] for c in cams),
             "all_observable_improved": all(c["rig"] < c["before"] for c in obs),
             "median_cm_rig": float(np.median([c["cm_rig"] for c in cams])),
             "median_cm_rig_observable": float(np.median([c["cm_rig"] for c in obs])) if obs else None,
             "anchors": [n for n in rep if rep[n]["anchor"]]}
        out["seeds"][str(sd)] = r
        tag = {"photometric": "[f]", "unobservable": "[g]"}
        print(f"seed {sd}: median edge {r['median_edge']:.2f} rig {r['median_rig']:.2f} observable "
              f"{r['median_rig_observable']} cm {r['median_cm_rig']:.1f} all observable improved {r['all_observable_improved']} unobservable "
              f"{r['unobservable']} | " + ", ".join(f"{c['camera']} {c['before']}->{c['rig']}{tag.get(c['method'], '')}"
                                                     for c in cams), flush=True)
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
