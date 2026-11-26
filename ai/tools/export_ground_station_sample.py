#!/usr/bin/env python3
"""Record a Ground Station sample package from a running simulation (MVP I11). Read-only on ROS.

Subscribes to /perception/detections and /perception/lidar/colorized_points for --seconds and
writes into --out:
  detections.jsonl        one perception/detections MQTT payload (schema 1.0.0) per message
  detections_index.csv    message_id -> ROS (simulation) stamp, number of detections
  colorized_scan.ply      the last colorized scan (only camera-visible points, map frame)
  colorized_map.ply       all recorded scans accumulated in map and thinned to one point per voxel
  manifest.json           what, where, versions, counts, sha256; "simulated": true
The payload timestamp is the wall-clock UTC time of reception (simulation stamps are seconds since
simulator start); the simulation stamp is kept in detections_index.csv.

    python3 ai/tools/export_ground_station_sample.py --seconds 25 --out /workspace/IKA/ai/samples/ground_station_v0.1
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
import rclpy
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import PointCloud2
from vision_msgs.msg import Detection2DArray

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ground_station_sample import detection_payload, write_ply  # noqa: E402


def param(name: str) -> str:
    out = subprocess.run(["ros2", "param", "get", "/perception_detector", name], capture_output=True, text=True).stdout
    return out.split("value is:", 1)[1].strip() if "value is:" in out else ""


def cloud_arrays(msg: PointCloud2) -> tuple[np.ndarray, np.ndarray]:
    record = np.frombuffer(bytes(msg.data), dtype=np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("rgb", "<u4")]),
                           count=msg.width * msg.height)
    return np.stack([record["x"], record["y"], record["z"]], axis=1), record["rgb"].copy()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seconds", type=float, default=25.0)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--voxel-m", type=float, default=0.05)
    parser.add_argument("--image-width", type=int, default=1280, help="front camera width (sim camera_info)")
    parser.add_argument("--image-height", type=int, default=720)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    model_version, dataset_version = param("model_version"), param("dataset_version")
    if not model_version or not dataset_version:
        raise SystemExit("perception_detector is not running (model_version/dataset_version unavailable)")
    rover_id = os.environ.get("ROVER_ID", "TBD")

    rclpy.init()
    node = rclpy.create_node("ground_station_sample", parameter_overrides=[Parameter("use_sim_time", value=True)])
    payloads, index, scans = [], [], []

    def on_detections(msg: Detection2DArray) -> None:
        rows = [(d.results[0].hypothesis.class_id, d.results[0].hypothesis.score, d.bbox.center.position.x,
                 d.bbox.center.position.y, d.bbox.size_x, d.bbox.size_y) for d in msg.detections]
        payload = detection_payload(rows, args.image_width, args.image_height, model_version, dataset_version,
                                    rover_id, datetime.datetime.now(datetime.timezone.utc))
        payloads.append(payload)
        index.append((payload["message_id"], msg.header.stamp.sec * 10**9 + msg.header.stamp.nanosec, len(rows)))

    node.create_subscription(Detection2DArray, "/perception/detections", on_detections,
                             QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE))
    node.create_subscription(PointCloud2, "/perception/lidar/colorized_points", scans.append,
                             QoSProfile(depth=5, reliability=ReliabilityPolicy.BEST_EFFORT))
    end = time.time() + args.seconds
    while time.time() < end:
        rclpy.spin_once(node, timeout_sec=0.05)
    node.destroy_node()
    rclpy.try_shutdown()
    if not payloads or not scans:
        raise SystemExit(f"nothing recorded (detections {len(payloads)}, scans {len(scans)})")

    with (args.out / "detections.jsonl").open("w", encoding="utf-8") as stream:
        for payload in payloads:
            stream.write(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")
    with (args.out / "detections_index.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["message_id", "ros_stamp_ns_simulation", "detections"])
        writer.writerows(index)
    xyz, rgb = cloud_arrays(scans[-1])
    scan_count = write_ply(args.out / "colorized_scan.ply", xyz.tolist(), rgb.tolist())
    all_xyz = np.concatenate([cloud_arrays(m)[0] for m in scans])
    all_rgb = np.concatenate([cloud_arrays(m)[1] for m in scans])
    _, keep = np.unique(np.floor(all_xyz / args.voxel_m).astype(np.int64), axis=0, return_index=True)
    keep.sort()
    map_count = write_ply(args.out / "colorized_map.ply", all_xyz[keep].tolist(), all_rgb[keep].tolist())

    classes = sorted({d["class_id"] for p in payloads for d in p["data"]["detections"]})
    files = ["detections.jsonl", "detections_index.csv", "colorized_scan.ply", "colorized_map.ply"]
    manifest = {
        "package": args.out.name, "simulated": True,
        "source": "Gazebo canonical world + test-only objects (ai/tools/demo_perception.sh); not real sensor data",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "rover_id": rover_id, "model_version": model_version, "dataset_version": dataset_version,
        "detections": {"schema": "interfaces/schemas/perception_detections.schema.json", "schema_version": "1.0.0",
                       "messages": len(payloads), "classes_seen": classes,
                       "timestamp": "wall-clock UTC at reception; simulation stamp in detections_index.csv"},
        "colorized_cloud": {"ros_topic": "/perception/lidar/colorized_points", "frame": "map", "units": "metres",
                            "axes": "REP-103 (x forward at start, y left, z up)",
                            "content": "only camera-visible, coloured LiDAR points (HANDOFF 2026-11-07)",
                            "ply": "binary_little_endian; x y z float32, red green blue uchar",
                            "scan_points": scan_count, "scans_recorded": len(scans),
                            "map_points": map_count, "map_voxel_m": args.voxel_m},
        "transport": "TBD (non-MQTT 3D transport not yet frozen); these files are a shared example only",
        "sha256": {name: sha256(args.out / name) for name in files},
    }
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("detections", "colorized_cloud")}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
