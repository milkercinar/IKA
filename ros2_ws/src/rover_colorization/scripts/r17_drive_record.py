#!/usr/bin/env python3
"""Record a drive for offline hemisphere colorization (simulation only).

Saves LiDAR scans (organized, LiDAR frame), the extra rig camera images (/sim/r17/cam/<name>/image) and the
simulation ground-truth base pose. The colorizer later pairs every scan with the nearest image of each camera and
moves the camera to the scan time with the poses (r17_drive_map.py). Simulation-only topics; nothing is published.
SECONDS are simulation time (/clock). Usage: r17_drive_record.py OUT_DIR RIG.yaml SECONDS [--scan-hz 2]
"""

import argparse
import os

import numpy as np
import rclpy
import yaml
from nav_msgs.msg import Odometry
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image, PointCloud2


def cloud_xyz(m):
    """(N, 3) float32 x, y, z of a PointCloud2 with float32 x/y/z fields (other fields may differ in type)."""
    off = {f.name: f.offset for f in m.fields}
    dt = np.dtype({"names": ["x", "y", "z"], "formats": ["<f4"] * 3,
                   "offsets": [off["x"], off["y"], off["z"]], "itemsize": m.point_step})
    rows = np.frombuffer(bytes(m.data), dtype=np.uint8).reshape(m.height, m.row_step)[:, :m.width * m.point_step]
    a = np.frombuffer(rows.tobytes(), dtype=dt)
    return np.stack([a["x"], a["y"], a["z"]], -1).astype(np.float32)


def stamp(msg):
    return msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("rig")
    ap.add_argument("seconds", type=float)
    ap.add_argument("--scan-hz", type=float, default=2.0)
    a = ap.parse_args()
    import cv2
    rig = yaml.safe_load(open(a.rig, encoding="utf-8"))
    os.makedirs(os.path.join(a.out, "scans"), exist_ok=True)
    for c in rig["cameras"]:
        os.makedirs(os.path.join(a.out, "images", c["name"]), exist_ok=True)
    rclpy.init()
    node = rclpy.create_node("r17_drive_record", parameter_overrides=[Parameter("use_sim_time", value=True)])
    poses, scans, counts = [], [], {c["name"]: 0 for c in rig["cameras"]}
    last = {"scan": -1e9}

    def on_odom(m):
        p, q = m.pose.pose.position, m.pose.pose.orientation
        poses.append([stamp(m), p.x, p.y, p.z, q.x, q.y, q.z, q.w])

    def on_scan(m):
        t = stamp(m)
        if not poses or poses[0][0] > t:            # no pose yet for this scan time: it could not be placed
            return
        if t - last["scan"] < 1.0 / a.scan_hz:
            return
        last["scan"] = t
        xyz = cloud_xyz(m)
        if m.height > 1:
            xyz = xyz.reshape(m.height, m.width, 3)
        xyz[~np.isfinite(xyz).all(-1)] = np.nan
        np.save(os.path.join(a.out, "scans", f"{int(t * 1e9)}.npy"), xyz)
        scans.append(t)

    def cam_cb(name):
        def cb(m):
            im = np.frombuffer(m.data, np.uint8).reshape(m.height, m.width, -1)[:, :, :3]
            if m.encoding.lower().startswith("bgr"):
                im = im[:, :, ::-1]
            cv2.imwrite(os.path.join(a.out, "images", name, f"{int(stamp(m) * 1e9)}.png"), im[:, :, ::-1])
            counts[name] += 1
        return cb

    node.create_subscription(Odometry, "/sim/ground_truth/odometry", on_odom, 50)
    node.create_subscription(PointCloud2, "/sensors/lidar/points", on_scan, qos_profile_sensor_data)
    for c in rig["cameras"]:
        node.create_subscription(Image, f"/sim/r17/cam/{c['name']}/image", cam_cb(c["name"]), qos_profile_sensor_data)
    now = lambda: node.get_clock().now().nanoseconds * 1e-9
    while rclpy.ok() and now() <= 0.0:
        rclpy.spin_once(node, timeout_sec=0.1)
    end = now() + a.seconds
    while rclpy.ok() and now() < end:
        rclpy.spin_once(node, timeout_sec=0.1)
    np.save(os.path.join(a.out, "poses.npy"), np.array(poses, float))
    yaml.safe_dump({"rig": os.path.abspath(a.rig), "scans": len(scans), "poses": len(poses), "images": counts},
                   open(os.path.join(a.out, "record.yaml"), "w"), sort_keys=False)
    print(f"scans {len(scans)} poses {len(poses)} images {sum(counts.values())}")
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
