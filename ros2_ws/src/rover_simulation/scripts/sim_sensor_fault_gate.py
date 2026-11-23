#!/usr/bin/env python3
"""Simulation-only sensor fault gate (MVP R12, test hook).

Started only with the launch argument lidar_fault_gate:=true. The Gazebo bridge
then publishes the LiDAR cloud on the simulation-private
/sim/sensors/lidar/points_raw and this node republishes it unchanged (serialized
bytes, same stamp and frame) on the contract /sensors/lidar/points. While the
runtime parameter `suspend` is true nothing is forwarded, so every consumer
(GLIM, map projection, scan projection and the vehicle freshness interlock) sees
the LiDAR stop at once, the way a driver or cable fault looks on the rover. The
default canonical simulation does not start it and bridges the LiDAR directly.
"""

import importlib

from rcl_interfaces.msg import SetParametersResult
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy

# compatibility/qos_profiles.yaml sensor_stream
SENSOR_STREAM = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=5,
)


def message_class(type_name: str):
    package, _, name = type_name.split("/")
    return getattr(importlib.import_module(f"{package}.msg"), name)


class SimSensorFaultGate(Node):
    def __init__(self, **kwargs):
        super().__init__("sim_sensor_fault_gate", **kwargs)
        input_topic = self.declare_parameter("input_topic", "/sim/sensors/lidar/points_raw").value
        output_topic = self.declare_parameter("output_topic", "/sensors/lidar/points").value
        msg_type = message_class(self.declare_parameter("message_type", "sensor_msgs/msg/PointCloud2").value)
        self.suspended = bool(self.declare_parameter("suspend", False).value)
        self.forwarded = 0
        self.dropped = 0
        self.add_on_set_parameters_callback(self.on_parameters)
        self.pub = self.create_publisher(msg_type, output_topic, SENSOR_STREAM)
        self.create_subscription(msg_type, input_topic, self.on_message, SENSOR_STREAM, raw=True)
        self.get_logger().info(f"sensor fault gate {input_topic} -> {output_topic} (suspend {self.suspended})")

    def on_parameters(self, params):
        for param in params:
            if param.name == "suspend":
                self.suspended = bool(param.value)
                self.get_logger().warning(
                    f"sensor output {'SUSPENDED (simulated sensor loss)' if self.suspended else 'resumed'}; "
                    f"forwarded {self.forwarded}, dropped {self.dropped}")
        return SetParametersResult(successful=True)

    def on_message(self, serialized: bytes):
        if self.suspended:
            self.dropped += 1
            return
        self.forwarded += 1
        self.pub.publish(serialized)


def main():
    rclpy.init()
    node = SimSensorFaultGate()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except RuntimeError:
        # Same Humble shutdown race as sim_imu_adapter: ignored only after shutdown.
        if rclpy.ok():
            raise
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
