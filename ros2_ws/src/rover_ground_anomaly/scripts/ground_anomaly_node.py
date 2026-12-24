#!/usr/bin/env python3
"""Ground-anomaly filtering and clustering node (Hat B, MVP B4).

Consumes  /sensors/ground_detector/reading  rover_interfaces/msg/GroundDetectorReading
Publishes /perception/ground_anomalies      rover_interfaces/msg/GroundAnomalyArray (frame: map)
Topic names, frame and QoS come from the installed contract registries
(compatibility/topic_contract.yaml, qos_profiles.yaml); nothing is renamed here.

TF handling:
- TransformListener runs with spin_thread=True so /tf ingestion is never blocked.
- Readings whose timestamp is slightly ahead of the latest TF are held in a bounded
  pending queue and drained non-blockingly on a short timer (default 20 ms) until TF
  catches up or tf_wait_timeout_s expires. This prevents live Gazebo extrapolation drops.

Safety invariant: An anomaly is a suspected indication (`suspected_hazard`), never a
confirmed mine; the node never commands `/cmd_vel` and never marks ground safe/cleared.
"""

from __future__ import annotations

import collections
import os
import signal
import sys
import time

from geometry_msgs.msg import Point
from rcl_interfaces.msg import ParameterDescriptor
import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from rover_interfaces.msg import GroundAnomaly, GroundAnomalyArray, GroundDetectorReading
import tf2_ros
import yaml

# Keep the symlink's own directory on sys.path under `colcon build --symlink-install`.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rover_ground_anomaly.ground_clustering import (  # noqa: E402
    HEALTH_OK,
    DeterministicGroundFilter,
    GroundReading,
    IncrementalAnomalyTracker,
)

READ_ONLY = ParameterDescriptor(read_only=True)
RELIABILITY = {"best_effort": ReliabilityPolicy.BEST_EFFORT, "reliable": ReliabilityPolicy.RELIABLE}
DURABILITY = {"volatile": DurabilityPolicy.VOLATILE, "transient_local": DurabilityPolicy.TRANSIENT_LOCAL}
HISTORY = {"keep_last": HistoryPolicy.KEEP_LAST, "keep_all": HistoryPolicy.KEEP_ALL}


def qos_from_registry(profile: dict) -> QoSProfile:
    return QoSProfile(
        reliability=RELIABILITY[profile["reliability"]],
        durability=DURABILITY[profile["durability"]],
        history=HISTORY[profile["history"]],
        depth=int(profile["depth"]),
    )


