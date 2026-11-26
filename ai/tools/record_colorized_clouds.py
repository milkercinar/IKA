#!/usr/bin/env python3
"""Record the colorizer's output with the poses needed to check it against a known object (EXP_FUSION_003).

Each saved npz holds one /perception/lidar/colorized_points message (x, y, z in map; packed rgb),
the base_link pose in map at its stamp, and the rover's simulation ground-truth pose nearest the
stamp (/sim/ground_truth/odometry, |dt| <= --max-truth-offset-ms; evaluation only). Read-only.

    python3 ai/tools/record_colorized_clouds.py --duration-s 13 --out /data/ika/experiments/EXP_FUSION_003/V1/colorized
"""

from __future__ import annotations

import argparse
import collections
from pathlib import Path
import sys
import threading
import time

import numpy as np
import rclpy
from nav_msgs.msg import Odometry
from rclpy.duration import Duration
from rclpy.executors import MultiThreadedExecutor
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from sensor_msgs.msg import PointCloud2
import tf2_ros

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ros2_ws" / "src" / "rover_perception"))
from rover_perception.colorize import quaternion_matrix  # noqa: E402


def stamp_ns(stamp) -> int:
    return stamp.sec * 10**9 + stamp.nanosec


def xyzrgb(cloud: PointCloud2) -> tuple[np.ndarray, np.ndarray]:
    by_name = {f.name: f.offset for f in cloud.fields}
    dtype = np.dtype({"names": ["x", "y", "z", "rgb"], "formats": ["<f4", "<f4", "<f4", "<u4"],
                      "offsets": [by_name["x"], by_name["y"], by_name["z"], by_name["rgb"]], "itemsize": cloud.point_step})
    raw = np.frombuffer(bytes(cloud.data), dtype=dtype, count=cloud.width * cloud.height)
    return np.stack([raw["x"], raw["y"], raw["z"]], axis=1).astype(np.float32), raw["rgb"].copy()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--duration-s", type=float, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-truth-offset-ms", type=float, default=30.0)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    rclpy.init()
    node = rclpy.create_node("colorized_cloud_recorder", parameter_overrides=[Parameter("use_sim_time", value=True)])
    tf_buffer = tf2_ros.Buffer()
    tf2_ros.TransformListener(tf_buffer, node)
    clouds, truth = collections.deque(maxlen=50), collections.deque(maxlen=400)
    node.create_subscription(PointCloud2, "/perception/lidar/colorized_points", clouds.append,
                             QoSProfile(depth=5, reliability=ReliabilityPolicy.BEST_EFFORT))
    node.create_subscription(Odometry, "/sim/ground_truth/odometry", truth.append, 50)
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    threading.Thread(target=executor.spin, daemon=True).start()

    saved, skipped, end = 0, collections.Counter(), time.time() + args.duration_s
    pending = []
    while time.time() < end or pending:
        time.sleep(0.05)
        while clouds:
            pending.append(clouds.popleft())
        keep = []
        for cloud in pending:
            ns = stamp_ns(cloud.header.stamp)
            if (not truth or stamp_ns(truth[-1].header.stamp) < ns) and time.time() < end + 2.0:
                keep.append(cloud)   # wait for a ground-truth message after the stamp
                continue
            odom = min(list(truth), key=lambda m: abs(stamp_ns(m.header.stamp) - ns)) if truth else None
            if odom is None or abs(stamp_ns(odom.header.stamp) - ns) > args.max_truth_offset_ms * 1e6:
                skipped["no_truth_within_offset"] += 1
                continue
            try:
                t = tf_buffer.lookup_transform(cloud.header.frame_id, "base_link", Time(nanoseconds=ns), Duration(seconds=0.3))
            except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException):
                skipped["tf_unavailable"] += 1
                continue
            tr, r = t.transform.translation, t.transform.rotation
            p, q = odom.pose.pose.position, odom.pose.pose.orientation
            points, rgb = xyzrgb(cloud)
            np.savez_compressed(args.out / f"cloud_{saved:03d}.npz", points_map=points, rgb=rgb, stamp_ns=ns,
                                truth_ns=stamp_ns(odom.header.stamp),
                                base_in_map=quaternion_matrix([tr.x, tr.y, tr.z], [r.x, r.y, r.z, r.w]),
                                base_in_world=quaternion_matrix([p.x, p.y, p.z], [q.x, q.y, q.z, q.w]))
            saved += 1
        pending = keep[-10:]
        if time.time() > end + 3.0:
            break
    print(f"saved {saved} colorized clouds to {args.out}; skipped {dict(skipped)}")
    executor.shutdown()
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
