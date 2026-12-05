#!/usr/bin/env python3
"""Evaluate R17 hemisphere colorization on a colour-yard capture, per camera layout (simulation only).

For every layout of docs/15_research/r17_camera_layouts.yaml:
  coverage  = LiDAR points (own-body returns removed, as lidar_self_filter does) that get a colour
  accuracy  = painted points whose colour is nearest to their own object's colour class (classes = median
              rendered colour of each yard object), i.e. no colour taken from a wrong object
  regions   = front centre, near ground, sides, up, near objects (<= 1.5 m from the LiDAR)
  calibration: every camera's extrinsic rotated by 1 and 2 deg (fixed random axes) -> accuracy; then the edge
              refinement (rotation only) from the 2 deg start -> accuracy and remaining angle error
  pictures:  360 virtual view and a colorized-cloud view per layout
Options:
  --body-mask   colorize and refine with the rover body masks
  --metric colour  accuracy counts the right *colour* (objects of the same colour are one class) and leaves out
                ground points inside an object's tolerance band but outside its footprint (they could be either);
                the object metric is still reported (EXP_COLOR_002 attempt 3)
  --rig-refine  the 2 deg start is fixed by calibrate.refine_rig (edge anchors + photometric) instead of edges only
  --seeds 1,2,3 more 2 deg perturbation seeds for the refinement (reported per seed; the main seed stays 7)
Usage: r17_evaluate.py CAPTURE_DIR OUT_DIR [--body-mask] [--metric colour] [--rig-refine] [--seeds LIST]
"""

import json
import math
import os
import sys

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))

from rover_colorization import bodymask, calibrate, colorize, panorama, rig as rigmod, virtual  # noqa: E402
from rover_colorization.camera import rpy_matrix, transform  # noqa: E402

SELF_BOX = ((-0.70, 0.90), (-0.436, 0.436))       # lidar_self_filter own-body box (x, y) in base_link


def load(p):
    return yaml.safe_load(open(os.path.join(ROOT, p), encoding="utf-8"))


def layout_renders(key, layout, cfg, dims, renders):
    """The captured renders of one layout, keyed to its camera names.

    A capture holds layout-prefixed renders ("<key>_<camera>...") and one unprefixed set. An unprefixed render is
    used only when its pose matches the render this layout expects (rig.build: same xyz and rotation within 1 mm /
    1e-3): EXP_COLOR_011 found C2f evaluated on another layout's unprefixed faces (other yaw/pitch, 3 cm off).
    Returns (render list, names of rejected renders)."""
    _, expected, _ = rigmod.build(layout, cfg, dims)
    exp = {r["name"]: r for r in expected}
    rmap, rejected = [], []
    for r in renders:
        cam, name = r["camera"], r["name"]
        if cam.startswith(f"{key}_"):
            cam, name = cam[len(key) + 1:], name[len(key) + 1:]
        elif any(x["camera"] == f"{key}_{cam}" for x in renders):
            continue
        e = exp.get(name)
        if e is None or e["camera"] != cam:
            continue
        if not (np.allclose(r["xyz"], e["xyz"], atol=1e-3) and np.allclose(np.array(r["R"]), np.array(e["R"]), atol=1e-3)):
            rejected.append(r["name"])
            continue
        rmap.append({**r, "camera": cam})
    return rmap, rejected


def truth_classes(pts_base, yard, exclude_ground_band=False):
    """Index into class list (objects..., ground), -1 = neither (excluded).

    exclude_ground_band: a ground-plane point inside an object's tolerance box but outside its exact footprint
    (e.g. the soil around a 1 cm tile) is ambiguous and left out (EXP_COLOR_002 attempt 2: 90-97 % of such points
    were "wrong" while the colour was the soil's)."""
    cls = np.full(len(pts_base), -1)
    tol = 0.04
    on_ground = np.abs(pts_base[:, 2] + yard["z0"]) <= tol
    ambiguous = np.zeros(len(pts_base), bool)
    for k, o in enumerate(yard["objects"]):
        c, h = np.array(o["xyz"]), np.array(o["size"]) / 2
        inside = np.all(np.abs(pts_base - c) <= h + tol, axis=1)
        if exclude_ground_band:
            off_footprint = np.any(np.abs(pts_base[:, :2] - c[:2]) > h[:2], axis=1)
            ambiguous |= (cls < 0) & inside & on_ground & off_footprint
        cls = np.where((cls < 0) & inside, k, cls)
    ground = (cls < 0) & on_ground
    cls[ground] = len(yard["objects"])
    cls[ambiguous] = -1
    return cls


