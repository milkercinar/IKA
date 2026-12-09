#!/usr/bin/env python3
"""GLIM input pre-filter (MVP R16, experiment `glim_ground:=thin` in lio_mapping.launch.py).

Republishes /sensors/lidar/points on the internal /glim_ros/points_thinned (same frame and stamp)
with the ground thinned instead of cropped: in base_link, points within `band_m` above the lowest
point of their `cell_m` column keep only every `keep_every`-th one (terrain_hazards.thin_ground);
everything above the band is kept. GLIM's default body-plane crop (everything below base ground +
ground_band_m) also removed the whole visible ground of a convex mountain top, and GLIM drifted ~1 m
there (EXP_TERRAIN_004). Thinning keeps some ground for height and tilt while trees, rocks and
walls dominate yaw (the EXP_SLAM_003 reason for removing ground at all).

Simulation experiment; not a contract topic (`/glim_ros/*` is GLIM's internal namespace, ADR 2026-11-04).
"""

import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from geometry_msgs.msg import Vector3Stamped
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from tf2_ros import Buffer, TransformException, TransformListener

import terrain_hazards as th

SENSOR_STREAM = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT, durability=DurabilityPolicy.VOLATILE, history=HistoryPolicy.KEEP_LAST, depth=5
)


def matrix(transform):
    t, q = transform.translation, transform.rotation
    x, y, z, w = q.x, q.y, q.z, q.w
    m = np.eye(4)
    m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                 [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                 [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    m[:3, 3] = [t.x, t.y, t.z]
    return m


class GlimGroundThinning(Node):
    def __init__(self):
        super().__init__("glim_ground_thinning")
        self.cell = float(self.declare_parameter("cell_m", 0.5).value)
        self.band = float(self.declare_parameter("band_m", 0.225).value)
        self.keep_every = int(self.declare_parameter("keep_every", 0).value)  # 0: one ground point per keep cell
        # one ground point per keep_cell_m: 0.5 m left too little ground on the dome (GLIM drifted on the
        # descent, EXP_TERRAIN_004 hm37/hm38); a stride of 10 left the near ground dominant (hm35/hm36)
        self.keep_cell = float(self.declare_parameter("keep_cell_m", 0.25).value)
        # fall_m > 0 (glim_ground:=fall): body-plane crop except where the terrain falls more than fall_m
        # below the body ground plane (plane_z in base_link); only there the ground is thinned
        # (terrain_hazards.falling_ground, EXP_TERRAIN_004 g13-)
        self.fall = float(self.declare_parameter("fall_m", 0.0).value)
        self.plane_z = float(self.declare_parameter("plane_z", 0.0).value)
        self.base_from_sensor = None
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.pub = self.create_publisher(PointCloud2, "/glim_ros/points_thinned", SENSOR_STREAM)
        # R18.2: every n-th scan, how well the scan pins x, y and yaw (terrain_hazards.planar_observability,
        # eigenvalues ascending) on the internal /glim_ros/observability, stamped like the scan; the
        # bridge holds GLIM's corrections while the smallest one is low (0: off). ~30-80 ms per scan.
        self.obs_every = int(self.declare_parameter("observability_every", 5).value)
        # R18.1: the rover's own body (same box as lidar_self_filter) is dropped before GLIM: ~5 % of a
        # scan (front module, 0.40-0.53 m from the LiDAR) came through GLIM's 0.3 m near limit and,
        # moving with the rover, pulls its registration towards "no motion". Empty: off.
        self.box_min = np.array(self.declare_parameter("self_box_min", [0.0]).value, dtype=float)
        self.box_max = np.array(self.declare_parameter("self_box_max", [0.0]).value, dtype=float)
        self.obs_pub = self.create_publisher(Vector3Stamped, "/glim_ros/observability", 10)
        self.scans = 0
        self.create_subscription(PointCloud2, "/sensors/lidar/points", self.on_points, SENSOR_STREAM)

    def on_points(self, msg):
        if self.base_from_sensor is None:
            try:  # static mount: looked up once
                self.base_from_sensor = matrix(
                    self.tf_buffer.lookup_transform("base_link", msg.header.frame_id, rclpy.time.Time()).transform)
            except TransformException as error:
                self.get_logger().warn(f"no base_link <- {msg.header.frame_id} yet: {error}", throttle_duration_sec=5.0)
                return
        pts = point_cloud2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)
        xyz = np.stack([pts["x"], pts["y"], pts["z"]], axis=1).astype(np.float64)
        xyz = xyz[np.isfinite(xyz).all(axis=1)]
        in_base = xyz @ self.base_from_sensor[:3, :3].T + self.base_from_sensor[:3, 3]
        if len(self.box_min) == 3 and len(self.box_max) == 3:
            body = np.all((in_base > self.box_min) & (in_base < self.box_max), axis=1)
            xyz, in_base = xyz[~body], in_base[~body]
        if self.fall > 0.0:
            keep = th.falling_ground(in_base, self.cell, self.band, self.keep_cell, self.plane_z, self.fall)
        else:
            keep = th.thin_ground(in_base, self.cell, self.band, self.keep_every, self.keep_cell)
        out = point_cloud2.create_cloud_xyz32(msg.header, xyz[keep].astype(np.float32))
        self.pub.publish(out)
        self.scans += 1
        if self.obs_every > 0 and self.scans % self.obs_every == 0:
            ev = th.planar_observability(in_base)
            obs = Vector3Stamped()
            obs.header = msg.header
            obs.vector.x, obs.vector.y, obs.vector.z = (float(v) for v in ev)
            self.obs_pub.publish(obs)


def main():
    rclpy.init()
    node = GlimGroundThinning()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except RuntimeError:
        # 2026-12-09: a scan callback still publishing while launch's SIGINT tears the context down raises
        # RCLError ("publisher's context is invalid"); only that shutdown race is ignored.
        if rclpy.ok():
            raise
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
