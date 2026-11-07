#!/usr/bin/env python3
"""Front-camera object detection node (MVP I4).

Consumes  /sensors/camera/front/image_raw  sensor_msgs/msg/Image
Publishes /perception/detections           vision_msgs/msg/Detection2DArray
Topic names, frame and QoS come from the installed contract registries
(compatibility/topic_contract.yaml, qos_profiles.yaml); nothing is renamed here.

Model and dataset versions are exposed as read-only ROS parameters
(`model_version`, `dataset_version`, `model_sha256`) so the Gateway can attach them to
the external detections payload without a new topic or custom message
(handoff in workspaces/ai_perception/HANDOFF.md). The node never publishes MQTT and
never commands the vehicle.

Stale-frame policy (MVP I5): the subscription callback only stores the newest image;
a worker thread runs inference on it. An image replaced before it was processed is
dropped and counted, so a detection is never computed on a queued, old frame.
"""

from __future__ import annotations

import signal
import threading
import time

from cv_bridge import CvBridge
from rcl_interfaces.msg import ParameterDescriptor
import rclpy
import rclpy.time
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose
import yaml

from rover_perception.latest_frame import LatestFrameSlot
from rover_perception.rfdetr_onnx import RfdetrOnnxDetector

READ_ONLY = ParameterDescriptor(read_only=True)
RELIABILITY = {"best_effort": ReliabilityPolicy.BEST_EFFORT, "reliable": ReliabilityPolicy.RELIABLE}
DURABILITY = {"volatile": DurabilityPolicy.VOLATILE, "transient_local": DurabilityPolicy.TRANSIENT_LOCAL}
HISTORY = {"keep_last": HistoryPolicy.KEEP_LAST, "keep_all": HistoryPolicy.KEEP_ALL}


def qos_from_registry(profile: dict) -> QoSProfile:
    return QoSProfile(reliability=RELIABILITY[profile["reliability"]], durability=DURABILITY[profile["durability"]],
                      history=HISTORY[profile["history"]], depth=int(profile["depth"]))


def load_yaml(path: str) -> dict:
    with open(path, encoding="utf-8") as stream:
        return yaml.safe_load(stream)


class DetectionNode(Node):
    def __init__(self, **kwargs):
        super().__init__("perception_detector", **kwargs)
        contract = load_yaml(self.declare_parameter("topic_contract_file", "").value)["topics"]
        profiles = load_yaml(self.declare_parameter("qos_profiles_file", "").value)["profiles"]
        classes = load_yaml(self.declare_parameter("classes_file", "").value)["classes"]
        model_path = self.declare_parameter("model_path", "").value
        self.score_threshold = float(self.declare_parameter("score_threshold", 0.5).value)
        self.max_detections = int(self.declare_parameter("max_detections", 100).value)
        num_select = int(self.declare_parameter("num_select", 300).value)
        if not model_path:
            raise ValueError("parameter model_path is required (ONNX file stays outside Git)")

        self.image_spec = contract["camera_front_image"]
        self.output_spec = contract["detections"]
        self.expected_frame = self.image_spec["frame"]
        # Model logit index (COCO category id) -> dataset class_id string; other classes are dropped.
        self.class_map = {int(item["source"]["category_id"]): item["class_id"] for item in classes}

        self.detector = RfdetrOnnxDetector(model_path, num_select=num_select)
        expected_sha = self.declare_parameter("expected_model_sha256", "").value
        if expected_sha and expected_sha != self.detector.model_sha256:
            raise ValueError(f"model sha256 {self.detector.model_sha256} != expected {expected_sha}")
        self.declare_parameter("model_version", self.declare_parameter("model_version_label", "").value
                               or f"rfdetr-onnx-{self.detector.model_sha256[:12]}", READ_ONLY)
        self.declare_parameter("dataset_version", self.declare_parameter("dataset_version_label", "").value,
                               READ_ONLY)
        self.declare_parameter("model_sha256", self.detector.model_sha256, READ_ONLY)

        self.bridge = CvBridge()
        self.publisher = self.create_publisher(Detection2DArray, self.output_spec["name"],
                                               qos_from_registry(profiles[self.output_spec["qos"]]))
        self.subscription = self.create_subscription(Image, self.image_spec["name"], self.on_image,
                                                     qos_from_registry(profiles[self.image_spec["qos"]]))
        self.frames = 0
        self.total_ms = 0.0
        self.total_age_ms = 0.0
        self.warned_frame = False
        self.slot = LatestFrameSlot()
        self.worker = threading.Thread(target=self.run_inference, name="perception_inference", daemon=True)
        self.worker.start()
        self.get_logger().info(
            f"model_version={self.get_parameter('model_version').value} "
            f"dataset_version={self.get_parameter('dataset_version').value} "
            f"input={self.image_spec['name']} output={self.output_spec['name']} "
            f"classes={sorted(self.class_map.values())} score_threshold={self.score_threshold}")

    def on_image(self, msg: Image) -> None:
        self.slot.put(msg)

    def run_inference(self) -> None:
        # take() blocks until a frame arrives and returns None only after slot.close().
        while (msg := self.slot.take()) is not None:
            try:
                self.process(msg)
            except Exception:
                if self.context.ok():
                    raise
                return  # Ctrl+C shut the context down while this frame was in flight


    def destroy_node(self):
        self.slot.close()
        self.worker.join(timeout=5.0)
        return super().destroy_node()

    def process(self, msg: Image) -> None:
        if msg.header.frame_id != self.expected_frame and not self.warned_frame:
            self.get_logger().warning(f"image frame_id '{msg.header.frame_id}' != contract '{self.expected_frame}'")
            self.warned_frame = True
        start = time.perf_counter()
        image = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        detections = self.detector.detect(image)
        out = Detection2DArray()
        out.header = msg.header  # same stamp and optical frame as the source image
        kept = 0
        for det in detections:
            if kept >= self.max_detections or det.score < self.score_threshold:
                break  # detections are sorted by descending score
            class_id = self.class_map.get(det.category_id)
            if class_id is None:
                continue
            item = Detection2D()
            item.header = msg.header
            item.bbox.center.position.x = (det.x1 + det.x2) / 2.0
            item.bbox.center.position.y = (det.y1 + det.y2) / 2.0
            item.bbox.size_x = det.x2 - det.x1
            item.bbox.size_y = det.y2 - det.y1
            hypothesis = ObjectHypothesisWithPose()
            hypothesis.hypothesis.class_id = class_id
            hypothesis.hypothesis.score = det.score
            item.results.append(hypothesis)
            out.detections.append(item)
            kept += 1
        self.publisher.publish(out)
        self.frames += 1
        self.total_ms += (time.perf_counter() - start) * 1000.0
        # Image age at publish time on the node clock (simulation time under use_sim_time).
        self.total_age_ms += (self.get_clock().now() - rclpy.time.Time.from_msg(msg.header.stamp)).nanoseconds / 1e6
        if self.frames % 100 == 0:
            self.get_logger().info(
                f"{self.frames} processed, {self.slot.dropped}/{self.slot.received} stale frames dropped, "
                f"mean processing {self.total_ms / self.frames:.1f} ms, mean image age {self.total_age_ms / self.frames:.1f} ms")


def main() -> None:
    rclpy.init()
    node = DetectionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Ctrl+C reaches the node twice (terminal process group + ros2 launch forwarding);
        # ignore the second one so cleanup is not interrupted midway.
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
