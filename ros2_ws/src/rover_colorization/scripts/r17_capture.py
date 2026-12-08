#!/usr/bin/env python3
"""Capture one synchronized set from the R17 colour yard: the organized LiDAR scan and every render camera.

Subscribes to the simulation-private /sim/r17/... topics (ADR 2026-10-28: /sim/* is never consumed by autonomy),
waits `warmup` seconds of sim time so the renderer settles, then saves the next message of each:
  OUT/scan.npy     (rings, columns, 3) float32 in the LiDAR frame, nan = no return
  OUT/<render>.png RGB images
Usage: r17_capture.py OUT_DIR RENDERS_YAML [warmup_s]
"""

import os
import sys
import time

import numpy as np
import rclpy
import yaml
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image, PointCloud2


def cloud_to_array(msg: PointCloud2) -> np.ndarray:
    offs = {f.name: f.offset for f in msg.fields}
    raw = np.frombuffer(bytes(msg.data), np.uint8).reshape(msg.height * msg.width, msg.point_step)
    xyz = np.stack([raw[:, offs[k]:offs[k] + 4].copy().view(np.float32).ravel() for k in "xyz"], 1)
    xyz[~np.isfinite(xyz).all(1)] = np.nan
    return xyz.reshape(msg.height, msg.width, 3)


def image_to_array(msg: Image) -> np.ndarray:
    a = np.frombuffer(bytes(msg.data), np.uint8).reshape(msg.height, msg.step)[:, :msg.width * 3]
    a = a.reshape(msg.height, msg.width, 3)
    return a[:, :, ::-1].copy() if msg.encoding == "bgr8" else a.copy()


class Capture(Node):
    def __init__(self, out, renders, warmup):
        super().__init__("r17_capture")
        self.out, self.warmup, self.t0 = out, warmup, None
        self.want = {r["name"] for r in renders}
        self.got = {}
        self.create_subscription(PointCloud2, "/sim/r17/lidar/points", self.on_cloud, qos_profile_sensor_data)
        for name in self.want:
            self.create_subscription(Image, f"/sim/r17/cam/{name}/image", lambda m, n=name: self.on_image(n, m), 10)

    def ready(self, stamp):
        t = stamp.sec + stamp.nanosec * 1e-9
        if self.t0 is None:
            self.t0 = t
        return t - self.t0 >= self.warmup

    def on_cloud(self, msg):
        if "scan" not in self.got and self.ready(msg.header.stamp):
            self.got["scan"] = cloud_to_array(msg)

    def on_image(self, name, msg):
        if name not in self.got and self.ready(msg.header.stamp):
            self.got[name] = image_to_array(msg)

    def done(self):
        return "scan" in self.got and self.want <= set(self.got)


def main():
    import cv2
    out, renders_yaml = sys.argv[1], sys.argv[2]
    warmup = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
    renders = yaml.safe_load(open(renders_yaml))
    os.makedirs(out, exist_ok=True)
    rclpy.init()
    node = Capture(out, renders, warmup)
    deadline = time.monotonic() + 300
    while rclpy.ok() and not node.done() and time.monotonic() < deadline:
        rclpy.spin_once(node, timeout_sec=0.5)
    missing = sorted(({"scan"} | node.want) - set(node.got))
    for k, v in node.got.items():
        if k == "scan":
            np.save(os.path.join(out, "scan.npy"), v.astype(np.float32))
        else:
            cv2.imwrite(os.path.join(out, f"{k}.png"), v[:, :, ::-1])
    print(f"captured {len(node.got)}; missing {missing}")
    node.destroy_node()
    rclpy.shutdown()
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
