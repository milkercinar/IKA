"""MVP R11 Gazebo + Gateway + broker: front-camera detections reach MQTT (EXP_GATEWAY_004).

sim.launch.py (headless) + rover_gateway telemetry.launch.py (detections:=true) + a
real broker. The image size comes from the simulated front camera_info. The detector:
- default (no onnxruntime/model on this machine): an in-test stand-in node named
  perception_detector holds the version parameters and publishes Detection2DArray in
  the contract frame at STAND_IN_HZ (content is synthetic: wiring only);
- R11_REAL_DETECTOR=1: sim.launch.py detections:=true runs İlker's detector instead
  (needs onnxruntime and the model file); content then comes from the camera.
A plain MQTT client checks, fixed before the run (2026-11-24):
1. perception/detections arrives within FIRST_WALL_S of the first detection; every
   message schema-valid, not retained, image size = camera_info, versions = the
   detector's parameters (never hard-coded);
2. at most MAX_RATE_HZ over the run (the Gateway sends the newest list);
3. a Detection2DArray in another frame sends nothing.
Simulation only; no detection-performance claim.
"""

import importlib.util
import json
import os
from pathlib import Path
import socket
import threading
import time
import unittest
import uuid

from ament_index_python.packages import get_package_share_directory
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
import pytest
import rclpy
from rclpy.qos import qos_profile_sensor_data
from rover_gateway.contract import Contract
from rover_gateway.telemetry_node import make_client
from sensor_msgs.msg import CameraInfo
from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose

_SHUTDOWN_SPEC = importlib.util.spec_from_file_location(
    "shutdown_checks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shutdown_checks.py"))
shutdown_checks = importlib.util.module_from_spec(_SHUTDOWN_SPEC)
_SHUTDOWN_SPEC.loader.exec_module(shutdown_checks)

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
ROVER_ID = "ika-test-rover"
os.environ["ROVER_ID"] = ROVER_ID
os.environ["ROVER_MODE"] = "gazebo"
MQTT_HOST = os.environ.get("MQTT_HOST") or "127.0.0.1"
MQTT_PORT = int(os.environ.get("MQTT_PORT") or 1883)
REAL = os.environ.get("R11_REAL_DETECTOR") == "1"

FRAME = "camera_front_optical_frame"
MODEL, DATASET = "stand-in-model-v0", "stand-in-dataset-v0"
STAND_IN_HZ = 10.0
FIRST_WALL_S = 30.0
RUN_WALL_S = 30.0
MAX_RATE_HZ = 5.5               # Gateway cap 5/s (0.19 s period) + timing jitter


def broker_reachable():
    try:
        with socket.create_connection((MQTT_HOST, MQTT_PORT), timeout=2.0):
            return True
    except OSError:
        return False


@pytest.mark.launch_test
def generate_test_description():
    share = get_package_share_directory
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(share("rover_bringup"), "launch", "sim.launch.py")),
        launch_arguments={"headless": "true", "detections": "true" if REAL else "false"}.items(),
    )
    gateway = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(share("rover_gateway"), "launch", "telemetry.launch.py")),
        launch_arguments={"detections": "true"}.items(),
    )
    return launch.LaunchDescription([sim, gateway, launch_testing.actions.ReadyToTest()])


