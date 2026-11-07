#!/usr/bin/env python3
"""2D occupancy and 2.5D traversability grids in `map` (MVP R6, ROS contract 1.4.0).

Each /sensors/lidar/points scan is placed in `map` with the TF chain
map -> odom -> base_link (GLIM-corrected via lio_map_bridge) and accumulated in
a fixed grid that keeps, per cell, the lowest return and hit counts in vertical
bins. Raw scans are used rather than /mapping/points because GLIM's registration
input excludes the ground band, so its map has no ground. Corrections applied by
GLIM later (loop closure) are not re-applied to cells already filled.

At a fixed rate the node publishes:
- /mapping/map: 100 where enough returns lie between obstacle_min_height_m and
  obstacle_max_height_m above the local ground, 0 where the cell's own lowest
  return is ground without such returns, -1 where ground was not observed
  (including cells seen only from above, e.g. under a canopy);
- /mapping/traversability: 100 for obstacles or lethal slope; otherwise a
  0-99 cost from local slope and small (below obstacle band) steps; -1 unknown.
"Free" is navigation occupancy only, never a survey or safety statement.
"""

import math

from nav_msgs.msg import OccupancyGrid
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from scipy.ndimage import minimum_filter, uniform_filter
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from tf2_ros import Buffer, ExtrapolationException, TransformException, TransformListener

# compatibility/qos_profiles.yaml
SENSOR_STREAM = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT, durability=DurabilityPolicy.VOLATILE, history=HistoryPolicy.KEEP_LAST, depth=5
)
MAP_LATCHED = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL, history=HistoryPolicy.KEEP_LAST, depth=1
)


def matrix(transform):
    t, q = transform.translation, transform.rotation
    x, y, z, w = q.x, q.y, q.z, q.w
    out = np.eye(4)
    out[:3, :3] = [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]
    out[:3, 3] = [t.x, t.y, t.z]
    return out


