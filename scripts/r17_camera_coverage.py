#!/usr/bin/env python3
"""R17 camera layout comparison, offline geometry only (no Gazebo, no images).

For each layout in docs/15_research/r17_camera_layouts.yaml, every simulated LiDAR ray (dome-forward Airy 96
placeholder pattern from config/simulation/sensor_models.yaml, mount from sandbox_dimensions.yaml) gets a target
point: its flat-ground hit within range, otherwise a point at --far metres. A point is colourable when at least
one front camera has it inside its image (away from the lens edge) and the straight segment camera -> point is not
blocked by the hull, tracks, the placeholder front module, the LiDAR body or its mast. The same test at --near
metres along each ray shows what parallax and the LiDAR body cost close to the rover.

Every camera number is a placeholder for comparison; nothing here selects a product or claims a capability.

Usage: r17_camera_coverage.py [--out DIR] [--far 20] [--near 1.0]
"""

import argparse
import math
import os

import numpy as np
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return yaml.safe_load(f)


def rot(yaw_deg, elev_deg):
    """Columns: camera axis (forward), image right, image down, in base_link."""
    y, e = math.radians(yaw_deg), math.radians(elev_deg)
    fwd = np.array([math.cos(e) * math.cos(y), math.cos(e) * math.sin(y), math.sin(e)])
    right = np.array([math.sin(y), -math.cos(y), 0.0])
    down = np.cross(fwd, right)
    return np.stack([fwd, right, down], axis=1)


def project(cam, pts, px, margin):
    """Return (inside mask, pixels per degree at each point) for points (N, 3) in base_link."""
    R = rot(cam["yaw_deg"], cam["elev_deg"])
    v = (pts - np.asarray(cam["xyz"], float)) @ R          # (fwd, right, down)
    w, h = px
    hf, vf = (math.radians(a) for a in cam["fov_deg"])
    theta = np.arccos(np.clip(v[:, 0] / np.maximum(np.linalg.norm(v, axis=1), 1e-9), -1, 1))
    if cam["model"] == "pinhole":
        fx = (w / 2) / math.tan(hf / 2)
        fy = (h / 2) / math.tan(vf / 2)
        ok = v[:, 0] > 1e-6
        u = np.where(ok, fx * v[:, 1] / np.maximum(v[:, 0], 1e-6), np.inf)
        q = np.where(ok, fy * v[:, 2] / np.maximum(v[:, 0], 1e-6), np.inf)
        ppd = fx * math.pi / 180 * np.cos(theta) ** 2      # radial pixels per degree, falls off the axis
    else:                                                 # equidistant fisheye: r = f * theta
        f = (w / 2) / (hf / 2)
        phi = np.arctan2(v[:, 2], v[:, 1])
        u, q = f * theta * np.cos(phi), f * theta * np.sin(phi)
        ok = np.ones(len(v), bool)
        ppd = np.full(len(v), f * math.pi / 180)
    inside = ok & (np.abs(u) <= (1 - margin) * w / 2) & (np.abs(q) <= (1 - margin) * h / 2)
    return inside, ppd


def seg_box_hit(a, b, lo, hi):
    """Segments a[i] -> b (N, 3) against an axis-aligned box: True where the open segment passes through it."""
    d = b - a
    t0, t1 = np.full(len(b), 1e-4), np.full(len(b), 1 - 1e-4)
    for k in range(3):
        with np.errstate(divide="ignore", invalid="ignore"):
            ta, tb = (lo[k] - a[:, k]) / d[:, k], (hi[k] - a[:, k]) / d[:, k]
        par = np.abs(d[:, k]) < 1e-12
        out = par & ((a[:, k] < lo[k]) | (a[:, k] > hi[k]))
        tmin, tmax = np.where(par, -np.inf, np.minimum(ta, tb)), np.where(par, np.inf, np.maximum(ta, tb))
        t0, t1 = np.maximum(t0, tmin), np.minimum(t1, tmax)
        t0 = np.where(out, np.inf, t0)
    return t0 <= t1


def occluders(dims, vis):
    tb = dims["tracked_base"]
    gz = -tb["base_link_height_above_ground_m"]
    ch, tr = tb["chassis"], tb["track"]
    top = ch["ground_clearance_m"] + ch["height_m"] + gz
    boxes = {"hull": ((-ch["length_m"] / 2, -ch["width_m"] / 2, gz + ch["ground_clearance_m"]),
                      (ch["length_m"] / 2, ch["width_m"] / 2, top))}
    for s in (1, -1):
        yc = s * tr["separation_m"] / 2
        boxes[f"track{s:+d}"] = ((-tr["length_m"] / 2, yc - tr["width_m"] / 2, gz),
                                 (tr["length_m"] / 2, yc + tr["width_m"] / 2, gz + tr["height_m"]))
    m = dims["sensor_mounts"]
    gd, gs = m["ground_detector_link"]["xyz"], vis["sensor_markers"]["ground_detector"]["size"]
    boxes["front_module"] = (tuple(gd[k] - gs[k] / 2 for k in range(3)), tuple(gd[k] + gs[k] / 2 for k in range(3)))
    lx, ly, lz = m["lidar_link"]["xyz"]
    lm = vis["sensor_markers"]["lidar"]
    r, hh = lm["radius"], lm["height"] / 2                 # dome axis along +x (pitch 90 deg): body length along x
    boxes["lidar_body"] = ((lx - hh, ly - r, lz - r), (lx + hh, ly + r, lz + r))
    mr = lm["mast_radius"]
    boxes["lidar_mast"] = ((lx - mr, ly - mr, top), (lx + mr, ly + mr, lz - r))
    return boxes, gz


