#!/usr/bin/env python3
"""R17.4 boz-düzelt with a mount-position error: every front camera is rotated by DEG and shifted by CM about/along
seeded random axes, then fixed by calibrate.refine_rig (rotation only, the position stays the drawing's; with
--position the rig step also corrects the translation).

Reported per layout and seed, colour yard (r17_evaluate colour metric): accuracy with the true calibration, with
the position error alone, with both errors, after refine_rig; per-camera rotation error after and the (unchanged)
position error. Usage: r17_trans_eval.py CAPTURE_DIR OUT.json [--deg 2 --cm 5 --seeds 7,1,2,3,4,5] [--position]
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

from rover_colorization import bodymask, calibrate, colorize, rig as rigmod  # noqa: E402
import r17_evaluate as ev  # noqa: E402


def perturb_all(cams, deg, cm, seed):
    rng = np.random.default_rng(seed)
    out = {}
    for n, c in cams.items():
        ax = rng.normal(size=3)
        ax /= np.linalg.norm(ax)
        tr = rng.normal(size=3)
        tr /= np.linalg.norm(tr)
        out[n] = c.with_extrinsic(calibrate.perturb(c.T_lidar_cam, ax * deg, tr * cm / 100.0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("capture")
    ap.add_argument("out")
    ap.add_argument("--deg", type=float, default=2.0)
    ap.add_argument("--cm", type=float, default=5.0)
    ap.add_argument("--seeds", default="7,1,2,3,4,5")
    ap.add_argument("--position", action="store_true", help="refine_rig position=True")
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
    pts, cls = pts[use], cls[use]
    ncls = len(yard["objects"]) + 1
    colour_of = np.array([o["color"] for o in yard["objects"]] + ["ground"])
    edges = calibrate.lidar_edges(np.where(np.isfinite(scan), scan, np.nan), T_base_lidar=T_bl, self_box_xy=ev.SELF_BOX)
    shapes = ev.body_shapes(yard, dims)
    out = {"deg": a.deg, "cm": a.cm, "position": a.position, "layouts": {}}
    for key, layout in cfg["layouts"].items():
        cams, _, _ = rigmod.build(layout, cfg, dims)
        rmap = []
        for r in renders:
            cam = r["camera"]
            if cam.startswith(f"{key}_"):
                cam = cam[len(key) + 1:]
            elif any(x["camera"] == f"{key}_{cam}" for x in renders):
                continue
            if cam in cams:
                rmap.append({**r, "camera": cam})
        imgs = ev.images_for(cams, rmap, a.capture, T_bl)
        front = {n: c for n, c in cams.items() if not layout["cameras"][n].get("rear") and n in imgs}
        masks = {n: bodymask.mask(c, shapes, T_bl) for n, c in front.items()}

        def acc(cset):
            rgb, src, _, _ = colorize.colorize(pts, cset, imgs, masks=masks)
            pred, _ = ev.classify(rgb, src, cls, ncls)
            painted = src >= 0
            return float(((colour_of[pred] == colour_of[cls]) & painted).sum() / max(painted.sum(), 1))

        res = {"true": acc(front), "seeds": {}}
        for sd in [int(s) for s in a.seeds.split(",") if s]:
            both = perturb_all(front, a.deg, a.cm, sd)
            pos_only = perturb_all(front, 0.0, a.cm, sd)
            fixed, rep = calibrate.refine_rig(both, edges, pts, imgs, masks=masks, position=a.position)
            cams_r = []
            for n in front:
                ang, tr = calibrate.extrinsic_error(fixed[n].T_lidar_cam, front[n].T_lidar_cam)
                cams_r.append({"camera": n, "deg_after": round(ang, 2), "cm": round(100 * tr, 1),
                               "method": rep[n]["method"]})
            res["seeds"][str(sd)] = {"acc_position_only": acc(pos_only), "acc_both": acc(both),
                                     "acc_refined": acc(fixed), "cameras": cams_r}
            s = res["seeds"][str(sd)]
            print(f"{key} seed {sd}: true {res['true']:.4f} pos-only {s['acc_position_only']:.4f} both "
                  f"{s['acc_both']:.4f} refined {s['acc_refined']:.4f} | "
                  + ", ".join(f"{c['camera']} {c['deg_after']} deg {c['cm']} cm" for c in cams_r), flush=True)
        out["layouts"][key] = res
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