class MapProjection(Node):
    def __init__(self):
        super().__init__("map_projection")

        def param(name, default):
            return self.declare_parameter(name, default).value

        self.res = param("resolution_m", 0.2)
        size = param("size_m", 60.0)
        self.z_min = param("z_min_m", -3.0)
        z_max = param("z_max_m", 5.0)
        self.z_bin = param("z_bin_m", 0.1)
        self.max_range = param("max_range_m", 25.0)
        self.max_points = param("max_points_per_scan", 20000)
        self.ground_window = max(1, int(round(param("ground_window_m", 1.0) / self.res)) | 1)
        self.wide_ground_window = max(1, int(round(param("wide_ground_window_m", 5.0) / self.res)) | 1)
        self.obstacle_min = param("obstacle_min_height_m", 0.15)
        self.obstacle_max = param("obstacle_max_height_m", 1.2)
        self.min_hits = param("min_obstacle_hits", 3)
        self.max_slope = math.radians(param("max_slope_deg", 20.0))
        self.rough_cost = param("rough_cost", 0.3)
        self.rough_min = param("rough_min_height_m", 0.10)
        self.self_box_min = np.array(param("self_box_min", [-0.7, -0.44, -0.09]))
        self.self_box_max = np.array(param("self_box_max", [0.9, 0.44, 0.75]))
        rate = param("publish_rate_hz", 1.0)

        self.cells = int(round(size / self.res))
        self.origin = -size / 2.0
        self.bins = int(round((z_max - self.z_min) / self.z_bin))
        self.lowest = np.full((self.cells, self.cells), np.inf, dtype=np.float32)
        self.hits = np.zeros((self.cells, self.cells, self.bins), dtype=np.uint16)
        self.rng = np.random.default_rng(0)
        self.pending = None

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.map_pub = self.create_publisher(OccupancyGrid, "/mapping/map", MAP_LATCHED)
        self.trav_pub = self.create_publisher(OccupancyGrid, "/mapping/traversability", MAP_LATCHED)
        self.create_subscription(PointCloud2, "/sensors/lidar/points", self.on_points, SENSOR_STREAM)
        self.create_timer(0.05, self.process_pending)
        self.create_timer(1.0 / rate, self.publish)

    def on_points(self, msg):
        self.pending = msg  # only the newest scan is worth projecting
        self.process_pending()

    def process_pending(self):
        # Never block in a callback (see lio_map_bridge): a scan newer than the
        # latest map -> base_link transform is retried on the next tick.
        msg = self.pending
        if msg is None:
            return
        try:
            tf = self.tf_buffer.lookup_transform("map", msg.header.frame_id, Time.from_msg(msg.header.stamp))
            base_tf = self.tf_buffer.lookup_transform("base_link", msg.header.frame_id, Time.from_msg(msg.header.stamp))
        except ExtrapolationException:
            if (self.get_clock().now() - Time.from_msg(msg.header.stamp)).nanoseconds > 1e9:
                self.pending = None
            return
        except TransformException as error:
            self.pending = None
            self.get_logger().warn(f"scan not placed in map: {error}", throttle_duration_sec=5.0)
            return
        self.pending = None
        self.insert(msg, matrix(tf.transform), matrix(base_tf.transform))

    def insert(self, msg, map_from_sensor, base_from_sensor):
        points = point_cloud2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)
        xyz = np.stack([points["x"], points["y"], points["z"]], axis=1).astype(np.float64)
        xyz = xyz[np.isfinite(xyz).all(axis=1)]
        if len(xyz) > self.max_points:
            xyz = xyz[self.rng.choice(len(xyz), self.max_points, replace=False)]
        in_base = xyz @ base_from_sensor[:3, :3].T + base_from_sensor[:3, 3]
        own_body = np.all((in_base >= self.self_box_min) & (in_base <= self.self_box_max), axis=1)
        near = np.hypot(in_base[:, 0], in_base[:, 1]) <= self.max_range
        xyz = xyz[~own_body & near]
        in_map = xyz @ map_from_sensor[:3, :3].T + map_from_sensor[:3, 3]

        ix = np.floor((in_map[:, 0] - self.origin) / self.res).astype(int)
        iy = np.floor((in_map[:, 1] - self.origin) / self.res).astype(int)
        iz = np.floor((in_map[:, 2] - self.z_min) / self.z_bin).astype(int)
        keep = (ix >= 0) & (ix < self.cells) & (iy >= 0) & (iy < self.cells) & (iz >= 0) & (iz < self.bins)
        ix, iy, iz, z = ix[keep], iy[keep], iz[keep], in_map[keep, 2].astype(np.float32)
        np.minimum.at(self.lowest, (iy, ix), z)
        np.add.at(self.hits, (iy, ix, iz), 1)
        np.minimum(self.hits, 1000, out=self.hits)

    def band_hits(self, cumulative, ground, low_m, high_m):
        """Hits per cell with height above the local ground in [low_m, high_m)."""
        def bin_index(offset):
            index = np.ceil((ground + offset - self.z_min) / self.z_bin)
            return np.clip(np.nan_to_num(index, nan=0), 0, self.bins).astype(int)[:, :, None]

        padded = np.concatenate([np.zeros(cumulative.shape[:2] + (1,), cumulative.dtype), cumulative], axis=2)
        return (np.take_along_axis(padded, bin_index(high_m), 2) - np.take_along_axis(padded, bin_index(low_m), 2))[:, :, 0]

    def grids(self):
        observed = np.isfinite(self.lowest)
        # Local ground is the lowest return in a small window. Where that is more
        # than the obstacle band above the lowest return in a wide window, the
        # small window saw only overhead returns (e.g. under a canopy), so the
        # wide window's ground is used. Real slopes (the ramp) stay local.
        ground = minimum_filter(self.lowest, size=self.ground_window, mode="nearest")
        wide = minimum_filter(self.lowest, size=self.wide_ground_window, mode="nearest")
        ground = np.where(ground - wide > self.obstacle_max, wide, ground)
        ground = np.where(np.isfinite(ground), ground, np.nan)
        cumulative = self.hits.cumsum(axis=2, dtype=np.int32)

        obstacle = (self.band_hits(cumulative, ground, self.obstacle_min, self.obstacle_max) >= self.min_hits) & observed
        rough = self.band_hits(cumulative, ground, self.rough_min, self.obstacle_min) >= self.min_hits
        # A cell is free only where its own lowest return is ground; cells seen
        # only from above (under a canopy) stay unknown, never free.
        ground_seen = observed & (self.lowest - np.nan_to_num(ground, nan=np.inf) < self.obstacle_min) & ~obstacle

        occupancy = np.full(self.lowest.shape, -1, dtype=np.int8)
        occupancy[ground_seen] = 0
        occupancy[obstacle] = 100

        # Ground slope over the local ground window (a nan-aware mean of the
        # ground cells), so cm-scale clods do not read as slope; repeated small
        # steps below the obstacle band add a fixed roughness cost.
        weight = uniform_filter(ground_seen.astype(float), size=self.ground_window, mode="nearest")
        mean = uniform_filter(np.where(ground_seen, self.lowest, 0.0), size=self.ground_window, mode="nearest")
        smooth = np.where(weight > 0.2, mean / np.maximum(weight, 1e-6), np.nan)
        gy, gx = np.gradient(smooth, self.res)
        slope = np.arctan(np.hypot(np.nan_to_num(gx), np.nan_to_num(gy)))
        cost = np.maximum(slope / self.max_slope, self.rough_cost * rough)
        traversability = np.full(self.lowest.shape, -1, dtype=np.int8)
        traversability[ground_seen] = np.clip(np.round(cost[ground_seen] * 99), 0, 99).astype(np.int8)
        traversability[ground_seen & (cost >= 1.0)] = 100
        traversability[obstacle] = 100
        return occupancy, traversability

    def message(self, data):
        grid = OccupancyGrid()
        grid.header.stamp = self.get_clock().now().to_msg()
        grid.header.frame_id = "map"
        grid.info.resolution = float(self.res)
        grid.info.width = grid.info.height = self.cells
        grid.info.origin.position.x = grid.info.origin.position.y = float(self.origin)
        grid.info.origin.orientation.w = 1.0
        grid.data = data.ravel().tolist()
        return grid

    def publish(self):
        if not np.isfinite(self.lowest).any():
            return
        occupancy, traversability = self.grids()
        self.map_pub.publish(self.message(occupancy))
        self.trav_pub.publish(self.message(traversability))


def main():
    rclpy.init()
    node = MapProjection()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
