#!/usr/bin/env python3
"""Front-camera RGB-LiDAR colorization node (MVP I6).

Consumes  /sensors/lidar/points, /sensors/camera/front/image_raw, /sensors/camera/front/camera_info, TF
Publishes /perception/lidar/colorized_points  sensor_msgs/msg/PointCloud2, frame map
Topic names, frames and QoS come from the installed contract registries; nothing is renamed here.

Output (owner decision 2026-11-07, HANDOFF to Ground Station / Rover Core): only the points of a
scan that are visible in the front camera and could be coloured, fields x, y, z (float32, map) and
rgb (float32 holding packed 0x00RRGGBB, PCL PointXYZRGB layout). Full geometry stays on
/mapping/points. A scan is NOT published, and the reason is counted, when there is no camera_info,
the camera_info is unusable, no image lies within max_time_offset_s of the scan, or TF is missing.
Points move map-consistently: lidar(t_scan) -> map -> camera(t_image), so rover motion between the
scan and the image does not shift colours. The node never commands the vehicle.
"""

from __future__ import annotations

import collections
import threading
import time

from cv_bridge import CvBridge
import numpy as np
import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from sensor_msgs.msg import CameraInfo, Image, PointCloud2, PointField
import tf2_ros
import yaml

import os
import sys

# Under `colcon build --symlink-install` this script is a symlink into src/, and Python puts the resolved
# scripts/ directory on sys.path; the package is installed next to the link (lib/rover_perception/).
# abspath keeps the link's own directory (handoff 2026-11-23, EXP_COLOR_001).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rover_perception.colorize import (colorize, intrinsics_from_camera_info, quaternion_matrix, xyz_from_cloud,
                                       xyzrgb_bytes)
from rover_perception.latest_frame import LatestFrameSlot

RELIABILITY = {"best_effort": ReliabilityPolicy.BEST_EFFORT, "reliable": ReliabilityPolicy.RELIABLE}
DURABILITY = {"volatile": DurabilityPolicy.VOLATILE, "transient_local": DurabilityPolicy.TRANSIENT_LOCAL}
HISTORY = {"keep_last": HistoryPolicy.KEEP_LAST, "keep_all": HistoryPolicy.KEEP_ALL}
FIELDS = [PointField(name=name, offset=4 * i, datatype=PointField.FLOAT32, count=1) for i, name in enumerate(("x", "y", "z", "rgb"))]


def qos_from_registry(profile: dict) -> QoSProfile:
    return QoSProfile(reliability=RELIABILITY[profile["reliability"]], durability=DURABILITY[profile["durability"]],
                      history=HISTORY[profile["history"]], depth=int(profile["depth"]))


