"""R11 Gateway wiring: /perception/detections -> MQTT perception/detections (Rover Core part).

The real Gateway node with a recording MQTT stub, an in-process stand-in for the
detector's read-only version parameters (/perception_detector) and a publisher for
camera_info and Detection2DArray. The translation itself is İlker's
rover_gateway.detections (test_detections.py); this checks what the Gateway adds:
image size and version labels from the graph, frame rule, rate limit, enable flag,
re-read of the labels after a detector restart. No broker, no Gazebo.
"""

import threading
import time

import pytest
import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.parameter import Parameter
from sensor_msgs.msg import CameraInfo
from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose

from rover_gateway.detections import FRAME_ID
from rover_gateway.telemetry_node import TelemetryGateway

from test_commands import RecordingClient, wait_for  # noqa: E402  (same test directory)
from test_telemetry import ROVER_ID, SourceTreeContract  # noqa: E402

MODEL, DATASET = "rfdetr-nano-test-v1", "dataset_test_v1"


def detector_node(model=MODEL, dataset=DATASET):
    node = rclpy.create_node("perception_detector")
    node.declare_parameter("model_version", model)
    node.declare_parameter("dataset_version", dataset)
    return node


def array(n=1, frame=FRAME_ID, x=600.0):
    msg = Detection2DArray()
    msg.header.frame_id = frame
    for k in range(n):
        det = Detection2D()
        hyp = ObjectHypothesisWithPose()
        hyp.hypothesis.class_id, hyp.hypothesis.score = "person", 0.8
        det.results.append(hyp)
        det.bbox.center.position.x, det.bbox.center.position.y = x + k, 300.0
        det.bbox.size_x, det.bbox.size_y = 60.0, 200.0
        msg.detections.append(det)
    return msg


@pytest.fixture
def rig(request):
    enabled = getattr(request, "param", True)
    rclpy.init()
    contract = SourceTreeContract()
    gateway = TelemetryGateway(contract, ROVER_ID, "gazebo", RecordingClient(),
                               parameter_overrides=[Parameter("detections", value=enabled)])
    gateway.connected = True
    source = rclpy.create_node("camera_and_detector_stub")
    info_pub = source.create_publisher(CameraInfo, "/sensors/camera/front/camera_info", 5)
    det_pub = source.create_publisher(Detection2DArray, "/perception/detections", 10)
    executor = MultiThreadedExecutor(num_threads=4)
    for node in (gateway, source):
        executor.add_node(node)
    thread = threading.Thread(target=executor.spin, daemon=True)
    thread.start()
    rig = {"gateway": gateway, "contract": contract, "info": info_pub, "det": det_pub, "executor": executor,
           "detector": None}
    yield rig
    executor.shutdown()
    for node in (gateway, source, rig["detector"]):
        if node is not None:
            node.destroy_node()
    rclpy.shutdown()


def start_detector(rig, **labels):
    if rig["detector"] is not None:
        rig["executor"].remove_node(rig["detector"])
        rig["detector"].destroy_node()
    rig["detector"] = detector_node(**labels)
    rig["executor"].add_node(rig["detector"])


def camera_info(rig):
    msg = CameraInfo()
    msg.header.frame_id = FRAME_ID
    msg.width, msg.height = 1280, 720
    rig["info"].publish(msg)


def sent(rig):
    path = rig["contract"]["perception_detections"].path
    return [(m, r) for t, m, r in rig["gateway"].client.published if t == path]


def test_nothing_is_sent_until_image_size_and_version_labels_are_known(rig):
    rig["det"].publish(array())
    time.sleep(1.0)
    assert sent(rig) == []                          # no camera_info, no detector
    start_detector(rig)
    for _ in range(30):
        camera_info(rig)
        rig["det"].publish(array())
        time.sleep(0.1)
        if sent(rig):
            break
    assert wait_for(lambda: sent(rig), 10)
    message, retained = sent(rig)[-1]
    assert retained is False
    data = message["data"]
    assert data["source"]["model_version"] == MODEL and data["source"]["dataset_version"] == DATASET
    assert data["image"] == {"width_px": 1280, "height_px": 720}
    assert data["detections"][0]["class_id"] == "person"
    assert rig["contract"].errors(rig["contract"]["perception_detections"], message) == []


def test_rate_is_limited_and_the_newest_list_wins(rig):
    start_detector(rig)
    camera_info(rig)
    assert wait_for(lambda: rig["gateway"].detector_versions is not None and rig["gateway"].image_size, 10)
    mark = len(sent(rig))
    started = time.monotonic()
    for k in range(40):                              # 20 Hz for 2 s
        rig["det"].publish(array(x=100.0 + k))
        time.sleep(0.05)
    time.sleep(0.5)
    out = sent(rig)[mark:]
    elapsed = time.monotonic() - started
    assert 0 < len(out) <= elapsed / 0.19 + 1        # at most five a second
    assert out[-1][0]["data"]["detections"][0]["bbox_px"]["center_x"] == 139.0   # the last one sent


def test_wrong_frame_and_empty_lists(rig):
    start_detector(rig)
    camera_info(rig)
    assert wait_for(lambda: rig["gateway"].detector_versions is not None and rig["gateway"].image_size, 10)
    mark = len(sent(rig))
    rig["det"].publish(array(frame="base_link"))
    time.sleep(0.6)
    assert sent(rig)[mark:] == []
    rig["det"].publish(array(n=0))                  # "no detection" is still sent
    assert wait_for(lambda: len(sent(rig)) > mark, 5)
    assert sent(rig)[-1][0]["data"]["detections"] == []


def test_labels_are_re_read_after_a_detector_restart(rig):
    start_detector(rig)
    camera_info(rig)
    assert wait_for(lambda: rig["gateway"].detector_versions == (MODEL, DATASET), 10)
    start_detector(rig, model="rfdetr-nano-test-v2", dataset="dataset_test_v2")
    assert wait_for(lambda: rig["gateway"].detector_versions == ("rfdetr-nano-test-v2", "dataset_test_v2"), 15)


@pytest.mark.parametrize("rig", [False], indirect=True)
def test_disabled_sends_nothing(rig):
    start_detector(rig)
    for _ in range(10):
        camera_info(rig)
        rig["det"].publish(array())
        time.sleep(0.1)
    time.sleep(0.5)
    assert sent(rig) == []
