#!/usr/bin/env python3
"""Measure the live R17 colorization (r17_live_colorize.py) in the running simulation (simulation only).

For every /sim/r17/colorized_scan it finds the LiDAR scan with the same stamp and counts the LiDAR points (range
R_MIN..R_MAX in the LiDAR frame) that have a coloured point within --near metres: the live colour coverage, overall
and per 45 deg azimuth sector (sectors with fewer than --sector-min points are left out: the dome-forward LiDAR
sees little behind the rover). It also records the colorizer rate per simulation
second and the real-time factor (simulation seconds per wall second). After --duration simulation seconds it saves
the newest /sim/r17/colorized_map (npz) and a top view picture, and writes OUT/probe.json.
Colours are appearance only: never a traversability or ground-safety statement.
Usage: r17_live_probe.py OUT_DIR [--duration 60] [--near 0.10] [--rmin 1.5] [--rmax 15]
"""

import argparse
import json
import os
import time

import numpy as np
import rclpy
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from rosgraph_msgs.msg import Clock
from scipy.spatial import cKDTree
from sensor_msgs.msg import PointCloud2


def xyz(m, rgb=False):
    off = {f.name: f.offset for f in m.fields}
    names = ["x", "y", "z"] + (["rgb"] if rgb else [])
    dt = np.dtype({"names": names, "formats": ["<f4"] * 3 + (["<u4"] if rgb else []),
                   "offsets": [off[k] for k in names], "itemsize": m.point_step})
    rows = np.frombuffer(bytes(m.data), dtype=np.uint8).reshape(m.height, m.row_step)[:, :m.width * m.point_step]
    a = np.frombuffer(rows.tobytes(), dtype=dt)
    p = np.stack([a["x"], a["y"], a["z"]], -1).astype(np.float64)
    if not rgb:
        return p[np.isfinite(p).all(1)]
    c = a["rgb"]
    return p, np.stack([(c >> 16) & 255, (c >> 8) & 255, c & 255], -1).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--duration", type=float, default=60.0)
    ap.add_argument("--near", type=float, default=0.10)
    ap.add_argument("--rmin", type=float, default=1.5)
    ap.add_argument("--rmax", type=float, default=15.0)
    ap.add_argument("--sector-min", type=int, default=200, help="LiDAR points for a sector figure")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rclpy.init()
    node = rclpy.create_node("r17_live_probe", parameter_overrides=[Parameter("use_sim_time", value=True)])
    scans, rows, state = {}, [], {"map": None, "clock": [], "t_first": None}

    def on_scan(m):
        k = (m.header.stamp.sec, m.header.stamp.nanosec)
        scans[k] = xyz(m)
        for old in sorted(scans)[:-60]:      # 6 s at 10 Hz: the colorizer may paint a buffered, older scan
            del scans[old]

    def on_col(m):
        k = (m.header.stamp.sec, m.header.stamp.nanosec)
        if k not in scans:
            rows.append({"t": k[0] + k[1] * 1e-9, "matched": False})
            return
        lp = scans[k]
        r = np.linalg.norm(lp, axis=1)
        lp = lp[(r >= a.rmin) & (r <= a.rmax)]
        cp, _ = xyz(m, rgb=True)
        if not len(lp):
            return
        hit = cKDTree(cp).query(lp, distance_upper_bound=a.near)[0] <= a.near if len(cp) else np.zeros(len(lp), bool)
        az = (np.degrees(np.arctan2(lp[:, 1], lp[:, 0])) + 360.0 + 22.5) % 360.0 // 45.0
        sectors = [float(hit[az == s].mean()) if (az == s).sum() >= a.sector_min else None for s in range(8)]
        rows.append({"t": k[0] + k[1] * 1e-9, "matched": True, "lidar_points": int(len(lp)),
                     "coloured_points": int(len(cp)), "coverage": float(hit.mean()), "sectors": sectors,
                     "wall": time.time()})

    def on_clock(m):
        t = m.clock.sec + m.clock.nanosec * 1e-9
        if not state["clock"] or time.time() - state["clock"][-1][1] > 1.0:
            state["clock"].append((t, time.time()))

    node.create_subscription(PointCloud2, "/sensors/lidar/points", on_scan, qos_profile_sensor_data)
    node.create_subscription(PointCloud2, "/sim/r17/colorized_scan", on_col, 10)
    node.create_subscription(PointCloud2, "/sim/r17/colorized_map", lambda m: state.__setitem__("map", m), 1)
    node.create_subscription(Clock, "/clock", on_clock, 10)
    while rclpy.ok():
        rclpy.spin_once(node, timeout_sec=0.1)
        ok = [r for r in rows if r["matched"]]
        if ok and state["t_first"] is None:
            state["t_first"] = ok[0]["t"]
        if state["t_first"] is not None and state["clock"] and state["clock"][-1][0] - state["t_first"] >= a.duration:
            break
    ok = [r for r in rows if r["matched"]]
    ck = np.array(state["clock"])
    rtf = float((ck[-1, 0] - ck[0, 0]) / (ck[-1, 1] - ck[0, 1])) if len(ck) > 1 else None
    span = ok[-1]["t"] - ok[0]["t"] if len(ok) > 1 else 0.0
    cov = np.array([r["coverage"] for r in ok]) if ok else np.zeros(0)
    sec = np.array([[s if s is not None else np.nan for s in r["sectors"]] for r in ok]) if ok else np.zeros((0, 8))
    res = {
        "coloured_scans": len(ok), "unmatched": len(rows) - len(ok), "sim_span_s": span,
        "scans_per_sim_s": (len(ok) - 1) / span if span > 0 else None, "real_time_factor": rtf,
        "coverage_median": float(np.median(cov)) if len(cov) else None,
        "coverage_p10": float(np.percentile(cov, 10)) if len(cov) else None,
        "coverage_min": float(cov.min()) if len(cov) else None,
        "sector_median": [float(np.nanmedian(sec[:, s])) if np.isfinite(sec[:, s]).any() else None for s in range(8)],
        "sector_min_of_medians": None,
        "dense_ratio_median": float(np.median([r["coloured_points"] / r["lidar_points"] for r in ok])) if ok else None,
        "near_m": a.near, "range_m": [a.rmin, a.rmax],
        "first_coloured_t": ok[0]["t"] if ok else None, "last_coloured_t": ok[-1]["t"] if ok else None,
        "last_clock_t": float(ck[-1, 0]) if len(ck) else None,
    }
    sm = [s for s in res["sector_median"] if s is not None]
    res["sector_min_of_medians"] = min(sm) if sm else None
    if state["map"] is not None:
        p, c = xyz(state["map"], rgb=True)
        res["map_voxels"] = int(len(p))
        np.savez_compressed(os.path.join(a.out, "colorized_map.npz"), xyz=p.astype(np.float32), rgb=c)
        try:
            import cv2
            sel = p[:, 2] < np.percentile(p[:, 2], 99)
            q, col = p[sel], c[sel]
            lo, hi = q[:, :2].min(0), q[:, :2].max(0)
            s = 1600 / max(hi - lo)
            img = np.full((int((hi[1] - lo[1]) * s) + 1, int((hi[0] - lo[0]) * s) + 1, 3), 255, np.uint8)
            order = np.argsort(q[:, 2])
            ij = ((q[order, :2] - lo) * s).astype(int)
            img[img.shape[0] - 1 - ij[:, 1], ij[:, 0]] = col[order][:, ::-1]
            cv2.imwrite(os.path.join(a.out, "colorized_map_top.png"), img)
        except Exception as e:  # noqa: BLE001  (picture is optional)
            res["picture_error"] = str(e)
    json.dump({"summary": res, "scans": ok}, open(os.path.join(a.out, "probe.json"), "w"), indent=1)
    print("R17 live probe " + json.dumps(res))
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
