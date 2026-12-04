"""ADR 2026-12-03 live 3D map through the Gateway node.

With a contract that carries the mapping_cloud topic (the repository contract since 1.2.0) a
/mapping/points cloud reaches MQTT, validated, thinned and decodable; with a contract without it
(1.1.0) the publisher stays off.
"""

import time

import numpy as np
import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header
import threading
import yaml

from rover_gateway import map_cloud
from rover_gateway.contract import Contract
from rover_gateway.telemetry_node import TelemetryGateway

from test_commands import RecordingClient  # noqa: E402  (same test directory)
from test_telemetry import ROVER_ID, SourceTreeContract  # noqa: E402

SENSOR_STREAM = QoSProfile(depth=5, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.BEST_EFFORT,
                           durability=DurabilityPolicy.VOLATILE)


def cloud_contract() -> Contract:
    """The repository contract with the ADR 2026-12-03 mapping_cloud topic (written again, so the test
    keeps the topic's registered shape even if the repository file is edited)."""
    tmp = SourceTreeContract().tmp
    path = tmp / "mqtt_contract.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw["topics"]["mapping_cloud"] = {"path": "rover/{rover_id}/mapping/cloud", "qos": 0, "retain": False,
                                      "schema": "interfaces/schemas/mapping_cloud.schema.json"}
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return Contract(tmp, ROVER_ID)


def run_gateway(contract, seconds, publish):
    rclpy.init()
    gateway = TelemetryGateway(contract, ROVER_ID, "gazebo", RecordingClient(),
                               parameter_overrides=[Parameter("map_cloud_period_s", value=0.3)])
    gateway.connected = True
    source = rclpy.create_node("fake_map_projection")
    pub = source.create_publisher(PointCloud2, "/mapping/points", SENSOR_STREAM)
    executor = MultiThreadedExecutor(num_threads=2)
    executor.add_node(gateway)
    executor.add_node(source)
    thread = threading.Thread(target=executor.spin, daemon=True)
    thread.start()
    rng = np.random.default_rng(3)
    xyz = rng.uniform([-10, -10, -1], [10, 10, 2], size=(3000, 3)).astype(np.float32)
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if publish:
            pub.publish(point_cloud2.create_cloud_xyz32(Header(frame_id="map"), xyz))
        time.sleep(0.1)
    executor.shutdown()
    gateway.destroy_node()
    source.destroy_node()
    rclpy.shutdown()
    return gateway.client.published, xyz


def test_cloud_reaches_mqtt_when_the_contract_has_the_topic():
    contract = cloud_contract()
    published, xyz = run_gateway(contract, 3.0, publish=True)
    clouds = [(t, m) for t, m, _ in published if t == contract["mapping_cloud"].path]
    assert clouds, "no mapping_cloud message"
    _, message = clouds[-1]
    assert contract.errors(contract["mapping_cloud"], message) == []
    data = message["data"]
    assert data["source_point_count"] == 3000 and 0 < data["point_count"] <= 3000
    back = map_cloud.decode_points(data)
    nearest = np.min(np.linalg.norm(back[:, None, :2] - xyz[None, :500, :2], axis=2), axis=0)
    assert nearest.max() < 0.3  # each source point is represented within its 0.2 m voxel (xy diagonal 0.28)


def no_cloud_contract() -> Contract:
    """The repository contract without mapping_cloud, as it was in 1.1.0."""
    tmp = SourceTreeContract().tmp
    path = tmp / "mqtt_contract.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw["contract_version"] = "1.1.0"
    raw["topics"].pop("mapping_cloud", None)
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return Contract(tmp, ROVER_ID)


def test_no_cloud_without_the_contract_topic():
    contract = no_cloud_contract()
    assert "mapping_cloud" not in contract.topics
    published, _ = run_gateway(contract, 1.5, publish=True)
    assert not [t for t, _, _ in published if t.endswith("/mapping/cloud")]