def lidar_rays(dims, models):
    lx, ly, lz = dims["sensor_mounts"]["lidar_link"]["xyz"]
    pitch = dims["sensor_mounts"]["lidar_link"]["rpy"][1]
    L = models["lidar"]
    az = np.linspace(L["horizontal"]["min_angle_rad"], L["horizontal"]["max_angle_rad"], L["horizontal"]["samples"],
                     endpoint=False)
    el = np.linspace(L["vertical"]["min_angle_rad"], L["vertical"]["max_angle_rad"], L["vertical"]["samples"])
    A, E = np.meshgrid(az, el)
    d = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1).reshape(-1, 3)
    c, s = math.cos(pitch), math.sin(pitch)
    Ry = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([lx, ly, lz]), d @ Ry.T, L["range"]["max_m"]


def regions(d, ground, gpts, origin):
    az = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    el = np.degrees(np.arcsin(np.clip(d[:, 2], -1, 1)))
    horiz = np.hypot(gpts[:, 0] - origin[0], gpts[:, 1] - origin[1])
    return {
        "tümü": np.ones(len(d), bool),
        "ön orta (±20°)": (np.abs(az) <= 20) & (np.abs(el) <= 20),
        "yakın zemin (≤ 4 m)": ground & (horiz <= 4.0),
        "yanlar (60–90°)": (np.abs(az) >= 60) & (np.abs(el) <= 45),
        "yukarı (≥ 30°)": el >= 30,
    }


def evaluate(layout, cfg, origin, d, pts, boxes):
    cams = {k: c for k, c in layout["cameras"].items() if not c.get("rear")}
    seen = {}
    ppd = {}
    for name, cam in cams.items():
        inside, p = project(cam, pts, cfg["sensor_px"], cfg["edge_margin"])
        a = np.asarray(cam["xyz"], float)[None, :].repeat(len(pts), 0)
        blocked = np.zeros(len(pts), bool)
        for lo, hi in boxes.values():
            blocked |= seg_box_hit(a, pts, np.asarray(lo), np.asarray(hi))
        seen[name] = inside & ~blocked
        ppd[name] = np.where(seen[name], p, 0.0)
    return seen, ppd


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "15_research", "r17_coverage"))
    ap.add_argument("--far", type=float, default=20.0)
    ap.add_argument("--near", type=float, default=1.0)
    args = ap.parse_args()
    dims = load("config/simulation/sandbox_dimensions.yaml")
    models = load("config/simulation/sensor_models.yaml")
    vis = load("ros2_ws/src/rover_description/config/visual_assets.yaml")
    cfg = load("docs/15_research/r17_camera_layouts.yaml")
    boxes, gz = occluders(dims, vis)
    origin, d, rmax = lidar_rays(dims, models)
    with np.errstate(divide="ignore", invalid="ignore"):
        tg = np.where(d[:, 2] < -1e-6, (gz - origin[2]) / d[:, 2], np.inf)
    ground = tg <= min(rmax, args.far)
    far_pts = origin + d * np.where(ground, tg, args.far)[:, None]
    near_pts = origin + d * np.where(ground & (tg < args.near), tg, args.near)[:, None]
    # LiDAR returns inside the own-body box are removed by lidar_self_filter; they never need colour.
    self_box = (far_pts[:, 0] >= -0.70) & (far_pts[:, 0] <= 0.90) & (np.abs(far_pts[:, 1]) <= 0.436)
    keep = ~self_box
    d, far_pts, near_pts, ground = d[keep], far_pts[keep], near_pts[keep], ground[keep]
    reg = regions(d, ground, far_pts, origin)
    ga, ge = np.meshgrid(np.radians(np.arange(-89.5, 90, 1.0)), np.radians(np.arange(-89.5, 90, 1.0)))
    gd = np.stack([np.cos(ge) * np.cos(ga), np.cos(ge) * np.sin(ga), np.sin(ge)], -1).reshape(-1, 3)
    with np.errstate(divide="ignore", invalid="ignore"):
        gt = np.where(gd[:, 2] < -1e-6, (gz - origin[2]) / gd[:, 2], np.inf)
    gground = gt <= min(rmax, args.far)
    grid_pts = origin + gd * np.where(gground, gt, args.far)[:, None]
    gkeep = ~((grid_pts[:, 0] >= -0.70) & (grid_pts[:, 0] <= 0.90) & (np.abs(grid_pts[:, 1]) <= 0.436))
    gd, grid_pts = gd[gkeep], grid_pts[gkeep]
    os.makedirs(args.out, exist_ok=True)
    lines = ["| Düzen | Birim (ön + arka) | " + " | ".join(reg) + " | 1 m'de tümü | ≥ 2 kamera (örtüşme) | ön ortada px/° (en iyi) | en büyük kamera–LiDAR uzaklığı |",
             "|---" * (len(reg) + 6) + "|"]
    for key, layout in cfg["layouts"].items():
        seen, ppd = evaluate(layout, cfg, origin, d, far_pts, boxes)
        seen_n, _ = evaluate(layout, cfg, origin, d, near_pts, boxes)
        anyc = np.any(list(seen.values()), axis=0)
        any_n = np.any(list(seen_n.values()), axis=0)
        count = np.sum(list(seen.values()), axis=0)
        best_ppd = np.max(list(ppd.values()), axis=0)
        fc = reg["ön orta (±20°)"]
        front = [c for c in layout["cameras"].values() if not c.get("rear")]
        base = max(np.linalg.norm(np.asarray(c["xyz"]) - origin) for c in front)
        n_front, n_rear = len(front), len(layout["cameras"]) - len(front)
        row = [key, f"{n_front} + {n_rear}"] + [f"{100 * anyc[m].mean():.0f} %" for m in reg.values()]
        row += [f"{100 * any_n.mean():.0f} %", f"{100 * (count >= 2)[anyc].mean():.0f} %",
                f"{np.median(best_ppd[fc & anyc]) if (fc & anyc).any() else 0:.1f}", f"{base:.2f} m"]
        lines.append("| " + " | ".join(row) + " |")
        # The picture uses an even 1 deg grid of directions (the LiDAR's own ring pattern made it unreadable).
        seen_g, _ = evaluate(layout, cfg, origin, gd, grid_pts, boxes)
        plot(key, layout, gd, np.sum(list(seen_g.values()), axis=0), args.out)
    table = "\n".join(lines)
    print(table)
    with open(os.path.join(args.out, "coverage_table.md"), "w", encoding="utf-8") as f:
        f.write(table + "\n")