def load_yaml(path: str) -> dict:
    with open(path, encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def stamp_ns(stamp) -> int:
    return stamp.sec * 10**9 + stamp.nanosec


def matrix_from(transform) -> np.ndarray:
    t, r = transform.transform.translation, transform.transform.rotation
    return quaternion_matrix([t.x, t.y, t.z], [r.x, r.y, r.z, r.w])


class ColorizerNode(Node):
    def __init__(self, **kwargs):
        super().__init__("perception_colorizer", **kwargs)
        contract = load_yaml(self.declare_parameter("topic_contract_file", "").value)["topics"]
        profiles = load_yaml(self.declare_parameter("qos_profiles_file", "").value)["profiles"]
        self.max_offset_ns = int(float(self.declare_parameter("max_time_offset_s", 0.05).value) * 1e9)
        self.min_depth = float(self.declare_parameter("min_depth_m", 0.1).value)
        self.cell_px = int(self.declare_parameter("occlusion_cell_px", 4).value)
        self.tolerance_m = float(self.declare_parameter("occlusion_tolerance_m", 0.2).value)
        self.tolerance_rel = float(self.declare_parameter("occlusion_tolerance_rel", 0.05).value)
        self.tf_timeout = Duration(seconds=float(self.declare_parameter("tf_timeout_s", 0.1).value))

        points_spec, image_spec = contract["lidar_points"], contract["camera_front_image"]
        info_spec, output_spec = contract["camera_front_info"], contract["colorized_points"]
        self.map_frame = output_spec["frame"]
        self.output_name = output_spec["name"]

        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)
        self.bridge = CvBridge()
        self.lock = threading.Lock()
        self.images = collections.deque(maxlen=15)   # (stamp_ns, Image)
        self.camera_info = None
        self.counters = collections.Counter()
        self.offsets_ms = collections.deque(maxlen=500)
        self.total_ms = 0.0

        self.publisher = self.create_publisher(PointCloud2, self.output_name, qos_from_registry(profiles[output_spec["qos"]]))
        self.create_subscription(Image, image_spec["name"], self.on_image, qos_from_registry(profiles[image_spec["qos"]]))
        self.create_subscription(CameraInfo, info_spec["name"], self.on_info, qos_from_registry(profiles[info_spec["qos"]]))
        self.create_subscription(PointCloud2, points_spec["name"], self.on_points, qos_from_registry(profiles[points_spec["qos"]]))
        self.slot = LatestFrameSlot()
        self.worker = threading.Thread(target=self.run, name="colorize", daemon=True)
        self.worker.start()
        self.get_logger().info(f"input={points_spec['name']} + {image_spec['name']} output={self.output_name} "
                               f"frame={self.map_frame} max_time_offset={self.max_offset_ns / 1e6:.0f} ms")

    def on_image(self, msg: Image) -> None:
        with self.lock:
            self.images.append((stamp_ns(msg.header.stamp), msg))

    def on_info(self, msg: CameraInfo) -> None:
        with self.lock:
            self.camera_info = msg

    def on_points(self, msg: PointCloud2) -> None:
        self.slot.put(msg)

    def run(self) -> None:
        while (msg := self.slot.take()) is not None:
            try:
                self.process(msg)
            except Exception:
                if self.context.ok():
                    raise
                return  # Ctrl+C shut the context down while this scan was in flight

    def destroy_node(self):
        self.slot.close()
        self.worker.join(timeout=5.0)
        return super().destroy_node()

    def skip(self, reason: str) -> None:
        self.counters[reason] += 1
        self.report()

    def report(self) -> None:
        scans = sum(self.counters.values())
        if scans % 50 == 0:
            published = self.counters["published"]
            offsets = sorted(self.offsets_ms)
            self.get_logger().info(
                f"{scans} scans: {dict(self.counters)}; mean processing "
                f"{self.total_ms / max(published, 1):.1f} ms; |image-scan| p50 "
                f"{offsets[len(offsets) // 2] if offsets else float('nan'):.1f} ms")

    def process(self, cloud: PointCloud2) -> None:
        start = time.perf_counter()
        scan_ns = stamp_ns(cloud.header.stamp)
        with self.lock:
            info = self.camera_info
            candidates = list(self.images)
        if info is None:
            return self.skip("no_camera_info")
        try:
            intrinsics = intrinsics_from_camera_info(info.width, info.height, list(info.k), list(info.d), info.distortion_model)
        except ValueError:
            return self.skip("invalid_camera_info")
        if not candidates:
            return self.skip("no_image")
        image_ns, image_msg = min(candidates, key=lambda item: abs(item[0] - scan_ns))
        if abs(image_ns - scan_ns) > self.max_offset_ns:
            return self.skip("no_image_within_offset")
        camera_frame = image_msg.header.frame_id or info.header.frame_id
        try:
            lidar_to_map = matrix_from(self.tf_buffer.lookup_transform(
                self.map_frame, cloud.header.frame_id, Time(nanoseconds=scan_ns), self.tf_timeout))
            lidar_to_camera = matrix_from(self.tf_buffer.lookup_transform_full(
                camera_frame, Time(nanoseconds=image_ns), cloud.header.frame_id, Time(nanoseconds=scan_ns),
                self.map_frame, self.tf_timeout))
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException):
            return self.skip("tf_unavailable")
        points = xyz_from_cloud(cloud.fields, bytes(cloud.data), cloud.point_step, cloud.width * cloud.height,
                                cloud.is_bigendian)
        image = self.bridge.imgmsg_to_cv2(image_msg, desired_encoding="bgr8")
        try:
            result = colorize(points, lidar_to_camera, lidar_to_map, image, intrinsics, self.min_depth, self.cell_px,
                              self.tolerance_m, self.tolerance_rel)
        except ValueError:
            return self.skip("invalid_camera_info")
        if not len(result.rgb):
            return self.skip("no_visible_points")
        out = PointCloud2()
        out.header.stamp = cloud.header.stamp
        out.header.frame_id = self.map_frame
        out.height, out.width = 1, len(result.rgb)
        out.fields, out.is_bigendian, out.point_step = FIELDS, False, 16
        out.row_step, out.is_dense = 16 * out.width, True
        out.data = xyzrgb_bytes(result.points_map, result.rgb)
        self.publisher.publish(out)
        self.offsets_ms.append(abs(image_ns - scan_ns) / 1e6)
        self.total_ms += (time.perf_counter() - start) * 1000.0
        self.counters["published"] += 1
        self.report()


def main() -> None:
    import signal
    rclpy.init()
    node = ColorizerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Ctrl+C reaches the node twice (terminal process group + ros2 launch forwarding).
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