def images_for(cams, renders, cap_dir, T_bl):
    import cv2
    imgs, faces = {}, {}
    for r in renders:
        p = os.path.join(cap_dir, f"{r['name']}.png")
        if not os.path.exists(p):
            continue
        im = cv2.imread(p)[:, :, ::-1]
        if r["name"] == r["camera"]:
            imgs[r["camera"]] = im
        else:
            faces.setdefault(r["camera"], ({}, {}))
            fc = rigmod.render_camera({**r, "R": np.array(r["R"])}, T_bl)
            faces[r["camera"]][0][r["name"]] = fc
            faces[r["camera"]][1][r["name"]] = im
    for name, (fcams, fimgs) in faces.items():
        if name in cams:
            imgs[name] = virtual.compose(cams[name], fcams, fimgs)
    return imgs


def classify(rgb, src, cls, ncls):
    """Nearest class-median colour (chromaticity + brightness) for every painted point."""
    f = rgb.astype(float)
    feat = np.concatenate([f / np.maximum(f.sum(1, keepdims=True), 1) * 3, f.mean(1, keepdims=True) / 255], 1)
    med = np.full((ncls, feat.shape[1]), np.nan)
    for k in range(ncls):
        m = (src >= 0) & (cls == k)
        if m.sum() >= 20:
            med[k] = np.median(feat[m], axis=0)
    ok = ~np.isnan(med).any(1)
    d = np.linalg.norm(feat[:, None, :] - np.where(ok[:, None], med, 1e9)[None], axis=2)
    return np.argmin(d, axis=1), med


def regions(pts_base, origin, cls, nobj):
    d = pts_base - origin
    r = np.linalg.norm(d, axis=1)
    az = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    el = np.degrees(np.arcsin(np.clip(d[:, 2] / np.maximum(r, 1e-9), -1, 1)))
    horiz = np.hypot(d[:, 0], d[:, 1])
    low = pts_base[:, 2] < -0.08
    return {"tümü": np.ones(len(r), bool), "ön orta ±20°": (np.abs(az) <= 20) & (np.abs(el) <= 20),
            "yakın zemin ≤4 m": low & (horiz <= 4), "yanlar 60–90°": (np.abs(az) >= 60) & (np.abs(el) <= 45),
            "yukarı ≥30°": el >= 30, "yakın nesne ≤1.5 m": (r <= 1.5) & ~low}


def rotate_all(cams, deg, seed=7):
    rng = np.random.default_rng(seed)
    out = {}
    for n, c in cams.items():
        axis = rng.normal(size=3)
        axis /= np.linalg.norm(axis)
        out[n] = c.with_extrinsic(calibrate.perturb(c.T_lidar_cam, axis * deg, [0, 0, 0]))
    return out


def body_shapes(yard, dims):
    """Rover body of the yard rig as bodymask shapes (base_link), from yard.yaml or regenerated."""
    if "body" in yard:
        body, lb = [(b["name"], None, b["xyz"], b["size"]) for b in yard["body"]], yard["lidar_body"]
    else:
        import r17_color_yard as cy
        body, lb = cy.body_parts(dims, load("ros2_ws/src/rover_description/config/visual_assets.yaml"), yard["z0"])
    shapes = [(transform(np.eye(3), xyz), "box", list(size)) for _, _, xyz, size in body]
    shapes.append((transform(rpy_matrix(0.0, math.pi / 2, 0.0), lb["xyz"]), "cylinder", [lb["radius"], lb["length"]]))
    return shapes


