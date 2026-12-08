#!/usr/bin/env python3
"""Pictures of a colored map PLY (r17_drive_map.py output) for reports: top view around the driven path and an
oblique 3D view. Display only; no metric. Usage: r17_map_view.py MAP.ply OUT.png [--radius 12] [--title T]"""

import argparse

import numpy as np


def read_ply(path):
    with open(path) as f:
        n = 0
        while True:
            line = f.readline()
            if line.startswith("element vertex"):
                n = int(line.split()[-1])
            if line.strip() == "end_header":
                break
        a = np.loadtxt(f, max_rows=n)
    return a[:, :3], a[:, 3:6] / 255.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ply")
    ap.add_argument("out")
    ap.add_argument("--radius", type=float, default=12.0)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    p, c = read_ply(a.ply)
    m = np.hypot(p[:, 0], p[:, 1]) <= a.radius
    p, c = p[m], c[m]
    fig = plt.figure(figsize=(15, 6.5), dpi=110)
    ax = fig.add_subplot(1, 2, 1)
    o = np.argsort(p[:, 2])
    ax.scatter(p[o, 0], p[o, 1], c=c[o], s=1.6, marker="s", linewidths=0)
    ax.set_aspect("equal")
    ax.set_xlim(-a.radius, a.radius)
    ax.set_ylim(-a.radius, a.radius)
    ax.set_title("üstten (x ileri, y sol; başlangıç = 0, 0)", fontsize=9)
    # oblique view computed here (no mplot3d): camera azimuth -120 deg, elevation 28 deg, painter's order
    az, el = np.radians(-120.0), np.radians(28.0)
    right = np.array([-np.sin(az), np.cos(az), 0.0])
    fwd = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), -np.sin(el)])
    up = np.cross(right, fwd)
    u, v, depth = p @ right, p @ up, p @ fwd
    o = np.argsort(-depth)
    ax3 = fig.add_subplot(1, 2, 2)
    ax3.scatter(u[o], v[o], c=c[o], s=1.2, marker="s", linewidths=0)
    ax3.set_aspect("equal")
    ax3.axis("off")
    ax3.set_title("eğik görünüm", fontsize=9)
    fig.suptitle(a.title + " — renkli 3B harita (simülasyon; renk görünüştür, güvenlik bilgisi değildir)", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out)


if __name__ == "__main__":
    main()
