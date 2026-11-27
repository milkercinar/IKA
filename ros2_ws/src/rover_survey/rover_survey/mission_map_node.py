"""Per-mission map archive nodes (MVP R13).

mission_map_recorder: when a survey ends (completed, partial, failed or
cancelled on /mission/survey_status) it saves the newest /mapping/map,
/mapping/traversability, /mapping/survey_state, /mapping/hazard_zones and
/mapping/points to `archive_dir`/<mission>/<UTC time>/ (rover_survey.map_archive).

mission_map_player: loads and verifies one archive and republishes it, latched,
on the private /rover_map_archive/* namespace (review, e.g. RViz). It never
publishes on the live /mapping topics: the archive is in the archived session's
map frame and no relocalization aligns it to the current one.
"""

from __future__ import annotations

import os
from pathlib import Path
import sys
import threading
import time

from geometry_msgs.msg import Point32
from nav_msgs.msg import OccupancyGrid
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rover_interfaces.msg import HazardZone, HazardZoneArray, SurveyGrid, SurveyStatus
from sensor_msgs.msg import PointCloud2, PointField
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header

from rover_survey import map_archive
from rover_survey.map_archive import Grid, Points

SENSOR_STREAM = QoSProfile(depth=1, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.BEST_EFFORT,
                           durability=DurabilityPolicy.VOLATILE)
STATE_RELIABLE = QoSProfile(depth=10, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                            durability=DurabilityPolicy.VOLATILE)
MAP_LATCHED = QoSProfile(depth=1, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                         durability=DurabilityPolicy.TRANSIENT_LOCAL)
TERMINAL = {"completed", "partial", "failed", "cancelled"}
ARCHIVE_NS = "/rover_map_archive"
DEFAULT_DIR = os.path.join(os.path.expanduser("~"), ".ros", "ika_mission_maps")
GRID_SOURCES = {"map": "/mapping/map", "traversability": "/mapping/traversability",
                "survey_state": "/mapping/survey_state"}


def stamp_s(header) -> float:
    return header.stamp.sec + header.stamp.nanosec * 1e-9


def grid_from_msg(topic: str, msg) -> Grid:
    info = msg.info
    if isinstance(msg, SurveyGrid):
        values, msg_type, extra = msg.cells, "rover_interfaces/msg/SurveyGrid", {"policy_version": msg.policy_version}
    else:
        values, msg_type, extra = msg.data, "nav_msgs/msg/OccupancyGrid", {}
    data = np.asarray(values, dtype=np.int8).reshape(info.height, info.width)
    return Grid(topic, msg_type, msg.header.frame_id, stamp_s(msg.header), info.resolution,
                (info.origin.position.x, info.origin.position.y), data, extra)


def zones_from_msg(msg: HazardZoneArray) -> list[dict]:
    return [{"zone_id": z.zone_id, "classification": int(z.classification),
             "boundary_xy_m": [[round(p.x, 4), round(p.y, 4)] for p in z.boundary.points],
             "confidence": round(float(z.confidence), 4), "source_anomaly_id": z.source_anomaly_id}
            for z in msg.zones]


class MissionMapRecorder(Node):
    def __init__(self, **kwargs):
        super().__init__("mission_map_recorder", **kwargs)
        self.root = Path(self.declare_parameter("archive_dir", DEFAULT_DIR).value).expanduser()
        self.settle_s = float(self.declare_parameter("settle_s", 2.0).value)  # wall: last grid after the status
        self.lock = threading.Lock()
        self.grids: dict[str, Grid] = {}
        self.points: Points | None = None
        self.points_msg: PointCloud2 | None = None
        self.zones: list[dict] | None = None
        self.saved: set[str] = set()
        self.due: dict[str, tuple[float, dict]] = {}
        for name, topic in GRID_SOURCES.items():
            msg_type = SurveyGrid if name == "survey_state" else OccupancyGrid
            self.create_subscription(msg_type, topic, self.keep_grid(name, topic), MAP_LATCHED)
        self.create_subscription(HazardZoneArray, "/mapping/hazard_zones", self.on_zones, MAP_LATCHED)
        self.create_subscription(PointCloud2, "/mapping/points", self.on_points, SENSOR_STREAM)
        self.create_subscription(SurveyStatus, "/mission/survey_status", self.on_status, STATE_RELIABLE)
        self.create_timer(0.5, self.save_due)
        self.get_logger().info(f"mission map archive in {self.root}")

    def keep_grid(self, name: str, topic: str):
        def callback(msg):
            if msg.header.frame_id != "map":
                return
            with self.lock:
                self.grids[name] = grid_from_msg(topic, msg)
        return callback

    def on_zones(self, msg: HazardZoneArray):
        with self.lock:
            self.zones = zones_from_msg(msg)

    def on_points(self, msg: PointCloud2):
        if msg.header.frame_id == "map":
            with self.lock:
                self.points_msg = msg  # converted only when saved

    def on_status(self, msg: SurveyStatus):
        if msg.phase not in TERMINAL or not msg.mission_id or msg.mission_id in self.saved:
            return
        mission = {"mission_id": msg.mission_id, "phase": msg.phase, "completion_code": msg.completion_code,
                   "detail": msg.detail}
        with self.lock:
            self.due.setdefault(msg.mission_id, (time.monotonic() + self.settle_s, mission))

    def save_due(self):
        now = time.monotonic()
        with self.lock:
            ready = [(mid, m) for mid, (t, m) in self.due.items() if t <= now]
            for mid, _ in ready:
                del self.due[mid]
            grids, zones, cloud = dict(self.grids), self.zones, self.points_msg
        for mission_id, mission in ready:
            points = None
            if cloud is not None:
                raw = point_cloud2.read_points(cloud, field_names=("x", "y", "z"), skip_nans=True)
                xyz = np.stack([raw["x"], raw["y"], raw["z"]], axis=1).astype(np.float32)
                points = Points("/mapping/points", "sensor_msgs/msg/PointCloud2", "map", stamp_s(cloud.header), xyz)
            try:
                path = map_archive.save_archive(self.root, mission, grids, points, zones)
            except (OSError, map_archive.ArchiveError) as exc:
                self.get_logger().error(f"mission {mission_id}: map archive not saved: {exc}")
                continue
            self.saved.add(mission_id)
            missing = sorted(set(map_archive.GRID_LAYERS + ("points", "hazard_zones"))
                             - set(grids) - ({"points"} if points is not None else set())
                             - ({"hazard_zones"} if zones is not None else set()))
            self.get_logger().info(f"mission {mission_id} ({mission['phase']}): map archive {path}"
                                   + (f", missing {missing}" if missing else ""))