def load_yaml(path: str) -> dict:
    with open(path, encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def stamp_ns(stamp) -> int:
    return int(stamp.sec) * 10**9 + int(stamp.nanosec)


class GroundAnomalyNode(Node):
    def __init__(self, **kwargs):
        super().__init__("perception_ground_anomaly", **kwargs)
        contract = load_yaml(self.declare_parameter("topic_contract_file", "").value)["topics"]
        profiles = load_yaml(self.declare_parameter("qos_profiles_file", "").value)["profiles"]

        signal_threshold = float(self.declare_parameter("signal_threshold", 0.28).value)
        min_signal_quality = float(self.declare_parameter("min_signal_quality", 0.50).value)
        eps_m = float(self.declare_parameter("eps_m", 0.45).value)
        min_samples = int(self.declare_parameter("min_samples", 4).value)
        min_uncertainty_m = float(self.declare_parameter("min_uncertainty_m", 0.20).value)
        merge_radius_m = float(self.declare_parameter("merge_radius_m", 0.55).value)
        self.tf_wait_timeout_s = float(self.declare_parameter("tf_wait_timeout_s", 0.5).value)
        max_pending = int(self.declare_parameter("max_pending_readings", 200).value)
        drain_period_s = float(self.declare_parameter("drain_period_s", 0.02).value)
        evidence_source = str(self.declare_parameter("evidence_source", "ai_ground_clustering_v0.1").value)
        id_prefix = str(self.declare_parameter("anomaly_id_prefix", "anom").value)

        self.declare_parameter("algorithm_version", "deterministic_clustering_v0.1", READ_ONLY)

        self.input_spec = contract["ground_detector_reading"]
        self.output_spec = contract["ground_anomalies"]
        self.default_detector_frame = self.input_spec["frame"]
        self.map_frame = self.output_spec["frame"]

        self.tracker = IncrementalAnomalyTracker(
            filter_stage=DeterministicGroundFilter(
                signal_threshold=signal_threshold,
                min_signal_quality=min_signal_quality,
                required_health=HEALTH_OK,
            ),
            eps_m=eps_m,
            min_samples=min_samples,
            weighting_power=2.0,
            min_uncertainty_m=min_uncertainty_m,
            merge_radius_m=merge_radius_m,
            id_prefix=id_prefix,
            evidence_source=evidence_source,
        )

        # spin_thread=True ensures /tf callbacks are serviced independently of our node callbacks.
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self, spin_thread=True)

        self._pending: collections.deque[tuple[GroundDetectorReading, float]] = collections.deque()
        self._max_pending = max(1, max_pending)
        self.tf_missing_count = 0
        self.queue_overflow_count = 0
        self.published_updates = 0

        self.publisher = self.create_publisher(
            GroundAnomalyArray,
            self.output_spec["name"],
            qos_from_registry(profiles[self.output_spec["qos"]]),
        )
        self.subscription = self.create_subscription(
            GroundDetectorReading,
            self.input_spec["name"],
            self.on_reading,
            qos_from_registry(profiles[self.input_spec["qos"]]),
        )
        self._drain_timer = self.create_timer(drain_period_s, self._drain_pending)

        self.get_logger().info(
            f"ground_anomaly_node ready: input={self.input_spec['name']} "
            f"output={self.output_spec['name']} frame={self.map_frame} "
            f"threshold={signal_threshold} eps_m={eps_m} min_samples={min_samples} "
            f"tf_wait_timeout_s={self.tf_wait_timeout_s}"
        )

    def on_reading(self, msg: GroundDetectorReading) -> None:
        if len(self._pending) >= self._max_pending:
            self._pending.popleft()
            self.queue_overflow_count += 1
        self._pending.append((msg, time.monotonic()))
        self._drain_pending()

    def _drain_pending(self) -> None:
        if not self._pending:
            return
        now = time.monotonic()
        remaining: collections.deque[tuple[GroundDetectorReading, float]] = collections.deque()

        while self._pending:
            msg, arrival_monotonic = self._pending.popleft()
            source_frame = msg.header.frame_id or self.default_detector_frame
            query_time = Time.from_msg(msg.header.stamp)

            if self.tf_buffer.can_transform(self.map_frame, source_frame, query_time, timeout=Duration(seconds=0.0)):
                try:
                    tf = self.tf_buffer.lookup_transform(
                        self.map_frame,
                        source_frame,
                        query_time,
                        timeout=Duration(seconds=0.0),
                    )
                except tf2_ros.TransformException as exc:
                    self._record_tf_drop(source_frame, exc)
                    continue
                self._process_localized(msg, tf)
            elif (now - arrival_monotonic) >= self.tf_wait_timeout_s:
                self._record_tf_drop(
                    source_frame,
                    f"timed out after {now - arrival_monotonic:.3f}s waiting for TF at stamp "
                    f"{msg.header.stamp.sec}.{msg.header.stamp.nanosec:09d}",
                )
            else:
                remaining.append((msg, arrival_monotonic))

        self._pending = remaining

    def _record_tf_drop(self, source_frame: str, detail: object) -> None:
        self.tf_missing_count += 1
        if self.tf_missing_count == 1 or self.tf_missing_count % 50 == 0:
            self.get_logger().warn(
                f"TF {self.map_frame} <- {source_frame} unavailable "
                f"(dropped={self.tf_missing_count}): {detail}"
            )

    def _process_localized(self, msg: GroundDetectorReading, tf) -> None:
        t = tf.transform.translation
        reading = GroundReading(
            timestamp_ns=stamp_ns(msg.header.stamp),
            detector_id=msg.detector_id or "ground_detector_0",
            normalized_signal=float(msg.normalized_signal),
            signal_quality=float(msg.signal_quality),
            health=int(msg.health),
            source_mode=msg.source_mode or "unknown",
            x_m=float(t.x),
            y_m=float(t.y),
            z_m=float(t.z),
        )

        updated = self.tracker.add_reading(reading)
        if updated is None:
            return

        out = GroundAnomalyArray()
        out.header.stamp = msg.header.stamp
        out.header.frame_id = self.map_frame
        for anom in self.tracker.confirmed_anomalies():
            item = GroundAnomaly()
            item.header.stamp = msg.header.stamp
            item.header.frame_id = self.map_frame
            item.anomaly_id = anom.anomaly_id
            item.position = Point(x=float(anom.x_m), y=float(anom.y_m), z=float(anom.z_m))
            item.position_uncertainty_m = float(anom.position_uncertainty_m)
            item.confidence = float(anom.confidence)
            item.normalized_signal_peak = float(anom.normalized_signal_peak)
            item.detector_id = anom.detector_id
            item.evidence_source = anom.evidence_source
            item.observation_count = int(anom.observation_count)
            out.anomalies.append(item)

        self.publisher.publish(out)
        self.published_updates += 1


def main() -> None:
    rclpy.init()
    node = GroundAnomalyNode()
    stop = False

    def handle_sigint(_sig, _frame):
        nonlocal stop
        stop = True

    signal.signal(signal.SIGINT, handle_sigint)
    try:
        while rclpy.ok() and not stop:
            rclpy.spin_once(node, timeout_sec=0.05)
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
