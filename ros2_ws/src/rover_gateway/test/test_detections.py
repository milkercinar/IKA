"""R11 (AI part): /perception/detections -> MQTT perception/detections translation.

No ROS graph: Detection2DArray messages are built in memory. The reference is the AI sample
package ai/samples/ground_station_v0.1/detections.jsonl (131 payloads recorded from the same
detector node in Gazebo): every payload is turned back into a Detection2DArray, translated, and
must give the same data and validate against the schema with the Gateway's own loader.
"""

import json
from pathlib import Path

from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose

from rover_gateway.contract import envelope
from rover_gateway.detections import FRAME_ID, detections_data

from test_telemetry import ROVER_ID, SourceTreeContract  # noqa: E402  (same test directory)

SAMPLE = Path(__file__).resolve().parents[4] / "ai" / "samples" / "ground_station_v0.1" / "detections.jsonl"
MODEL, DATASET = "rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2", "dataset_v0.2+dataset_v0.1"


def array(items, frame=FRAME_ID):
    """items: (class_id or list of (class_id, score) hypotheses, score, cx, cy, w, h)."""
    msg = Detection2DArray()
    msg.header.frame_id = frame
    for class_id, score, cx, cy, w, h in items:
        det = Detection2D()
        det.header.frame_id = frame
        hypotheses = class_id if isinstance(class_id, list) else [(class_id, score)]
        for c, s in hypotheses:
            hyp = ObjectHypothesisWithPose()
            hyp.hypothesis.class_id = c
            hyp.hypothesis.score = float(s)
            det.results.append(hyp)
        det.bbox.center.position.x = float(cx)
        det.bbox.center.position.y = float(cy)
        det.bbox.size_x = float(w)
        det.bbox.size_y = float(h)
        msg.detections.append(det)
    return msg


def test_sample_package_round_trips_and_validates():
    contract = SourceTreeContract()
    payloads = [json.loads(line) for line in SAMPLE.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(payloads) == 131
    for payload in payloads:
        data = payload["data"]
        msg = array([(d["class_id"], d["confidence"], d["bbox_px"]["center_x"], d["bbox_px"]["center_y"],
                      d["bbox_px"]["width"], d["bbox_px"]["height"]) for d in data["detections"]])
        out = detections_data(msg, data["image"]["width_px"], data["image"]["height_px"],
                              data["source"]["model_version"], data["source"]["dataset_version"])
        assert out == data
        assert contract.errors(contract["perception_detections"], envelope(ROVER_ID, out)) == []


def test_empty_array_is_sent_as_no_detection():
    contract = SourceTreeContract()
    out = detections_data(array([]), 1280, 720, MODEL, DATASET)
    assert out["detections"] == []
    assert contract.errors(contract["perception_detections"], envelope(ROVER_ID, out)) == []


def test_nothing_is_sent_without_frame_size_or_versions():
    msg = array([("person", 0.9, 600, 300, 60, 240)])
    assert detections_data(array([("person", 0.9, 600, 300, 60, 240)], frame="base_link"), 1280, 720, MODEL, DATASET) is None
    assert detections_data(msg, 0, 720, MODEL, DATASET) is None
    assert detections_data(msg, 1280, None, MODEL, DATASET) is None
    assert detections_data(msg, True, 720, MODEL, DATASET) is None   # bool is an int in Python (review note)
    assert detections_data(msg, 1280, 720, "", DATASET) is None
    assert detections_data(msg, 1280, 720, MODEL, "") is None


def test_unusable_detections_are_left_out_and_values_kept_in_schema_range():
    contract = SourceTreeContract()
    msg = array([
        ([("truck", 0.45), ("person", 0.81)], None, 640, 360, 50, 200),   # best hypothesis wins
        ("backpack", 1.2, -3.0, 500, 40, 60),                            # score clamped, centre clamped to 0
        ("car", 0.7, 100, 100, 0.0, 50),                                  # zero width: left out
        ("car", 0.7, 100, 100, 0.004, 50),                                # rounds to 0 px: left out
        ("", 0.9, 100, 100, 20, 20),                                      # empty class: left out
        ("person", float("nan"), 100, 100, 20, 20),                       # non-finite: left out
    ])
    msg.detections.append(Detection2D())                                 # no hypothesis: left out
    out = detections_data(msg, 1280, 720, MODEL, DATASET)
    assert [(d["class_id"], d["confidence"], d["bbox_px"]["center_x"]) for d in out["detections"]] == [
        ("person", 0.81, 640.0), ("backpack", 1.0, 0.0)]
    assert contract.errors(contract["perception_detections"], envelope(ROVER_ID, out)) == []


def test_unknown_classes_pass_through():
    # class_id is a free string in schema 1.0.0; the Ground Station labels unknown classes itself.
    out = detections_data(array([("dog", 0.6, 300, 400, 80, 60)]), 1280, 720, MODEL, DATASET)
    assert out["detections"][0]["class_id"] == "dog"