class MissionMapPlayer(Node):
    def __init__(self, **kwargs):
        super().__init__("mission_map_player", **kwargs)
        archive = self.declare_parameter("archive", "").value
        root = Path(self.declare_parameter("archive_dir", DEFAULT_DIR).value).expanduser()
        mission_id = self.declare_parameter("mission_id", "").value
        path = Path(archive).expanduser() if archive else map_archive.latest_archive(root, mission_id or None)
        if path is None:
            raise map_archive.ArchiveError(f"no archive under {root}" + (f" for {mission_id}" if mission_id else ""))
        self.manifest, grids, points, zones = map_archive.load_archive(path)
        self.pubs = []
        stamp = self.get_clock().now().to_msg()
        for name, grid in grids.items():
            if name == "survey_state":
                msg = SurveyGrid()
                msg.cells = grid.data.reshape(-1).tolist()
                msg.policy_version = str(grid.extra.get("policy_version", ""))
            else:
                msg = OccupancyGrid()
                msg.data = grid.data.reshape(-1).tolist()
            msg.header.frame_id, msg.header.stamp = grid.frame_id, stamp
            msg.info.resolution = float(grid.resolution)
            msg.info.width, msg.info.height = int(grid.data.shape[1]), int(grid.data.shape[0])
            msg.info.origin.position.x, msg.info.origin.position.y = map(float, grid.origin_xy)
            msg.info.origin.orientation.w = 1.0
            self.publish_latched(type(msg), f"{ARCHIVE_NS}/{name}", msg)
        if zones is not None:
            out = HazardZoneArray()
            out.header.frame_id, out.header.stamp = "map", stamp
            for z in zones:
                zone = HazardZone()
                zone.zone_id, zone.classification = z["zone_id"], int(z["classification"])
                zone.boundary.points = [Point32(x=float(x), y=float(y)) for x, y in z["boundary_xy_m"]]
                zone.confidence, zone.source_anomaly_id = float(z["confidence"]), z["source_anomaly_id"]
                out.zones.append(zone)
            self.publish_latched(HazardZoneArray, f"{ARCHIVE_NS}/hazard_zones", out)
        if points is not None:
            cloud = point_cloud2.create_cloud(
                Header(frame_id=points.frame_id, stamp=stamp),
                [PointField(name=n, offset=4 * i, datatype=PointField.FLOAT32, count=1) for i, n in enumerate("xyz")],
                points.xyz.tolist())
            self.publish_latched(PointCloud2, f"{ARCHIVE_NS}/points", cloud)
        self.get_logger().info(f"archive {path}: mission {self.manifest['mission_id']} "
                               f"({self.manifest['outcome']['phase']}), saved {self.manifest['saved_utc']}, "
                               f"layers {sorted(self.manifest['layers'])} on {ARCHIVE_NS}/* (archived session's map "
                               "frame, not aligned to this session)")

    def publish_latched(self, msg_type, topic, msg):
        pub = self.create_publisher(msg_type, topic, MAP_LATCHED)
        pub.publish(msg)
        self.pubs.append(pub)


def _spin(factory):
    rclpy.init()
    try:
        node = factory()
    except map_archive.ArchiveError as exc:
        print(f"mission map archive: {exc}", file=sys.stderr)
        rclpy.shutdown()
        return 1
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
    return 0


def recorder_main():
    sys.exit(_spin(MissionMapRecorder))


def player_main():
    sys.exit(_spin(MissionMapPlayer))