class TestGatewayDetections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("r11_gateway_probe")
        cls.infos = []
        cls.node.create_subscription(CameraInfo, "/sensors/camera/front/camera_info", cls.infos.append,
                                     qos_profile_sensor_data)  # contract sensor_stream (best effort)
        cls.contract = Contract(Path(get_package_share_directory("rover_gateway")) / "contract", ROVER_ID)
        cls.messages, cls.lock = [], threading.Lock()
        cls.client = make_client(f"r11-gs-{uuid.uuid4().hex[:6]}")
        cls.client.on_connect = lambda c, *_: c.subscribe(cls.contract["perception_detections"].path, qos=0)
        cls.client.on_message = cls.on_message

    @classmethod
    def tearDownClass(cls):
        cls.client.loop_stop()
        cls.client.disconnect()
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def on_message(cls, _client, _userdata, msg):
        payload = json.loads(msg.payload)
        errors = Contract.errors(cls.contract["perception_detections"], payload)
        with cls.lock:
            cls.messages.append((time.monotonic(), bool(msg.retain), payload, errors))

    def spin(self, wall, pred=lambda: False):
        end = time.monotonic() + wall
        while time.monotonic() < end and not pred():
            rclpy.spin_once(self.node, timeout_sec=0.02)
        return pred()

    def stand_in(self):
        det = rclpy.create_node("perception_detector")
        det.declare_parameter("model_version", MODEL)
        det.declare_parameter("dataset_version", DATASET)
        return det, det.create_publisher(Detection2DArray, "/perception/detections", 10)

    @staticmethod
    def array(frame=FRAME, k=0):
        msg = Detection2DArray()
        msg.header.frame_id = frame
        d = Detection2D()
        h = ObjectHypothesisWithPose()
        h.hypothesis.class_id, h.hypothesis.score = "person", 0.7
        d.results.append(h)
        d.bbox.center.position.x, d.bbox.center.position.y = 400.0 + k % 50, 300.0
        d.bbox.size_x, d.bbox.size_y = 60.0, 180.0
        msg.detections.append(d)
        return msg

    def test_detections_reach_mqtt_with_the_graph_labels(self):
        if not broker_reachable():
            self.skipTest(f"no MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
        self.client.connect(MQTT_HOST, MQTT_PORT, keepalive=30)
        self.client.loop_start()
        self.assertTrue(self.spin(240.0, lambda: bool(self.infos)), "no camera_info")
        info = self.infos[-1]
        det, pub = (None, None) if REAL else self.stand_in()
        executor_nodes = [self.node] + ([det] if det else [])
        first_sent = time.monotonic()
        k = 0
        period = 1.0 / STAND_IN_HZ
        next_pub = time.monotonic()
        end = time.monotonic() + FIRST_WALL_S + RUN_WALL_S
        while time.monotonic() < end:
            for n in executor_nodes:
                rclpy.spin_once(n, timeout_sec=0.0)
            if pub is not None and time.monotonic() >= next_pub:
                pub.publish(self.array(k=k))
                k += 1
                next_pub += period
            time.sleep(0.005)
        with self.lock:
            got = list(self.messages)
        self.assertTrue(got, "no perception/detections on MQTT")
        first_at = got[0][0] - first_sent
        span = got[-1][0] - got[0][0]
        rate = (len(got) - 1) / span if span > 0 else 0.0
        bad = [e for _, _, _, e in got if e]
        retained = sum(r for _, r, _, _ in got)
        data = got[-1][2]["data"]
        print(f"EXP_GATEWAY_004: real detector {REAL}; {len(got)} messages, first after {first_at:.1f} s, "
              f"rate {rate:.2f} Hz over {span:.1f} s; invalid {len(bad)}, retained {retained}; image "
              f"{data['image']}; source {data['source']}; detections in the last {len(data['detections'])}",
              flush=True)
        self.assertLessEqual(first_at, FIRST_WALL_S)
        self.assertEqual(bad, [])
        self.assertEqual(retained, 0)
        self.assertEqual(data["image"], {"width_px": int(info.width), "height_px": int(info.height)})
        self.assertLessEqual(rate, MAX_RATE_HZ)
        if not REAL:
            self.assertEqual((data["source"]["model_version"], data["source"]["dataset_version"]), (MODEL, DATASET))
            # 3. another frame sends nothing. Wait first: the last valid list may still be held by the
            # Gateway's 0.19 s rate limit (r11 e2e 4: it arrived after the mark and was counted here).
            self.spin(1.0)
            with self.lock:
                mark = len(self.messages)
            for _ in range(20):
                pub.publish(self.array(frame="base_link"))
                for n in executor_nodes:
                    rclpy.spin_once(n, timeout_sec=0.05)
            self.spin(2.0)
            with self.lock:
                self.assertEqual(len(self.messages), mark)
            det.destroy_node()


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        for info in proc_info:
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
