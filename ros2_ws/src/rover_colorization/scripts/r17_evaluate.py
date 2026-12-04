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
Usage: r17_evaluate.py CAPTURE_DIR OUT_DIR [--body-mask]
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


def truth_classes(pts_base, yard):
    """Index into class list (objects..., ground), -1 = neither (excluded)."""
    cls = np.full(len(pts_base), -1)
    tol = 0.04
    for k, o in enumerate(yard["objects"]):
        c, s = np.array(o["xyz"]), np.array(o["size"]) / 2 + tol
        inside = np.all(np.abs(pts_base - c) <= s, axis=1)
        cls = np.where((cls < 0) & inside, k, cls)
    ground = (cls < 0) & (np.abs(pts_base[:, 2] + yard["z0"]) <= tol)
    cls[ground] = len(yard["objects"])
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


def main(cap, out, use_mask=False):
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
    cls = truth_classes(pts_base, yard)
    use = cls >= 0
    pts, pts_base, cls = pts[use], pts_base[use], cls[use]
    ncls = len(yard["objects"]) + 1
    edges = calibrate.lidar_edges(np.where(np.isfinite(scan), scan, np.nan))
    reg = regions(pts_base, T_bl[:3, 3], cls, ncls - 1)
    results = {"points": int(len(pts)), "body_mask": use_mask, "layouts": {}}
    shapes = body_shapes(yard, dims) if use_mask else []
    renders_by_name = {r["name"]: r for r in renders}
    for key, layout in cfg["layouts"].items():
        cams, _, _ = rigmod.build(layout, cfg, dims)
        # The yard keeps one copy of cameras shared by layouts; a renamed duplicate carries the layout prefix.
        rmap = []
        for r in renders:
            cam = r["camera"]
            if cam.startswith(f"{key}_"):
                cam = cam[len(key) + 1:]
            elif any(x["camera"] == f"{key}_{cam}" for x in renders):
                continue
            if cam in cams:
                rmap.append({**r, "camera": cam, "name": r["name"]})
        imgs = images_for(cams, rmap, cap, T_bl)
        front = {n: c for n, c in cams.items() if not layout["cameras"][n].get("rear")}
        masks = {n: bodymask.mask(c, shapes, T_bl) for n, c in front.items()} if use_mask else {}

        def score(cset):
            rgb, src, names, nvis = colorize.colorize(pts, cset, imgs, masks=masks)
            pred, _ = classify(rgb, src, cls, ncls)
            painted = src >= 0
            correct = painted & (pred == cls)
            per = {}
            for rn, m in reg.items():
                n = int(m.sum())
                per[rn] = {"n": n, "coverage": float(painted[m].mean()) if n else None,
                           "accuracy": float(correct[m].sum() / max(painted[m].sum(), 1)) if n else None}
            return per, rgb, src, nvis

        per, rgb, src, nvis = score(front)
        res = {"cameras": len(cams), "front_cameras": len(front), "true": per,
               "body_mask_pct": {n: round(100 * float(m.mean()), 1) for n, m in masks.items()},
               "overlap_2plus": float((nvis[src >= 0] >= 2).mean())}
        for deg in (1.0, 2.0):
            res[f"rot_{deg:g}deg"] = score(rotate_all(front, deg))[0]["tümü"]
        bad = rotate_all(front, 2.0)
        fixed, errs = {}, []
        for n, c in bad.items():
            f, c0, c1 = calibrate.refine(c, edges, imgs[n], mask=masks.get(n))
            a0, _ = calibrate.extrinsic_error(c.T_lidar_cam, front[n].T_lidar_cam)
            a1, _ = calibrate.extrinsic_error(f.T_lidar_cam, front[n].T_lidar_cam)
            fixed[n] = f
            errs.append({"camera": n, "deg_before": round(a0, 2), "deg_after": round(a1, 2),
                         "cost_before": round(c0, 2), "cost_after": round(c1, 2)})
        res["refined_from_2deg"] = score(fixed)[0]["tümü"]
        res["refine"] = errs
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
    lines.append("Düzeltme (yalnız dönme, kenar hizalama): kamera başına açı hatası önce → sonra (°)")
    for key, r in results["layouts"].items():
        lines.append(f"- {key}: " + ", ".join(f"{e['camera']} {e['deg_before']}→{e['deg_after']}" for e in r["refine"]))
    open(path, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--body-mask" in sys.argv[3:])
