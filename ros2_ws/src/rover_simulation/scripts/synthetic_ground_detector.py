#!/usr/bin/env python3
"""Synthetic ground-detector adapter for Gazebo (MVP R3, simulation-only).

Publishes the hardware-independent canonical stream
  /sensors/ground_detector/reading  rover_interfaces/msg/GroundDetectorReading
  /sensors/ground_detector/status   diagnostic_msgs/msg/DiagnosticArray
from the ground_detector_link pose and a seeded scenario of inert virtual
targets. The detector pose comes from the simulation-private test-only ground
truth (/sim/ground_truth/odometry); the scenario file is test-only ground truth.
Neither is ever forwarded to production nodes. The signal model is a generic
simulation curve, not detector physics.
"""

import math
import random

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from rover_interfaces.msg import GroundDetectorReading
import yaml

FRAME_ID = "ground_detector_link"
# compatibility/qos_profiles.yaml: sensor_stream and state_reliable.
SENSOR_STREAM = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=5,
)
STATE_RELIABLE = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=10,
)


def rotate(q, v):
    """Rotate vector v by unit quaternion q (x, y, z, w)."""
    x, y, z, w = q
    vx, vy, vz = v
    # t = 2 * cross(q.xyz, v); v' = v + w * t + cross(q.xyz, t)
    tx, ty, tz = 2 * (y * vz - z * vy), 2 * (z * vx - x * vz), 2 * (x * vy - y * vx)
    return (
        vx + w * tx + (y * tz - z * ty),
        vy + w * ty + (z * tx - x * tz),
        vz + w * tz + (x * ty - y * tx),
    )


def target_response(x, y, targets):
    """Generic simulation curve: sum of Gaussian bumps around each inert target."""
    total = 0.0
    for target in targets:
        d2 = (x - target["x"]) ** 2 + (y - target["y"]) ** 2
        total += target["peak"] * math.exp(-d2 / (2.0 * target["sigma_m"] ** 2))
    return total


