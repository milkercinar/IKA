"""In-process ROS 2 test of detection_node.py with the real ONNX models and a dataset image.

Runs once per deployed model card (ai/models). The ONNX files and images are not in Git; a
case is skipped (with the reason) when $IKA_DATA_ROOT does not provide them, so CI without
data still builds.
"""

import json
import os
from pathlib import Path
import sys
import time

import cv2
import pytest

DATA_ROOT = Path(os.environ.get("IKA_DATA_ROOT", os.path.expanduser("~/ika_data")))
DATASET = DATA_ROOT / "datasets" / "dataset_v0.1"
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # source rover_perception module
CARDS = REPO / "ai" / "models"
CASES = [
    ("rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml", DATA_ROOT / "experiments" / "EXP_AI_009" / "onnx" / "rfdetr-nano.onnx"),
    ("rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1.yaml", DATA_ROOT / "experiments" / "EXP_AI_004" / "onnx" / "rfdetr-nano.onnx"),
]


def pick_person_image():
    coco = json.loads((DATASET / "annotated" / "test.json").read_text(encoding="utf-8"))
    large = {a["image_id"] for a in coco["annotations"]
             if a["category_id"] == 1 and not a["iscrowd"] and a["area"] > 20000}
    image = next(i for i in sorted(coco["images"], key=lambda i: i["id"]) if i["id"] in large)
    return cv2.imread(str(DATASET / "raw" / "images" / image["file_name"]), cv2.IMREAD_COLOR)


def single_endpoint(lookup, topic: str, executor, timeout_s: float = 10.0) -> list:
    """Endpoints of a topic once exactly one is visible. A node destroyed by an earlier test (in this or
    another test process) can stay in the DDS graph briefly; this was the intermittent "assert 2 == 1"."""
    deadline = time.time() + timeout_s
    endpoints = lookup(topic)
    while len(endpoints) != 1 and time.time() < deadline:
        executor.spin_once(timeout_sec=0.1)
        endpoints = lookup(topic)
    return endpoints


@pytest.mark.parametrize("card_name,model", CASES)
def test_detections_contract_and_version_parameters(card_name, model):
    if not model.is_file() or not (DATASET / "annotated" / "test.json").is_file():
        pytest.skip(f"needs {model} and dataset_v0.1 under IKA_DATA_ROOT (kept outside Git)")
    import rclpy
    from cv_bridge import CvBridge
    from rclpy.executors import SingleThreadedExecutor
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy
    from sensor_msgs.msg import Image
    from vision_msgs.msg import Detection2DArray
    import yaml
    import importlib.util

    from rover_perception.model_card import load_card
    card = load_card(CARDS / card_name)
    spec = importlib.util.spec_from_file_location("detection_node", Path(__file__).resolve().parents[1] / "scripts" / "detection_node.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    contract = yaml.safe_load((REPO / "compatibility" / "topic_contract.yaml").read_text(encoding="utf-8"))["topics"]
    rclpy.init()
    try:
        node = module.DetectionNode(parameter_overrides=[
            rclpy.parameter.Parameter("model_path", value=str(model)),
            rclpy.parameter.Parameter("model_card_file", value=str(CARDS / card_name)),
            rclpy.parameter.Parameter("topic_contract_file", value=str(REPO / "compatibility" / "topic_contract.yaml")),
            rclpy.parameter.Parameter("qos_profiles_file", value=str(REPO / "compatibility" / "qos_profiles.yaml")),
        ])
        probe = Node("detections_probe")
        received = []
        probe.create_subscription(Detection2DArray, contract["detections"]["name"], received.append,
                                  QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE))
        publisher = probe.create_publisher(Image, contract["camera_front_image"]["name"],
                                           QoSProfile(depth=5, reliability=ReliabilityPolicy.BEST_EFFORT))
        executor = SingleThreadedExecutor()
        executor.add_node(node)
        executor.add_node(probe)

        message = CvBridge().cv2_to_imgmsg(pick_person_image(), encoding="bgr8")
        message.header.frame_id = contract["camera_front_image"]["frame"]
        deadline = time.time() + 90.0  # generous for a cold first start (ONNX load, DDS discovery)
        while not received and time.time() < deadline:
            message.header.stamp = probe.get_clock().now().to_msg()
            publisher.publish(message)
            executor.spin_once(timeout_sec=0.5)
        assert received, "no Detection2DArray received"
        out = received[0]
        assert out.header.frame_id == contract["detections"]["frame"] == "camera_front_optical_frame"
        assert out.detections, "expected at least one detection on an image with a large person"
        allowed = {"person", "car", "truck", "backpack"}
        for det in out.detections:
            assert det.results[0].hypothesis.class_id in allowed
            assert card["score_threshold"] <= det.results[0].hypothesis.score <= 1.0
            assert det.bbox.size_x > 0 and det.bbox.size_y > 0
        assert "person" in {d.results[0].hypothesis.class_id for d in out.detections}

        publishers = single_endpoint(node.get_publishers_info_by_topic, contract["detections"]["name"], executor)
        assert len(publishers) == 1
        assert publishers[0].qos_profile.reliability == ReliabilityPolicy.RELIABLE  # state_reliable
        subscriptions = node.get_subscriptions_info_by_topic(contract["camera_front_image"]["name"])
        assert any(s.qos_profile.reliability == ReliabilityPolicy.BEST_EFFORT for s in subscriptions)  # sensor_stream

        assert node.get_parameter("dataset_version").value == card["dataset_version"]
        assert node.get_parameter("model_sha256").value == node.detector.model_sha256 == card["onnx_sha256"]
        assert node.get_parameter("model_version").value == card["model_version"]
        assert node.score_threshold == card["score_threshold"]
        from rclpy.exceptions import ParameterImmutableException
        try:
            result = node.set_parameters([rclpy.parameter.Parameter("dataset_version", value="tampered")])[0]
            assert not result.successful
        except ParameterImmutableException:
            pass
        assert node.get_parameter("dataset_version").value == card["dataset_version"]
    finally:
        for created in (locals().get("probe"), locals().get("node")):
            if created is not None:
                created.destroy_node()
        rclpy.shutdown()
