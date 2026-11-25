#!/usr/bin/env python3
"""TEST STAND-IN ONLY: forwards /perception/detections to MQTT so that measure_detection_path.py can be
tried before Rover Core wires R11 into the real Gateway. It is not the Gateway and must not be used as
one: no rate limit, no enable flag, no reconnect handling, no other topics.

It uses the R11 translation (ros2_ws/src/rover_gateway/rover_gateway/detections.py) and the Gateway's
envelope() from the source tree; image size from /sensors/camera/front/camera_info; versions from the
read-only parameters of /perception_detector (`ros2 param get`, once at start).

    python3 ai/tools/stand_in_detection_bridge.py        # env ROVER_ID, MQTT_HOST, MQTT_PORT
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "ros2_ws" / "src" / "rover_gateway"))


def param(name: str) -> str:
    for _ in range(60):
        out = subprocess.run(["ros2", "param", "get", "/perception_detector", name], capture_output=True, text=True)
        if out.returncode == 0 and "String value is:" in out.stdout:
            return out.stdout.split("String value is:", 1)[1].strip()
        time.sleep(1.0)
    raise SystemExit(f"/perception_detector parameter {name} not available")


def main() -> None:
    import paho.mqtt.client as mqtt
    import rclpy
    from rclpy.qos import QoSProfile, ReliabilityPolicy, qos_profile_sensor_data
    from sensor_msgs.msg import CameraInfo
    from vision_msgs.msg import Detection2DArray
    import yaml

    from rover_gateway.contract import envelope
    from rover_gateway.detections import detections_data

    rover_id = os.environ["ROVER_ID"]
    entry = yaml.safe_load((REPO / "compatibility" / "mqtt_contract.yaml").read_text(encoding="utf-8"))["topics"]["perception_detections"]
    topic = entry["path"].replace("{rover_id}", rover_id)
    model_version, dataset_version = param("model_version"), param("dataset_version")

    client = mqtt.Client(client_id=f"ika-stand-in-bridge-{os.getpid()}")
    client.connect(os.environ.get("MQTT_HOST", "127.0.0.1"), int(os.environ.get("MQTT_PORT", "1883")))
    client.loop_start()

    rclpy.init()
    node = rclpy.create_node("stand_in_detection_bridge")
    size = [None, None]

    def on_info(msg):
        size[0], size[1] = int(msg.width), int(msg.height)

    def on_detections(msg):
        data = detections_data(msg, size[0], size[1], model_version, dataset_version)
        if data is not None:
            client.publish(topic, json.dumps(envelope(rover_id, data)), qos=entry["qos"], retain=False)

    node.create_subscription(CameraInfo, "/sensors/camera/front/camera_info", on_info, qos_profile_sensor_data)
    node.create_subscription(Detection2DArray, "/perception/detections", on_detections,
                             QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE))
    node.get_logger().warn(f"TEST STAND-IN bridge (not the Gateway): /perception/detections -> {topic}")
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        client.loop_stop()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