def plot(key, layout, d, count, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, BoundaryNorm

    az = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    el = np.degrees(np.arcsin(np.clip(d[:, 2], -1, 1)))
    # Sequential one-hue ramp (dataviz reference blue steps); uncovered is a neutral grey; self-filtered is blank.
    colors = ["#d9d9d9", "#9dc8f7", "#519ced", "#1b64be", "#0e3d7e"]
    cmap = ListedColormap(colors)
    norm = BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5, 99], cmap.N)
    fig, ax = plt.subplots(figsize=(8.5, 6.4), dpi=110)
    img = np.full((180, 180), np.nan)                       # 1 deg grid: rows elevation -90..90, cols -az
    img[np.clip(np.floor(el + 90).astype(int), 0, 179), np.clip(np.floor(-az + 90).astype(int), 0, 179)] = np.minimum(count, 4)
    ax.imshow(np.ma.masked_invalid(img), origin="lower", extent=(-90, 90, -90, 90), cmap=cmap, norm=norm,
              interpolation="nearest", aspect="auto")
    for name, cam in layout["cameras"].items():
        if cam.get("rear"):
            continue
        x, y = -float(np.clip(cam["yaw_deg"], -85, 85)), float(np.clip(cam["elev_deg"], -85, 85))
        ax.plot([x], [y], marker="+", color="#1a1a1a", markersize=7, mew=1.2)
        ax.annotate(name, (x, y), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=8, color="#1a1a1a",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    ax.set_xlim(-91, 91)
    ax.set_ylim(-91, 91)
    ax.set_xlabel("yön (°)   ← sol        ön        sağ →", fontsize=9, color="#555555")
    ax.set_ylabel("yükseklik açısı (°)", fontsize=9, color="#555555")
    ax.set_xticks(range(-90, 91, 30), [f"{abs(v)}" for v in range(-90, 91, 30)])
    for sp in ax.spines.values():
        sp.set_color("#bbbbbb")
    ax.tick_params(colors="#555555", labelsize=8)
    ax.set_axisbelow(True)
    handles = [plt.Line2D([], [], marker="s", ls="", color=c, markersize=8, label=l)
               for c, l in zip(colors, ["renksiz", "1 kamera", "2 kamera", "3 kamera", "4+ kamera"])]
    handles.append(plt.Line2D([], [], marker="+", ls="", color="#1a1a1a", markersize=8, label="kamera ekseni"))
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.2), ncol=6, frameon=False, fontsize=8)
    ax.set_title(layout["title"] + "\nLiDAR'ın ön yarım küresi: her yönü kaç kamera görüyor (zemin ya da 20 m)."
                 "\nBeyaz alan aracın kendi gövdesi; LiDAR oradaki noktaları zaten atıyor. Değerler yer tutucu.",
                 fontsize=8.5, loc="left", color="#1a1a1a")
    fig.tight_layout()
    fig.savefig(os.path.join(out, f"{key}.png"))
    plt.close(fig)


if __name__ == "__main__":
    main()
