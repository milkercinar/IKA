#!/usr/bin/env python3
"""base_link -> base_footprint: the rover's ground point with roll and pitch removed (REP-120, ROS 1.5.0).

Nav2 plans and goals live at z = 0 in `map`. Measured in the tilted `base_link`, 1-3.4 m above the plan
on a hill, their horizontal distances came out 0.15-0.6 m short: RPP decided it was within the goal
tolerance while the goal checker did not, and the rover turned on the mountain summit for minutes
(EXP_ROBUST_002, ADR 2026-12-01). Nav2's robot_base_frame is base_footprint: x forward along the
heading, z up along gravity, origin height_above_ground_m below base_link along gravity.

The orientation comes from the local EKF (/localization/odometry, the sole odom -> base_link owner), so
the frame follows the same estimate in Fake, Gazebo and Physical modes; this node owns only this edge.
"""
import math

from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from tf2_ros import TransformBroadcaster


def roll_pitch(qx: float, qy: float, qz: float, qw: float):
    roll = math.atan2(2.0 * (qw * qx + qy * qz), 1.0 - 2.0 * (qx * qx + qy * qy))
    pitch = math.asin(max(-1.0, min(1.0, 2.0 * (qw * qy - qz * qx))))
    return roll, pitch


def level_transform(roll: float, pitch: float, height_m: float):
    """(translation xyz, quaternion xyzw) of base_footprint in base_link for base_link = Rz Ry(pitch) Rx(roll).

    base_footprint = Rz(yaw) at base_link's origin moved height_m down along gravity, so its rotation in
    base_link is (Ry Rx)^T = Rx(-roll) Ry(-pitch) and its origin is -height_m x (gravity up in base_link)."""
    a, b = -roll / 2.0, -pitch / 2.0
    quaternion = (math.sin(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a) * math.sin(b),
                  math.cos(a) * math.cos(b))
    cr, sr, cp, sp = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch)
    up_in_base = np.array([-sp, sr * cp, cr * cp])  # third row of Ry(pitch) Rx(roll)
    return tuple(-height_m * up_in_base), quaternion


class BaseFootprintPublisher(Node):
    def __init__(self):
        super().__init__("base_footprint_publisher")
        self.height = float(self.declare_parameter("height_above_ground_m", 0.0).value)
        self.broadcaster = TransformBroadcaster(self)
        self.create_subscription(Odometry, "/localization/odometry", self.on_odom, 20)

    def on_odom(self, msg: Odometry):
        q = msg.pose.pose.orientation
        translation, rotation = level_transform(*roll_pitch(q.x, q.y, q.z, q.w), self.height)
        tf = TransformStamped()
        tf.header.stamp = msg.header.stamp
        tf.header.frame_id = "base_link"
        tf.child_frame_id = "base_footprint"
        tf.transform.translation.x, tf.transform.translation.y, tf.transform.translation.z = map(float, translation)
        tf.transform.rotation.x, tf.transform.rotation.y, tf.transform.rotation.z, tf.transform.rotation.w = rotation
        self.broadcaster.sendTransform(tf)


def main():
    rclpy.init()
    node = BaseFootprintPublisher()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
