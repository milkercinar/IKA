"""R13 map archive on a ROS graph (no simulator): a finished survey is saved, the player restores it."""

import os
import time

from geometry_msgs.msg import Point32
from nav_msgs.msg import OccupancyGrid
import numpy as np
import pytest
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rover_interfaces.msg import HazardZone, HazardZoneArray, SurveyGrid, SurveyStatus
from sensor_msgs.msg import PointCloud2, PointField
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header

from rover_survey import map_archive
from rover_survey.mission_map_node import ARCHIVE_NS, MissionMapPlayer, MissionMapRecorder

LATCHED = QoSProfile(depth=1, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                     durability=DurabilityPolicy.TRANSIENT_LOCAL)
RELIABLE = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
BEST_EFFORT = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)


@pytest.fixture
def ros():
    os.environ.setdefault("ROS_DOMAIN_ID", "78")
    rclpy.init()
    executor = SingleThreadedExecutor()
    nodes = []

    def add(node):
        nodes.append(node)
        executor.add_node(node)
        return node

    def spin_until(predicate, timeout=8.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and not predicate():
            executor.spin_once(timeout_sec=0.05)
        return predicate()

    yield add, spin_until
    executor.shutdown()
    for node in nodes:
        node.destroy_node()
    rclpy.shutdown()


def occupancy(values, w, h):
    g = OccupancyGrid()
    g.header.frame_id = "map"
    g.info.resolution, g.info.width, g.info.height = 0.2, w, h
    g.info.origin.position.x, g.info.origin.position.y = -1.0, -2.0
    g.info.origin.orientation.w = 1.0
    g.data = values
    return g


def test_finished_survey_is_archived_and_restored_on_the_private_namespace(ros, tmp_path):
    add, spin_until = ros
    recorder = add(MissionMapRecorder(parameter_overrides=[Parameter("archive_dir", value=str(tmp_path)),
                                                           Parameter("settle_s", value=0.2)]))
    probe = add(rclpy.create_node("archive_probe"))
    pubs = {
        "map": probe.create_publisher(OccupancyGrid, "/mapping/map", LATCHED),
        "trav": probe.create_publisher(OccupancyGrid, "/mapping/traversability", LATCHED),
        "survey": probe.create_publisher(SurveyGrid, "/mapping/survey_state", LATCHED),
        "zones": probe.create_publisher(HazardZoneArray, "/mapping/hazard_zones", LATCHED),
        "points": probe.create_publisher(PointCloud2, "/mapping/points", BEST_EFFORT),
        "status": probe.create_publisher(SurveyStatus, "/mission/survey_status", RELIABLE),
    }
    values = [(i % 102) - 1 for i in range(30 * 20)]
    pubs["map"].publish(occupancy(values, 30, 20))
    pubs["trav"].publish(occupancy(list(reversed(values)), 30, 20))
    grid = SurveyGrid()
    grid.header.frame_id = "map"
    grid.info.resolution, grid.info.width, grid.info.height = 0.2, 5, 4
    grid.info.origin.orientation.w = 1.0
    grid.cells = [0, 1, 1, 2, 3] * 4
    grid.policy_version = "survey-policy-v0.1"
    pubs["survey"].publish(grid)
    zones = HazardZoneArray()
    zones.header.frame_id = "map"
    zone = HazardZone()
    zone.zone_id, zone.classification, zone.source_anomaly_id, zone.confidence = "zone-1", 1, "anomaly-001", 0.7
    zone.boundary.points = [Point32(x=3.5, y=1.5), Point32(x=3.0, y=2.0), Point32(x=2.5, y=1.5)]
    zones.zones.append(zone)
    pubs["zones"].publish(zones)
    xyz = np.array([[1.0, 2.0, 0.1], [3.0, -1.0, 0.4], [0.5, 0.5, 1.2]], dtype=np.float32)
    fields = [PointField(name=n, offset=4 * i, datatype=PointField.FLOAT32, count=1) for i, n in enumerate("xyz")]
    cloud = point_cloud2.create_cloud(Header(frame_id="map"), fields, xyz.tolist())
    deadline = time.monotonic() + 8.0  # best effort: publish until the recorder has it
    while recorder.points_msg is None and time.monotonic() < deadline:
        pubs["points"].publish(cloud)
        spin_until(lambda: recorder.points_msg is not None, 0.2)
    spin_until(lambda: len(recorder.grids) == 3 and recorder.zones is not None and recorder.points_msg is not None)
    status = SurveyStatus()
    status.mission_id, status.phase, status.completion_code = "r13-archive", "surveying", ""
    pubs["status"].publish(status)  # not terminal: nothing saved
    spin_until(lambda: False, 0.5)
    assert map_archive.latest_archive(tmp_path) is None
    status.phase, status.completion_code = "completed", "ALL_REACHABLE_CELLS_VISITED"
    pubs["status"].publish(status)
    assert spin_until(lambda: map_archive.latest_archive(tmp_path, "r13-archive") is not None)
    pubs["status"].publish(status)  # the same mission is archived once
    spin_until(lambda: False, 0.8)
    assert len(list((tmp_path / "r13-archive").iterdir())) == 1

    manifest, grids, points, restored_zones = map_archive.load_archive(map_archive.latest_archive(tmp_path))
    assert manifest["missing"] == [] and manifest["outcome"]["completion_code"] == "ALL_REACHABLE_CELLS_VISITED"
    assert grids["map"].data.reshape(-1).tolist() == values
    assert np.allclose(points.xyz, xyz) and restored_zones[0]["zone_id"] == "zone-1"

    player = add(MissionMapPlayer(parameter_overrides=[Parameter("archive_dir", value=str(tmp_path)),
                                                       Parameter("mission_id", value="r13-archive")]))
    assert player.manifest["mission_id"] == "r13-archive"
    got = {}
    probe.create_subscription(OccupancyGrid, f"{ARCHIVE_NS}/map", lambda m: got.setdefault("map", m), LATCHED)
    probe.create_subscription(SurveyGrid, f"{ARCHIVE_NS}/survey_state", lambda m: got.setdefault("survey", m), LATCHED)
    probe.create_subscription(HazardZoneArray, f"{ARCHIVE_NS}/hazard_zones", lambda m: got.setdefault("zones", m),
                              LATCHED)
    probe.create_subscription(PointCloud2, f"{ARCHIVE_NS}/points", lambda m: got.setdefault("points", m), LATCHED)
    assert spin_until(lambda: len(got) == 4)
    assert list(got["map"].data) == values and got["map"].info.origin.position.x == -1.0
    assert list(got["survey"].cells) == list(grid.cells) and got["survey"].policy_version == "survey-policy-v0.1"
    assert got["zones"].zones[0].classification == HazardZone.SUSPECTED_HAZARD
    restored = point_cloud2.read_points(got["points"], field_names=("x", "y", "z"))
    assert np.allclose(np.stack([restored["x"], restored["y"], restored["z"]], axis=1), xyz)


def test_player_without_an_archive_fails_clearly(ros, tmp_path):
    with pytest.raises(map_archive.ArchiveError, match="no archive"):
        MissionMapPlayer(parameter_overrides=[Parameter("archive_dir", value=str(tmp_path))])