def main(cap, out, use_mask=False, metric="object", rig_refine=False, seeds=()):
    import cv2
    os.makedirs(out, exist_ok=True)
    dims = load("config/simulation/sandbox_dimensions.yaml")
    cfg = load("docs/15_research/r17_camera_layouts.yaml")
    yard = yaml.safe_load(open(os.path.join(cap, "world", "yard.yaml")))
    renders = yaml.safe_load(open(os.path.join(cap, "world", "renders.yaml")))
    scan = np.load(os.path.join(cap, "scan.npy"))
    T_bl = rigmod.base_lidar(dims)
    pts_all = scan.reshape(-1, 3)
    valid = np.isfinite(pts_all).all(1)
    pts_base_all = pts_all @ T_bl[:3, :3].T + T_bl[:3, 3]
    selfm = ((pts_base_all[:, 0] >= SELF_BOX[0][0]) & (pts_base_all[:, 0] <= SELF_BOX[0][1])
             & (pts_base_all[:, 1] >= SELF_BOX[1][0]) & (pts_base_all[:, 1] <= SELF_BOX[1][1]))
    keep = valid & ~selfm
    pts, pts_base = pts_all[keep], pts_base_all[keep]
    cls = truth_classes(pts_base, yard, exclude_ground_band=(metric == "colour"))
    use = cls >= 0
    pts, pts_base, cls = pts[use], pts_base[use], cls[use]
    ncls = len(yard["objects"]) + 1
    colour_of = np.array([o["color"] for o in yard["objects"]] + ["ground"])
    edges = calibrate.lidar_edges(np.where(np.isfinite(scan), scan, np.nan), T_base_lidar=T_bl, self_box_xy=SELF_BOX)
    reg = regions(pts_base, T_bl[:3, 3], cls, ncls - 1)
    results = {"points": int(len(pts)), "body_mask": use_mask, "metric": metric, "rig_refine": rig_refine,
               "layouts": {}}
    shapes = body_shapes(yard, dims) if use_mask else []
    renders_by_name = {r["name"]: r for r in renders}
    for key, layout in cfg["layouts"].items():
        cams, _, _ = rigmod.build(layout, cfg, dims)
        # The yard keeps one copy of cameras shared by layouts; a renamed duplicate carries the layout prefix.
        rmap, rejected = layout_renders(key, layout, cfg, dims, renders)
        if rejected:
            print(f"{key}: renders of another pose skipped: {rejected}", flush=True)
        imgs = images_for(cams, rmap, cap, T_bl)
        front = {n: c for n, c in cams.items() if not layout["cameras"][n].get("rear")}
        masks = {n: bodymask.mask(c, shapes, T_bl) for n, c in front.items()} if use_mask else {}

        def score(cset):
            rgb, src, names, nvis = colorize.colorize(pts, cset, imgs, masks=masks)
            pred, _ = classify(rgb, src, cls, ncls)
            painted = src >= 0
            correct = painted & ((colour_of[pred] == colour_of[cls]) if metric == "colour" else (pred == cls))
            per = {}
            for rn, m in reg.items():
                n = int(m.sum())
                per[rn] = {"n": n, "coverage": float(painted[m].mean()) if n else None,
                           "accuracy": float(correct[m].sum() / max(painted[m].sum(), 1)) if n else None}
            if metric == "colour":                 # the object-class figure, on the same points, for comparison
                per["tümü"]["accuracy_object"] = float((painted & (pred == cls)).sum() / max(painted.sum(), 1))
            return per, rgb, src, nvis

        per, rgb, src, nvis = score(front)
        res = {"cameras": len(cams), "front_cameras": len(front), "true": per,
               "body_mask_pct": {n: round(100 * float(m.mean()), 1) for n, m in masks.items()},
               "overlap_2plus": float((nvis[src >= 0] >= 2).mean())}
        for deg in (1.0, 2.0):
            res[f"rot_{deg:g}deg"] = score(rotate_all(front, deg))[0]["tümü"]
        def fix(bad):
            if rig_refine:
                fixed, rep = calibrate.refine_rig(bad, edges, pts, imgs, masks=masks)
            else:
                fixed, rep = {}, {}
                for n, c in bad.items():
                    fixed[n], c0, c1 = calibrate.refine(c, edges, imgs[n], mask=masks.get(n))
                    rep[n] = {"edge_cost_before": round(c0, 2), "edge_cost_after": round(c1, 2), "method": "edge"}
            errs = []
            for n, c in bad.items():
                a0, _ = calibrate.extrinsic_error(c.T_lidar_cam, front[n].T_lidar_cam)
                a1, _ = calibrate.extrinsic_error(fixed[n].T_lidar_cam, front[n].T_lidar_cam)
                errs.append({"camera": n, "deg_before": round(a0, 2), "deg_after": round(a1, 2), **rep[n]})
            return fixed, errs

        fixed, res["refine"] = fix(rotate_all(front, 2.0))
        res["refined_from_2deg"] = score(fixed)[0]["tümü"]
        res["seeds"] = {}
        for sd in seeds:
            fx, errs = fix(rotate_all(front, 2.0, seed=sd))
            res["seeds"][str(sd)] = {"refine": errs, "refined_from_2deg": score(fx)[0]["tümü"]}
        results["layouts"][key] = res
        pano, psrc, _ = panorama.render(cams, imgs, T_bl, width=1440, height=720, pts_lidar=pts)
        cv2.imwrite(os.path.join(out, f"{key}_360.png"), pano[:, :, ::-1])
        cloud_view(pts_base, rgb, src, os.path.join(out, f"{key}_cloud.png"), layout["title"])
        print(key, json.dumps(per["tümü"]), flush=True)
    json.dump(results, open(os.path.join(out, "results.json"), "w"), indent=1, ensure_ascii=False)
    write_table(results, os.path.join(out, "results.md"))


