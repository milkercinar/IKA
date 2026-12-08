#!/usr/bin/env python3
"""Publish the R17 hemisphere camera frames (ROS 1.6.0) as static TF from the platform calibration file.

lidar_link -> camera_{left,right}_link -> camera_{left,right}_optical_frame. The transform comes only from the
calibration file (ika_hemisphere_calibration_v0), never from the URDF; a mount change needs a new calibration.
Parameter: calibration_file (required).
"""

import rclpy
import yaml
from geometry_msgs.msg import TransformStamped
from rclpy.node import Node
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster

from rover_colorization.camera import load_calibration
from rover_colorization.tf_frames import static_transforms, translation_quaternion


class HemisphereTf(Node):
    def __init__(self):
        super().__init__("hemisphere_tf")
        path = self.declare_parameter("calibration_file", "").value
        if not path:
            raise RuntimeError("calibration_file parameter is required (no default transform is invented)")
        with open(path, encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        if doc.get("schema") != "ika_hemisphere_calibration_v0":
            raise RuntimeError(f"{path}: schema {doc.get('schema')!r} is not ika_hemisphere_calibration_v0")
        stamp = self.get_clock().now().to_msg()
        msgs = []
        for parent, child, T in static_transforms(load_calibration(path)):
            (x, y, z), (qx, qy, qz, qw) = translation_quaternion(T)
            m = TransformStamped()
            m.header.stamp, m.header.frame_id, m.child_frame_id = stamp, parent, child
            m.transform.translation.x, m.transform.translation.y, m.transform.translation.z = x, y, z
            m.transform.rotation.x, m.transform.rotation.y, m.transform.rotation.z, m.transform.rotation.w = qx, qy, qz, qw
            msgs.append(m)
        if not msgs:
            raise RuntimeError(f"{path}: no left/right camera in the calibration")
        self.broadcaster = StaticTransformBroadcaster(self)
        self.broadcaster.sendTransform(msgs)
        self.get_logger().info(f"static TF for {[m.child_frame_id for m in msgs]} from {path} "
                               f"(status {doc.get('status', 'unknown')})")


def main():
    rclpy.init()
    node = HemisphereTf()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
