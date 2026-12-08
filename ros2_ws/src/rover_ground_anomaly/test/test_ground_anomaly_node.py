"""In-process ROS 2 contract tests for ground_anomaly_node.py (Hat B, MVP B4).

Verifies:
1. Contract test with static TF: rejects HEALTH_DEGRADED, publishes GroundAnomalyArray
   in `map` frame once >= min_samples valid readings cluster within eps_m.
2. Delayed-TF test (PR #47 review blocker #2): publishes GroundDetectorReading messages
   whose timestamps are 15-20 ms ahead of the latest dynamic /tf, then publishes /tf
   afterward, verifying zero TF drops and full anomaly publication.
"""

import importlib.util
from pathlib import Path
import sys
import time

import pytest

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _load_node_module():
    spec = importlib.util.spec_from_file_location(
        "ground_anomaly_node",
        Path(__file__).resolve().parents[1] / "scripts" / "ground_anomaly_node.py",
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ground_anomaly_node_contract():
    rclpy = pytest.importorskip("rclpy")
    tf2_ros = pytest.importorskip("tf2_ros")
    rover_interfaces = pytest.importorskip("rover_interfaces.msg")
    geometry_msgs = pytest.importorskip("geometry_msgs.msg")

    from rclpy.executors import SingleThreadedExecutor
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy
    import yaml

    GroundDetectorReading = rover_interfaces.GroundDetectorReading
    GroundAnomalyArray = rover_interfaces.GroundAnomalyArray
    TransformStamped = geometry_msgs.TransformStamped

    module = _load_node_module()
    contract = yaml.safe_load((REPO / "compatibility" / "topic_contract.yaml").read_text(encoding="utf-8"))["topics"]

    rclpy.init()
    node = None
    probe = None
    try:
        node = module.GroundAnomalyNode(parameter_overrides=[
            rclpy.parameter.Parameter("topic_contract_file", value=str(REPO / "compatibility" / "topic_contract.yaml")),
            rclpy.parameter.Parameter("qos_profiles_file", value=str(REPO / "compatibility" / "qos_profiles.yaml")),
            rclpy.parameter.Parameter("signal_threshold", value=0.28),
            rclpy.parameter.Parameter("eps_m", value=0.45),
            rclpy.parameter.Parameter("min_samples", value=4),
        ])
        probe = Node("ground_anomaly_probe")
        received = []
        probe.create_subscription(
            GroundAnomalyArray,
            contract["ground_anomalies"]["name"],
            received.append,
            QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE),
        )
        pub = probe.create_publisher(
            GroundDetectorReading,
            contract["ground_detector_reading"]["name"],
            QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT),
        )
        static_tf = tf2_ros.StaticTransformBroadcaster(probe)
        tf_msg = TransformStamped()
        tf_msg.header.frame_id = "map"
        tf_msg.child_frame_id = contract["ground_detector_reading"]["frame"]
        tf_msg.transform.translation.x = 4.2
        tf_msg.transform.translation.y = 1.8
        tf_msg.transform.translation.z = 0.02
        tf_msg.transform.rotation.w = 1.0
        static_tf.sendTransform(tf_msg)

        executor = SingleThreadedExecutor()
        executor.add_node(node)
        executor.add_node(probe)

        for _ in range(10):
            executor.spin_once(timeout_sec=0.05)

        # 1. Degraded reading should be ignored
        deg = GroundDetectorReading()
        deg.header.frame_id = contract["ground_detector_reading"]["frame"]
        deg.header.stamp = probe.get_clock().now().to_msg()
        deg.detector_id = "ground_detector_0"
        deg.normalized_signal = 0.90
        deg.signal_quality = 0.30
        deg.health = GroundDetectorReading.HEALTH_DEGRADED
        deg.source_mode = "fake"
        pub.publish(deg)
        executor.spin_once(timeout_sec=0.05)
        assert not received

        # 2. Four valid readings at (4.2, 1.8) should confirm one GroundAnomaly
        deadline = time.time() + 10.0
        for _ in range(4):
            msg = GroundDetectorReading()
            msg.header.frame_id = contract["ground_detector_reading"]["frame"]
            msg.header.stamp = probe.get_clock().now().to_msg()
            msg.detector_id = "ground_detector_0"
            msg.normalized_signal = 0.78
            msg.signal_quality = 0.95
            msg.health = GroundDetectorReading.HEALTH_OK
            msg.source_mode = "fake"
            pub.publish(msg)
            executor.spin_once(timeout_sec=0.05)

        while not received and time.time() < deadline:
            executor.spin_once(timeout_sec=0.05)

        assert received, "no GroundAnomalyArray received on /perception/ground_anomalies"
        out = received[-1]
        assert out.header.frame_id == "map"
        assert len(out.anomalies) == 1
        anom = out.anomalies[0]
        assert anom.anomaly_id == "anom-0001"
        assert abs(anom.position.x - 4.2) < 1e-3
        assert abs(anom.position.y - 1.8) < 1e-3
        assert anom.observation_count == 4
        assert anom.position_uncertainty_m >= 0.20
        assert node.tf_missing_count == 0
    finally:
        if node is not None:
            node.destroy_node()
        if probe is not None:
            probe.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


