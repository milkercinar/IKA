#!/usr/bin/env python3
"""Manual-check tool: live EKF vs Gazebo ground-truth pose error (simulation only).

Prints, once per second, the pose change of /localization/odometry and of the
simulation-private, test-only /sim/ground_truth/odometry since the first sample
of each, and their difference (same method as EXP_SLAM_002). Evaluation only:
never part of bringup and never an input to autonomy.
"""

import math

from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy


def planar(msg):
    p, q = msg.pose.pose.position, msg.pose.pose.orientation
    yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
    return p.x, p.y, yaw


def relative(start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    c, s = math.cos(-start[2]), math.sin(-start[2])
    return c * dx - s * dy, s * dx + c * dy, math.atan2(math.sin(end[2] - start[2]), math.cos(end[2] - start[2]))


class LocalizationErrorMonitor(Node):
    def __init__(self):
        super().__init__("localization_error_monitor")
        self.first = {}
        self.latest = {}
        self.create_subscription(
            Odometry,
            "/localization/odometry",
            lambda msg: self.store("ekf", msg),
            QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE),
        )
        self.create_subscription(Odometry, "/sim/ground_truth/odometry", lambda msg: self.store("truth", msg), 10)
        self.create_timer(1.0, self.report)

    def store(self, key, msg):
        pose = planar(msg)
        self.first.setdefault(key, pose)
        self.latest[key] = (pose, msg.pose.pose.position.z)

    def report(self):
        if len(self.latest) < 2:
            self.get_logger().info("waiting for /localization/odometry and /sim/ground_truth/odometry")
            return
        ekf = relative(self.first["ekf"], self.latest["ekf"][0])
        truth = relative(self.first["truth"], self.latest["truth"][0])
        position_error = math.hypot(ekf[0] - truth[0], ekf[1] - truth[1])
        yaw_error = math.atan2(math.sin(ekf[2] - truth[2]), math.cos(ekf[2] - truth[2]))
        self.get_logger().info(
            f"truth dx={truth[0]:+.2f} dy={truth[1]:+.2f} dyaw={math.degrees(truth[2]):+6.1f}deg | "
            f"ekf dx={ekf[0]:+.2f} dy={ekf[1]:+.2f} dyaw={math.degrees(ekf[2]):+6.1f}deg z={self.latest['ekf'][1]:+.2f} | "
            f"error {position_error:.3f} m {math.degrees(yaw_error):+.2f} deg"
        )


def main():
    rclpy.init()
    node = LocalizationErrorMonitor()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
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
