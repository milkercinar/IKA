#!/usr/bin/env python3
"""Record LiDAR scans with the detection array nearest in time, for offline localization checks.

Each saved npz holds: scan points (lidar_link), the detections (class, score, box) of the detection
message nearest the scan (|dt| <= --max-offset-ms), camera_info, lidar -> camera transform via map
at the detection's image time, lidar -> base_link at scan time, and the rover's simulation ground
truth pose nearest the scan stamp (/sim/ground_truth/odometry, |dt| <= --max-truth-offset-ms;
evaluation only; matters when the rover moves). Read-only: publishes nothing.

    python3 ai/tools/record_detection_scans.py --count 30 --out /data/ika/experiments/EXP_FUSION_002/C1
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
from sensor_msgs.msg import CameraInfo, PointCloud2
import tf2_ros
from vision_msgs.msg import Detection2DArray

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ros2_ws" / "src" / "rover_perception"))
from rover_perception.colorize import quaternion_matrix, xyz_from_cloud  # noqa: E402


def stamp_ns(stamp) -> int:
    return stamp.sec * 10**9 + stamp.nanosec


def matrix(t) -> np.ndarray:
    tr, r = t.transform.translation, t.transform.rotation
    return quaternion_matrix([tr.x, tr.y, tr.z], [r.x, r.y, r.z, r.w])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--count", type=int, default=30)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-offset-ms", type=float, default=50.0)
    parser.add_argument("--timeout-s", type=float, default=180.0)
    parser.add_argument("--max-truth-offset-ms", type=float, default=30.0)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    rclpy.init()
    node = rclpy.create_node("detection_scan_recorder", parameter_overrides=[Parameter("use_sim_time", value=True)])
    tf_buffer = tf2_ros.Buffer()
    tf2_ros.TransformListener(tf_buffer, node)
    best_effort = QoSProfile(depth=5, reliability=ReliabilityPolicy.BEST_EFFORT)
    scans, detections, info = collections.deque(maxlen=10), collections.deque(maxlen=60), [None]
    truth = collections.deque(maxlen=400)
    node.create_subscription(PointCloud2, "/sensors/lidar/points", scans.append, best_effort)
    node.create_subscription(Detection2DArray, "/perception/detections", detections.append,
                             QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE))
    node.create_subscription(CameraInfo, "/sensors/camera/front/camera_info", lambda m: info.__setitem__(0, m), best_effort)
    node.create_subscription(Odometry, "/sim/ground_truth/odometry", truth.append, 50)
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    threading.Thread(target=executor.spin, daemon=True).start()

    saved, skipped, end = 0, collections.Counter(), time.time() + args.timeout_s
    pending = []
    while saved < args.count and time.time() < end:
        time.sleep(0.05)
        while scans:
            pending.append(scans.popleft())
        keep = []
        for cloud in pending:
            scan_ns = stamp_ns(cloud.header.stamp)
            dets = list(detections)
            if not dets or stamp_ns(dets[-1].header.stamp) < scan_ns or info[0] is None or not truth or stamp_ns(truth[-1].header.stamp) < scan_ns:
                keep.append(cloud)   # wait until a detection after the scan exists, so "nearest" is decided
                continue
            det = min(dets, key=lambda d: abs(stamp_ns(d.header.stamp) - scan_ns))
            image_ns = stamp_ns(det.header.stamp)
            if abs(image_ns - scan_ns) > args.max_offset_ms * 1e6:
                skipped["no_detection_within_offset"] += 1
                continue
            odom = min(list(truth), key=lambda m: abs(stamp_ns(m.header.stamp) - scan_ns))
            truth_ns = stamp_ns(odom.header.stamp)
            if abs(truth_ns - scan_ns) > args.max_truth_offset_ms * 1e6:
                skipped["no_truth_within_offset"] += 1
                continue
            try:
                l2c = matrix(tf_buffer.lookup_transform_full(det.header.frame_id, Time(nanoseconds=image_ns),
                                                             cloud.header.frame_id, Time(nanoseconds=scan_ns), "map",
                                                             Duration(seconds=0.3)))
                l2b = matrix(tf_buffer.lookup_transform("base_link", cloud.header.frame_id, Time(nanoseconds=scan_ns),
                                                        Duration(seconds=0.3)))
            except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException):
                skipped["tf_unavailable"] += 1
                continue
            c, pose = info[0], odom.pose.pose
            rows = [(d.results[0].hypothesis.class_id, d.results[0].hypothesis.score, d.bbox.center.position.x,
                     d.bbox.center.position.y, d.bbox.size_x, d.bbox.size_y) for d in det.detections]
            np.savez_compressed(
                args.out / f"scan_{saved:03d}.npz",
                points=xyz_from_cloud(cloud.fields, bytes(cloud.data), cloud.point_step, cloud.width * cloud.height,
                                      cloud.is_bigendian),
                det_class=np.array([r[0] for r in rows], dtype="U16"),
                det_score=np.array([r[1] for r in rows], dtype=float).reshape(-1),
                det_box_cxcywh=np.array([r[2:] for r in rows], dtype=float).reshape(-1, 4),
                k=np.array(c.k), d=np.array(c.d), size=np.array([c.width, c.height]), model=c.distortion_model,
                l2c=l2c, l2b=l2b, scan_ns=scan_ns, image_ns=image_ns, truth_ns=truth_ns,
                rover_xyz=np.array([pose.position.x, pose.position.y, pose.position.z]),
                rover_xyzw=np.array([pose.orientation.x, pose.orientation.y, pose.orientation.z, pose.orientation.w]))
            saved += 1
        pending = keep[-5:]
    print(f"saved {saved} scans to {args.out}; skipped {dict(skipped)}")
    executor.shutdown()
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
