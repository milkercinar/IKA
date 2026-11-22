"""R14 hazard_zone_manager on a ROS graph (no simulator): anomalies in, zones + Nav2 keep-out inputs out."""

import os
from pathlib import Path
import time

from geometry_msgs.msg import Point
from nav2_msgs.msg import CostmapFilterInfo
from nav_msgs.msg import OccupancyGrid
import pytest
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rover_interfaces.msg import GroundAnomaly, GroundAnomalyArray, HazardZone, HazardZoneArray

from rover_hazard.hazard_node import FILTER_INFO_TOPIC, MASK_TOPIC, HazardZoneManager

POLICY_FILE = str(Path(__file__).resolve().parents[1] / "config" / "hazard_simulation.yaml")
DIMENSIONS_FILE = str(Path(__file__).resolve().parents[4] / "config" / "simulation" / "sandbox_dimensions.yaml")
LATCHED = QoSProfile(depth=1, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                     durability=DurabilityPolicy.TRANSIENT_LOCAL)
RELIABLE = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)


@pytest.fixture
def graph():
    os.environ.setdefault("ROS_DOMAIN_ID", "77")
    rclpy.init()
    manager = HazardZoneManager(parameter_overrides=[Parameter("policy_file", value=POLICY_FILE),
                                                     Parameter("dimensions_file", value=DIMENSIONS_FILE)])
    probe = rclpy.create_node("hazard_probe")
    executor = SingleThreadedExecutor()
    executor.add_node(manager)
    executor.add_node(probe)
    got = {"zones": [], "mask": [], "info": []}
    probe.create_subscription(HazardZoneArray, "/mapping/hazard_zones", got["zones"].append, LATCHED)
    probe.create_subscription(OccupancyGrid, MASK_TOPIC, got["mask"].append, LATCHED)
    probe.create_subscription(CostmapFilterInfo, FILTER_INFO_TOPIC, got["info"].append, LATCHED)
    pub = probe.create_publisher(GroundAnomalyArray, "/perception/ground_anomalies", RELIABLE)

    def spin_until(predicate, timeout=5.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and not predicate():
            executor.spin_once(timeout_sec=0.05)
        return predicate()

    yield got, pub, spin_until
    executor.shutdown()
    probe.destroy_node()
    manager.destroy_node()
    rclpy.shutdown()


def anomalies(frame="map", *items):
    msg = GroundAnomalyArray()
    msg.header.frame_id = frame
    for anomaly_id, x, y, u, n in items:
        a = GroundAnomaly()
        a.anomaly_id, a.position = anomaly_id, Point(x=x, y=y)
        a.position_uncertainty_m, a.confidence, a.observation_count = u, 0.6, n
        msg.anomalies.append(a)
    return msg


def test_start_state_is_latched_and_empty(graph):
    got, _, spin_until = graph
    assert spin_until(lambda: got["zones"] and got["mask"] and got["info"])
    assert got["zones"][-1].zones == []
    assert set(got["mask"][-1].data) == {-1}
    info = got["info"][-1]
    assert info.type == 0 and info.filter_mask_topic == MASK_TOPIC and (info.base, info.multiplier) == (0.0, 1.0)


def test_anomaly_makes_a_suspected_zone_and_a_lethal_mask(graph):
    got, pub, spin_until = graph
    spin_until(lambda: got["mask"])
    assert spin_until(lambda: pub.get_subscription_count() > 0)
    pub.publish(anomalies("map", ("anomaly-001", 3.0, 1.5, 0.25, 6)))
    assert spin_until(lambda: got["zones"] and got["zones"][-1].zones)
    zone = got["zones"][-1].zones[0]
    assert zone.classification == HazardZone.SUSPECTED_HAZARD
    assert zone.source_anomaly_id == "anomaly-001" and len(zone.boundary.points) >= 3
    assert spin_until(lambda: len(got["mask"]) >= 2)
    m = got["mask"][-1]
    ix = int((3.0 - m.info.origin.position.x) / m.info.resolution)
    iy = int((1.5 - m.info.origin.position.y) / m.info.resolution)
    assert m.data[iy * m.info.width + ix] == 100
    assert m.header.frame_id == "map"


def test_wrong_frame_and_unobserved_anomalies_make_no_zone(graph):
    got, pub, spin_until = graph
    spin_until(lambda: got["zones"])
    assert spin_until(lambda: pub.get_subscription_count() > 0)
    pub.publish(anomalies("odom", ("anomaly-001", 3.0, 1.5, 0.25, 6)))
    pub.publish(anomalies("map", ("anomaly-002", 1.0, 1.0, 0.25, 0)))
    spin_until(lambda: False, 1.0)
    assert all(not msg.zones for msg in got["zones"])
