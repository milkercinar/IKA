#!/usr/bin/env python3
"""Read-only demo bridge: Gazebo simulation -> Ground Station (MQTT).

Ground Station tooling (GS-SIM-BRIDGE-001), NOT the rover_gateway package.
It only READS /localization/odometry and publishes two contract topics:
  rover/{ROVER_ID}/telemetry/pose    (qos 0, every 0.5 s)
  rover/{ROVER_ID}/telemetry/status  (qos 1, retain, every 2 s, runtime_mode=gazebo)
It never subscribes to command topics and never sends anything to the rover.
The odom frame is reported as local_map/map: in the sandbox odom starts at the
spawn point and there is no separate map frame yet. Replace this script with
Oguzhan's rover_gateway as soon as that exists (his W06).

Run inside the sim container, while sim.launch.py is running:
  python3 ground_station/tools/sim_pose_bridge.py
Settings come from the environment (.env via docker compose): ROVER_ID,
MQTT_HOST, MQTT_PORT.
"""

import json
import math
import os
import uuid
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node

SCHEMA_VERSION = "1.0.0"
POSE_PERIOD_S = 0.5
STATUS_PERIOD_S = 2.0
MOVING_MPS = 0.02
ODOM_TOPIC = "/localization/odometry"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def envelope(rover_id: str, data: dict) -> dict:
    return {"schema_version": SCHEMA_VERSION, "message_id": str(uuid.uuid4()),
            "rover_id": rover_id, "timestamp": utc_now(), "data": data}


def yaw_from_quaternion(q) -> float:
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class SimPoseBridge(Node):
    def __init__(self, client: mqtt.Client, rover_id: str):
        super().__init__("gs_sim_pose_bridge")
        self.client = client
        self.rover_id = rover_id
        self.last: Odometry | None = None
        self.create_subscription(Odometry, ODOM_TOPIC, self.on_odom, 10)
        self.create_timer(POSE_PERIOD_S, self.publish_pose)
        self.create_timer(STATUS_PERIOD_S, self.publish_status)
        self.get_logger().info(f"reading {ODOM_TOPIC} -> rover/{rover_id}/telemetry/*")

    def on_odom(self, msg: Odometry) -> None:
        self.last = msg

    def speed(self) -> float:
        v = self.last.twist.twist.linear
        return math.hypot(v.x, v.y)

    def send(self, kind: str, data: dict, qos: int, retain: bool) -> None:
        topic = f"rover/{self.rover_id}/telemetry/{kind}"
        self.client.publish(topic, json.dumps(envelope(self.rover_id, data)), qos=qos, retain=retain)

    def publish_pose(self) -> None:
        if self.last is None:
            return  # no odometry yet: send nothing, the screen shows "no data"
        p = self.last.pose.pose
        self.send("pose", {
            "coordinate_system": "local_map",
            "frame_id": "map",
            "pose": {"x_m": round(p.position.x, 3), "y_m": round(p.position.y, 3),
                     "z_m": round(p.position.z, 3),
                     "yaw_rad": round(yaw_from_quaternion(p.orientation), 4)},
            "linear_speed_mps": round(self.speed(), 3),
            "mission_id": None,
        }, qos=0, retain=False)

    def publish_status(self) -> None:
        if self.last is None:
            state, health, faults = "idle", "warning", ["NO_ODOMETRY"]
        else:
            state = "manual" if self.speed() > MOVING_MPS else "idle"
            health, faults = "ok", []
        self.send("status", {"operating_state": state, "health": health,
                             "runtime_mode": "gazebo", "fault_codes": faults},
                  qos=1, retain=True)


def main() -> None:
    rover_id = os.environ.get("ROVER_ID")
    if not rover_id:
        raise SystemExit("ROVER_ID is missing (run through docker compose with ../.env)")
    host = os.environ.get("MQTT_HOST") or "127.0.0.1"
    port = int(os.environ.get("MQTT_PORT") or 1883)

    client = mqtt.Client(client_id=f"gs-sim-bridge-{rover_id}")
    client.connect(host, port, keepalive=30)
    client.loop_start()
    print(f"MQTT {host}:{port} connected, rover_id={rover_id}")

    rclpy.init()
    node = SimPoseBridge(client, rover_id)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        client.loop_stop()
        client.disconnect()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