def cloud_view(pts_base, rgb, src, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = np.where((src >= 0)[:, None], rgb / 255.0, np.array([[0.85, 0.85, 0.85]]))
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.2), dpi=100)
    order = np.argsort(pts_base[:, 2])
    axs[0].scatter(-pts_base[order, 1], pts_base[order, 0], c=col[order], s=1.2, linewidths=0)
    axs[0].set_title("üstten (ileri yukarı); gri = renksiz", fontsize=9)
    axs[0].set_xlabel("sağ ← y (m) → sol ters", fontsize=8)
    axs[0].set_aspect("equal")
    axs[0].set_xlim(-6, 6)
    axs[0].set_ylim(-5, 8)
    d = pts_base - np.array([0.68, 0, 0.466])
    az = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    el = np.degrees(np.arcsin(np.clip(d[:, 2] / np.linalg.norm(d, axis=1), -1, 1)))
    axs[1].scatter(-az, el, c=col, s=1.0, linewidths=0)
    axs[1].set_xlim(-100, 100)
    axs[1].set_ylim(-90, 90)
    axs[1].set_title("LiDAR'dan bakış (yön / yükseklik açısı)", fontsize=9)
    axs[1].set_xlabel("← sol   ön   sağ →", fontsize=8)
    fig.suptitle(title + " — renkli LiDAR noktaları (simülasyon renk sahası)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def write_table(results, path):
    regs = list(next(iter(results["layouts"].values()))["true"])
    lines = ["| Düzen | Ön kamera | " + " | ".join(f"{r}: kapsama / doğruluk" for r in regs)
             + " | ≥2 kamera | 1° bozuk | 2° bozuk | 2°'den düzeltme sonrası |", "|---" * (len(regs) + 6) + "|"]
    pct = lambda v: "—" if v is None else f"%{100 * v:.0f}"
    for key, r in results["layouts"].items():
        cells = [f"{pct(r['true'][g]['coverage'])} / {pct(r['true'][g]['accuracy'])}" for g in regs]
        lines.append(f"| {key} | {r['front_cameras']} | " + " | ".join(cells)
                     + f" | {pct(r['overlap_2plus'])} | {pct(r['rot_1deg']['accuracy'])} | {pct(r['rot_2deg']['accuracy'])}"
                     + f" | {pct(r['refined_from_2deg']['accuracy'])} |")
    lines.append("")
    how = "kenar dayanak + fotometrik (refine_rig)" if results.get("rig_refine") else "kenar hizalama"
    lines.append(f"Doğruluk ölçüsü: {'renk sınıfı, zemin bandı hariç' if results.get('metric') == 'colour' else 'nesne sınıfı'}")
    lines.append(f"Düzeltme (yalnız dönme, {how}): kamera başına açı hatası önce → sonra (°); [f] fotometrik, "
                 "[g] gözlenemez (yerinde bırakıldı); ortanca gözlenebilir kameralar üzerinden")
    mark = lambda e: {"photometric": "[f]", "unobservable": "[g]"}.get(e.get("method"), "")
    obs_med = lambda es: np.median([e["deg_after"] for e in es if e.get("method") != "unobservable"] or [np.nan])
    for key, r in results["layouts"].items():
        lines.append(f"- {key}: " + ", ".join(f"{e['camera']} {e['deg_before']}→{e['deg_after']}{mark(e)}" for e in r["refine"])
                     + f" (ortanca {obs_med(r['refine']):.2f})")
        for sd, x in r.get("seeds", {}).items():
            lines.append(f"  - tohum {sd}: " + ", ".join(f"{e['camera']} {e['deg_after']}{mark(e)}" for e in x["refine"])
                         + f" (ortanca {obs_med(x['refine']):.2f}; doğruluk {pct(x['refined_from_2deg']['accuracy'])})")
    open(path, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("capture")
    ap.add_argument("out")
    ap.add_argument("--body-mask", action="store_true")
    ap.add_argument("--metric", choices=("object", "colour"), default="object")
    ap.add_argument("--rig-refine", action="store_true")
    ap.add_argument("--seeds", default="")
    a = ap.parse_args()
    main(a.capture, a.out, a.body_mask, a.metric, a.rig_refine, tuple(int(x) for x in a.seeds.split(",") if x))
