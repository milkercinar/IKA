#!/usr/bin/env python3
"""Developer viewer: front camera with /perception/detections boxes drawn on it (OpenCV window).

Read-only: subscribes to the contract topics and publishes nothing, so it adds no topic to the
system. Each detection array is drawn on the camera image with the same stamp. Needs a display
(DISPLAY + /tmp/.X11-unix in the container). Press q in the window to quit.

    python3 ai/tools/detection_viewer.py [--sim-time]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
from cv_bridge import CvBridge
import rclpy
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2DArray
import yaml

REPO = Path(__file__).resolve().parents[2]
COLOURS = {"person": (0, 0, 255), "car": (255, 128, 0), "truck": (0, 200, 255), "backpack": (255, 0, 255)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sim-time", action="store_true", help="use /clock (Gazebo)")
    args = parser.parse_args()
    topics = yaml.safe_load((REPO / "compatibility" / "topic_contract.yaml").read_text(encoding="utf-8"))["topics"]

    rclpy.init()
    node = rclpy.create_node("detection_viewer", parameter_overrides=[Parameter("use_sim_time", value=args.sim_time)])
    bridge = CvBridge()
    images, latest = {}, {"msg": None}

    def on_image(msg: Image) -> None:
        images[(msg.header.stamp.sec, msg.header.stamp.nanosec)] = msg
        while len(images) > 60:
            images.pop(next(iter(images)))

    def on_detections(msg: Detection2DArray) -> None:
        latest["msg"] = msg

    node.create_subscription(Image, topics["camera_front_image"]["name"], on_image,
                             QoSProfile(depth=5, reliability=ReliabilityPolicy.BEST_EFFORT))
    node.create_subscription(Detection2DArray, topics["detections"]["name"], on_detections,
                             QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE))
    cv2.namedWindow("IKA detections", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("IKA detections", 960, 540)
    shown = None
    while rclpy.ok():
        rclpy.spin_once(node, timeout_sec=0.03)
        msg = latest["msg"]
        if msg is not None and msg is not shown:
            image_msg = images.get((msg.header.stamp.sec, msg.header.stamp.nanosec))
            if image_msg is not None:
                frame = bridge.imgmsg_to_cv2(image_msg, "bgr8")
                for det in msg.detections:
                    name, score = det.results[0].hypothesis.class_id, det.results[0].hypothesis.score
                    cx, cy, w, h = det.bbox.center.position.x, det.bbox.center.position.y, det.bbox.size_x, det.bbox.size_y
                    p1, p2 = (int(cx - w / 2), int(cy - h / 2)), (int(cx + w / 2), int(cy + h / 2))
                    colour = COLOURS.get(name, (255, 255, 255))
                    cv2.rectangle(frame, p1, p2, colour, 3)
                    cv2.putText(frame, f"{name} {score:.2f}", (p1[0], max(20, p1[1] - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, colour, 2)
                cv2.putText(frame, f"{len(msg.detections)} detections", (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
                cv2.imshow("IKA detections", frame)
                shown = msg
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
