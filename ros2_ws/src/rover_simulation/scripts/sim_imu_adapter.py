#!/usr/bin/env python3
"""Simulated IMU adapter for Gazebo (MVP R5, simulation-only).

Gazebo Fortress bridges sensor_msgs/Imu with all-zero covariance, which
robot_localization treats as near-perfect certainty. This adapter republishes
the simulation-private /sim/sensors/imu/raw as the contract /sensors/imu/data
with diagonal covariance from config/simulation/sensor_models.yaml, the way a
physical IMU driver reports its own noise. Frame and stamp pass through.
"""

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Imu
import yaml

# compatibility/qos_profiles.yaml
SENSOR_STREAM = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=5,
)


def diagonal3(stddev):
    variance = float(stddev) ** 2
    return [variance, 0.0, 0.0, 0.0, variance, 0.0, 0.0, 0.0, variance]


class SimImuAdapter(Node):
    def __init__(self, **kwargs):
        super().__init__("sim_imu_adapter", **kwargs)
        models_file = self.declare_parameter("sensor_models_file", "").value
        with open(models_file, encoding="utf-8") as stream:
            models = yaml.safe_load(stream)
        if models.get("status") != "simulation_only":
            raise RuntimeError("sensor_models.yaml must be simulation_only for the sim IMU adapter")
        imu = models["imu"]
        self.orientation_cov = diagonal3(imu["reported_orientation_stddev_rad"])
        self.angular_velocity_cov = diagonal3(imu["angular_velocity_noise_stddev_rad_s"])
        self.linear_acceleration_cov = diagonal3(imu["linear_acceleration_noise_stddev_m_s2"])

        self.imu_pub = self.create_publisher(Imu, "/sensors/imu/data", SENSOR_STREAM)
        self.create_subscription(Imu, "/sim/sensors/imu/raw", self.on_imu, SENSOR_STREAM)

    def on_imu(self, msg: Imu):
        msg.orientation_covariance = self.orientation_cov
        msg.angular_velocity_covariance = self.angular_velocity_cov
        msg.linear_acceleration_covariance = self.linear_acceleration_cov
        self.imu_pub.publish(msg)


def main():
    rclpy.init()
    node = SimImuAdapter()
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