def test_ground_anomaly_node_delayed_tf():
    """Readings arriving 15-20 ms before their dynamic /tf must be queued and localized, not dropped."""
    rclpy = pytest.importorskip("rclpy")
    tf2_ros = pytest.importorskip("tf2_ros")
    rover_interfaces = pytest.importorskip("rover_interfaces.msg")
    geometry_msgs = pytest.importorskip("geometry_msgs.msg")
    builtin_interfaces = pytest.importorskip("builtin_interfaces.msg")

    from rclpy.executors import SingleThreadedExecutor
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy
    import yaml

    GroundDetectorReading = rover_interfaces.GroundDetectorReading
    GroundAnomalyArray = rover_interfaces.GroundAnomalyArray
    TransformStamped = geometry_msgs.TransformStamped
    TimeMsg = builtin_interfaces.Time

    module = _load_node_module()
    contract = yaml.safe_load((REPO / "compatibility" / "topic_contract.yaml").read_text(encoding="utf-8"))["topics"]

    rclpy.init()
    node = None
    probe = None
    try:
        node = module.GroundAnomalyNode(parameter_overrides=[
            rclpy.parameter.Parameter("topic_contract_file", value=str(REPO / "compatibility" / "topic_contract.yaml")),
            rclpy.parameter.Parameter("qos_profiles_file", value=str(REPO / "compatibility" / "qos_profiles.yaml")),
            rclpy.parameter.Parameter("signal_threshold", value=0.28),
            rclpy.parameter.Parameter("eps_m", value=0.45),
            rclpy.parameter.Parameter("min_samples", value=4),
            rclpy.parameter.Parameter("tf_wait_timeout_s", value=1.0),
            rclpy.parameter.Parameter("drain_period_s", value=0.01),
        ])
        probe = Node("ground_anomaly_delayed_tf_probe")
        received = []
        probe.create_subscription(
            GroundAnomalyArray,
            contract["ground_anomalies"]["name"],
            received.append,
            QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE),
        )
        pub = probe.create_publisher(
            GroundDetectorReading,
            contract["ground_detector_reading"]["name"],
            QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT),
        )
        dyn_tf = tf2_ros.TransformBroadcaster(probe)
        executor = SingleThreadedExecutor()
        executor.add_node(node)
        executor.add_node(probe)

        # Allow DDS discovery to settle
        for _ in range(10):
            executor.spin_once(timeout_sec=0.05)

        def send_tf(sec: int, nanosec: int, x: float, y: float) -> None:
            tf_msg = TransformStamped()
            tf_msg.header.stamp = TimeMsg(sec=sec, nanosec=nanosec)
            tf_msg.header.frame_id = "map"
            tf_msg.child_frame_id = contract["ground_detector_reading"]["frame"]
            tf_msg.transform.translation.x = x
            tf_msg.transform.translation.y = y
            tf_msg.transform.translation.z = 0.02
            tf_msg.transform.rotation.w = 1.0
            dyn_tf.sendTransform(tf_msg)

        # Initial older TF at t=100.000s
        send_tf(100, 0, 3.0, 1.5)
        for _ in range(5):
            executor.spin_once(timeout_sec=0.02)

        # Publish 4 readings at t=100.100..100.400s BEFORE dynamic TF covers those stamps
        for i in range(1, 5):
            msg = GroundDetectorReading()
            msg.header.frame_id = contract["ground_detector_reading"]["frame"]
            msg.header.stamp = TimeMsg(sec=100, nanosec=i * 100_000_000)
            msg.detector_id = "ground_detector_0"
            msg.normalized_signal = 0.80
            msg.signal_quality = 0.95
            msg.health = GroundDetectorReading.HEALTH_OK
            msg.source_mode = "gazebo"
            pub.publish(msg)
            executor.spin_once(timeout_sec=0.01)

        # Simulate Gazebo TF arriving 20 ms later covering up to t=100.500s
        time.sleep(0.02)
        send_tf(100, 500_000_000, 3.0, 1.5)

        deadline = time.time() + 5.0
        while not received and time.time() < deadline:
            executor.spin_once(timeout_sec=0.02)

        assert received, "delayed-TF readings were dropped instead of producing GroundAnomalyArray"
        out = received[-1]
        assert out.header.frame_id == "map"
        assert len(out.anomalies) == 1
        anom = out.anomalies[0]
        assert anom.anomaly_id == "anom-0001"
        assert abs(anom.position.x - 3.0) < 1e-3
        assert abs(anom.position.y - 1.5) < 1e-3
        assert anom.observation_count == 4
        assert node.tf_missing_count == 0
    finally:
        if node is not None:
            node.destroy_node()
        if probe is not None:
            probe.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