class SyntheticGroundDetector(Node):
    def __init__(self, **kwargs):
        super().__init__("synthetic_ground_detector", **kwargs)
        targets_file = self.declare_parameter("targets_file", "").value
        dimensions_file = self.declare_parameter("dimensions_file", "").value
        # Test hook (runtime-settable): every reading is degraded while true, as if
        # the head lost ground contact or its signal for a while (EXP_SURVEY_004).
        self.declare_parameter("force_degraded", False)
        # Test hook (runtime-settable): no reading is published while true, as if the
        # head's driver or cable failed (R12, EXP_SURVEY_007). Status reports ERROR.
        self.declare_parameter("force_silent", False)
        with open(targets_file, encoding="utf-8") as stream:
            scenario = yaml.safe_load(stream)
        with open(dimensions_file, encoding="utf-8") as stream:
            dims = yaml.safe_load(stream)
        if scenario.get("status") != "simulation_only_test_ground_truth":
            raise RuntimeError("targets_file is not a simulation-only test ground-truth scenario")

        self.cfg = scenario["detector"]
        self.targets = scenario["targets"]
        self.scenario_id = scenario["scenario_id"]
        self.seed = int(scenario["seed"])
        self.rng = random.Random(self.seed)
        self.mount = dims["sensor_mounts"][FRAME_ID]["xyz"]
        self.pose = None
        self.pose_stamp = None
        self.published = 0
        self.last_health = GroundDetectorReading.HEALTH_UNKNOWN

        self.reading_pub = self.create_publisher(
            GroundDetectorReading, "/sensors/ground_detector/reading", SENSOR_STREAM
        )
        self.status_pub = self.create_publisher(
            DiagnosticArray, "/sensors/ground_detector/status", STATE_RELIABLE
        )
        self.create_subscription(Odometry, "/sim/ground_truth/odometry", self.on_truth, 10)
        self.create_timer(1.0 / float(self.cfg["rate_hz"]), self.publish_reading)
        self.create_timer(1.0, self.publish_status)

    def on_truth(self, msg: Odometry):
        p, q = msg.pose.pose.position, msg.pose.pose.orientation
        self.pose = ((p.x, p.y, p.z), (q.x, q.y, q.z, q.w))
        self.pose_stamp = Time.from_msg(msg.header.stamp)

    def detector_xy(self):
        position, orientation = self.pose
        offset = rotate(orientation, self.mount)
        return position[0] + offset[0], position[1] + offset[1]

    def publish_reading(self):
        now = self.get_clock().now()
        if now.nanoseconds == 0:
            return  # sim clock not started yet
        if bool(self.get_parameter("force_silent").value):
            self.last_health = GroundDetectorReading.HEALTH_UNKNOWN
            return
        if self.cfg["dropout_probability"] > 0 and self.rng.random() < self.cfg["dropout_probability"]:
            return

        msg = GroundDetectorReading()
        msg.header.stamp = now.to_msg()
        msg.header.frame_id = FRAME_ID
        msg.detector_id = self.cfg["detector_id"]
        msg.source_mode = self.cfg["source_mode"]
        msg.normalization_version = self.cfg["normalization_version"]

        stale = self.pose is None or (now - self.pose_stamp).nanoseconds * 1e-9 > self.cfg["pose_timeout_s"]
        if stale:
            msg.health = GroundDetectorReading.HEALTH_FAULT
            msg.normalized_signal = 0.0
            msg.signal_quality = 0.0
        else:
            signal = target_response(*self.detector_xy(), self.targets)
            signal += self.rng.gauss(0.0, self.cfg["noise_stddev"])
            if self.cfg["false_spike_probability"] > 0 and self.rng.random() < self.cfg["false_spike_probability"]:
                signal += self.cfg["false_spike_amplitude"]
            degraded = self.cfg["degraded_probability"] > 0 and self.rng.random() < self.cfg["degraded_probability"]
            degraded = degraded or bool(self.get_parameter("force_degraded").value)
            msg.health = GroundDetectorReading.HEALTH_DEGRADED if degraded else GroundDetectorReading.HEALTH_OK
            msg.signal_quality = float(self.cfg["degraded_quality"] if degraded else self.cfg["nominal_quality"])
            msg.normalized_signal = float(min(1.0, max(0.0, signal)))

        self.last_health = msg.health
        self.reading_pub.publish(msg)
        self.published += 1

    def publish_status(self):
        level = {
            GroundDetectorReading.HEALTH_OK: DiagnosticStatus.OK,
            GroundDetectorReading.HEALTH_DEGRADED: DiagnosticStatus.WARN,
        }.get(self.last_health, DiagnosticStatus.ERROR)
        status = DiagnosticStatus(
            level=level,
            name="ground_detector/synthetic",
            message="simulation-only synthetic detector",
            hardware_id=self.cfg["detector_id"],
            values=[
                KeyValue(key="source_mode", value=self.cfg["source_mode"]),
                KeyValue(key="normalization_version", value=self.cfg["normalization_version"]),
                KeyValue(key="scenario_id", value=self.scenario_id),
                KeyValue(key="seed", value=str(self.seed)),
                KeyValue(key="readings_published", value=str(self.published)),
            ],
        )
        array = DiagnosticArray(status=[status])
        array.header.stamp = self.get_clock().now().to_msg()
        array.header.frame_id = FRAME_ID
        self.status_pub.publish(array)


def main():
    rclpy.init()
    node = SyntheticGroundDetector()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        # 2026-12-09: launch's SIGINT shuts the context down from outside; that is a normal stop, not a crash
        # (every stop printed a traceback and "process has died", which hid real failures in the logs).
        pass
    except RuntimeError:
        # Humble rclpy can fail to take a message while the SIGINT handler tears
        # the context down; only that shutdown race is ignored.
        if rclpy.ok():
            raise
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
