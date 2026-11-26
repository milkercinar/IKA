"""hazard_zone_manager (MVP R14, simulation).

/perception/ground_anomalies (suspected indications, any producer: the AI
anomaly node or the clearly labeled Rover Core baseline)
    -> /mapping/hazard_zones  (HazardZoneArray, suspected-hazard keep-out zones)
    -> /rover_hazard/keepout_mask + /rover_hazard/costmap_filter_info (private; Nav2 KeepoutFilter input)

A zone is a suspected-hazard area, never a confirmed mine, and only ever grows:
the rover does not shrink or remove it (reclassification is an authority
process, HazardZone.msg). Nav2 then plans and controls around it.
"""

from __future__ import annotations

from pathlib import Path as FsPath

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Point32
from nav2_msgs.msg import CostmapFilterInfo
from nav_msgs.msg import OccupancyGrid
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rover_interfaces.msg import GroundAnomalyArray, HazardZone, HazardZoneArray
import yaml

from rover_hazard.hazard_core import SUSPECTED_HAZARD, FootprintRadii, ZoneBook, ZonePolicy, keepout_mask

STATE_RELIABLE = QoSProfile(depth=10, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                            durability=DurabilityPolicy.VOLATILE)
LATCHED = QoSProfile(depth=1, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                     durability=DurabilityPolicy.TRANSIENT_LOCAL)
# Private namespace (topic_contract namespace_policy, ADR R14 dilim 1): only the
# Nav2 KeepoutFilter consumes these; /mapping/hazard_zones is the contract output.
MASK_TOPIC = "/rover_hazard/keepout_mask"
FILTER_INFO_TOPIC = "/rover_hazard/costmap_filter_info"


class HazardZoneManager(Node):
    def __init__(self, **kwargs):
        super().__init__("hazard_zone_manager", **kwargs)
        share = FsPath(get_package_share_directory("rover_hazard"))
        policy_file = self.declare_parameter("policy_file", str(share / "config" / "hazard_simulation.yaml")).value
        self.policy = ZonePolicy.from_dict(yaml.safe_load(FsPath(policy_file).read_text(encoding="utf-8")))
        # The mask carries Nav2's inflation (filters run after the inflation layer):
        # radii of the same footprint Nav2 uses (sandbox_dimensions.yaml).
        dimensions_file = self.declare_parameter("dimensions_file", "").value or str(
            FsPath(get_package_share_directory("rover_description")) / "config" / "sandbox_dimensions.yaml")
        dims = yaml.safe_load(FsPath(dimensions_file).read_text(encoding="utf-8"))
        self.radii = FootprintRadii.from_footprint(dims["base_envelope"]["navigation_footprint_xy_m"],
                                                   self.policy.mask_footprint_padding_m)
        self.book = ZoneBook(self.policy)
        self.zones_pub = self.create_publisher(HazardZoneArray, "/mapping/hazard_zones", LATCHED)
        self.mask_pub = self.create_publisher(OccupancyGrid, MASK_TOPIC, LATCHED)
        self.info_pub = self.create_publisher(CostmapFilterInfo, FILTER_INFO_TOPIC, LATCHED)
        self.create_subscription(GroundAnomalyArray, "/perception/ground_anomalies", self.on_anomalies, STATE_RELIABLE)
        self.publish_info()
        self.publish_zones()  # an empty, latched zone list from the start
        self.get_logger().info(f"hazard zones ready, policy {self.policy.version}, margin {self.policy.margin_m} m, "
                               f"mask lethal +{self.radii.inscribed_m:.2f} m, cost to +{self.radii.circumscribed_m:.2f} m")

    def publish_info(self):
        info = CostmapFilterInfo()
        info.header.frame_id = "map"
        info.header.stamp = self.get_clock().now().to_msg()
        info.type = 0  # keepout
        info.filter_mask_topic = MASK_TOPIC
        info.base, info.multiplier = 0.0, 1.0
        self.info_pub.publish(info)

    def on_anomalies(self, msg: GroundAnomalyArray):
        if msg.header.frame_id and msg.header.frame_id != "map":
            self.get_logger().warn(f"ground anomalies in '{msg.header.frame_id}', expected map; ignored")
            return
        changed = False
        for a in msg.anomalies:
            if a.observation_count < 1:
                continue
            if self.book.update(a.anomaly_id, a.position.x, a.position.y, a.position_uncertainty_m, a.confidence):
                changed = True
                z = self.book.zones[a.anomaly_id]
                self.get_logger().info(f"suspected-hazard zone {z.zone_id}: ({z.x:.2f}, {z.y:.2f}) "
                                       f"r {z.radius_m:.2f} m from {a.observation_count} observations")
        if changed:
            self.publish_zones()

    def publish_zones(self):
        stamp = self.get_clock().now().to_msg()
        out = HazardZoneArray()
        out.header.frame_id, out.header.stamp = "map", stamp
        for z in self.book.zones.values():
            zone = HazardZone()
            zone.zone_id = z.zone_id
            zone.classification = SUSPECTED_HAZARD
            zone.boundary.points = [Point32(x=float(x), y=float(y)) for x, y in z.polygon(self.policy.vertices)]
            zone.confidence = float(z.confidence)
            zone.source_anomaly_id = z.source_anomaly_id
            out.zones.append(zone)
        self.zones_pub.publish(out)
        mask = keepout_mask(self.book.zones.values(), self.policy, self.radii)
        grid = OccupancyGrid()
        grid.header.frame_id, grid.header.stamp = "map", stamp
        grid.info.resolution = float(self.policy.mask_resolution_m)
        if mask is None:
            # A one-cell mask: KeepoutFilter needs one to start; -1 changes nothing.
            grid.info.width = grid.info.height = 1
            grid.data = [-1]
        else:
            x0, y0, w, h, data = mask
            grid.info.width, grid.info.height = w, h
            grid.info.origin.position.x, grid.info.origin.position.y = float(x0), float(y0)
            grid.data = [int(v) for v in data.reshape(-1)]
        grid.info.origin.orientation.w = 1.0
        self.mask_pub.publish(grid)


def main():
    rclpy.init()
    node = HazardZoneManager()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
