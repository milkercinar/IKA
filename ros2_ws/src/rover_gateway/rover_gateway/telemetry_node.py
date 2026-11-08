"""Gateway telemetry slice: ROS 2 state -> MQTT telemetry (pose, status, battery).

The Gazebo/physical side of the one MQTT contract the Fake Rover already speaks,
so the Ground Station backend switches provider by broker address only. Reads
/localization/pose, /localization/odometry, /vehicle/status and /vehicle/battery;
validates every payload against interfaces/schemas before publishing; never
sends point clouds, video or raw DDS. Commands (navigate/stop/...) are not part
of this slice and are not subscribed.

Configuration comes from the environment (no secret in parameters or source):
ROVER_ID (required), ROVER_MODE (gazebo|real; the Fake Rover owns "fake"),
MQTT_HOST (default 127.0.0.1), MQTT_PORT (1883), MQTT_USERNAME/MQTT_PASSWORD.
Input freshness is wall time since receipt, so a live simulation and a
`ros2 bag play` replay behave the same.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import threading
import time

from ament_index_python.packages import get_package_share_directory
from diagnostic_msgs.msg import DiagnosticArray
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav_msgs.msg import Odometry
import paho.mqtt.client as mqtt
import rclpy
from rclpy.clock import Clock
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState

from rover_gateway import telemetry
from rover_gateway.contract import Contract, envelope

# compatibility/qos_profiles.yaml state_reliable
STATE_RELIABLE = QoSProfile(
    depth=10, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.VOLATILE,
)


def make_client(client_id: str) -> mqtt.Client:
    """paho 1.x (Humble image) and 2.x with the same (1.x) callback signatures."""
    if hasattr(mqtt, "CallbackAPIVersion"):
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id=client_id)
    return mqtt.Client(client_id=client_id)


class TelemetryGateway(Node):
    def __init__(self, contract: Contract, rover_id: str, runtime_mode: str, client: mqtt.Client):
        super().__init__("rover_gateway_telemetry")
        self.pose_period = self.declare_parameter("pose_period_s", 0.5).value
        self.status_period = self.declare_parameter("status_period_s", 2.0).value
        self.battery_period = self.declare_parameter("battery_period_s", 10.0).value
        # Wall seconds without a message before an input counts as lost. /vehicle/status
        # and /vehicle/battery come at 1 Hz *sim* time, i.e. every ~3 s of wall time in a
        # headless simulation at 0.33x real time, hence the longer default.
        pose_stale = self.declare_parameter("pose_stale_after_s", 3.0).value
        vehicle_stale = self.declare_parameter("vehicle_stale_after_s", 5.0).value
        self.stale_after = {"pose": pose_stale, "odometry": pose_stale, "vehicle": vehicle_stale, "battery": vehicle_stale}
        self.contract, self.rover_id, self.runtime_mode, self.client = contract, rover_id, runtime_mode, client
        self.lock = threading.Lock()
        self.pose = self.odometry = self.vehicle = self.battery = None
        self.received: dict[str, float] = {}
        self.last_status: dict | None = None
        self.connected = False
        self.create_subscription(PoseWithCovarianceStamped, "/localization/pose", self.keep("pose"), STATE_RELIABLE)
        self.create_subscription(Odometry, "/localization/odometry", self.keep("odometry"), STATE_RELIABLE)
        self.create_subscription(DiagnosticArray, "/vehicle/status", self.keep("vehicle"), STATE_RELIABLE)
        self.create_subscription(BatteryState, "/vehicle/battery", self.keep("battery"), STATE_RELIABLE)
        # Wall-clock timers: the outward link rate does not follow sim time.
        self.create_timer(self.pose_period, self.publish_pose, clock=Clock())
        self.create_timer(0.5, self.publish_status_if_due, clock=Clock())
        self.create_timer(self.battery_period, self.publish_battery, clock=Clock())
        self.last_status_time = 0.0

    def keep(self, name: str):
        def callback(msg):
            with self.lock:
                setattr(self, name, msg)
                self.received[name] = time.monotonic()
        return callback

    def fresh(self, name: str) -> bool:
        return name in self.received and time.monotonic() - self.received[name] <= self.stale_after[name]

    def send(self, key: str, data: dict) -> bool:
        topic = self.contract[key]
        message = envelope(self.rover_id, data)
        errors = self.contract.errors(topic, message)
        if errors:  # the producer validates before publishing
            self.get_logger().error(f"NOT publishing invalid {key}: {errors}", throttle_duration_sec=5.0)
            return False
        if not self.connected:
            return False
        self.client.publish(topic.path, json.dumps(message), qos=topic.qos, retain=topic.retain)
        return True

    def publish_pose(self):
        with self.lock:
            if not self.fresh("pose"):
                return  # never publish an old pose as current
            speed = telemetry.planar_speed(self.odometry) if self.fresh("odometry") else 0.0
            try:
                data = telemetry.pose_data(self.pose, speed)
            except ValueError as error:
                self.get_logger().error(str(error), throttle_duration_sec=5.0)
                return
        self.send("telemetry_pose", data)

    def status(self) -> dict:
        battery_pct = None
        if self.battery is not None and self.fresh("battery"):
            try:
                battery_pct = telemetry.battery_data(self.battery)["percentage"]
            except ValueError:
                battery_pct = None
        return telemetry.status_data(
            self.vehicle, self.fresh("vehicle"), self.fresh("pose"), battery_pct, self.runtime_mode
        )

    def publish_status_if_due(self):
        """Every status_period_s, and at once when the state changes."""
        with self.lock:
            data = self.status()
        now = time.monotonic()
        if data != self.last_status or now - self.last_status_time >= self.status_period:
            if self.send("telemetry_status", data):
                self.last_status, self.last_status_time = data, now

    def publish_battery(self):
        with self.lock:
            if self.battery is None or not self.fresh("battery"):
                return
            try:
                data = telemetry.battery_data(self.battery)
            except ValueError:
                return
        self.send("telemetry_battery", data)

    # MQTT callbacks (paho network thread)
    def on_connect(self, _client, _userdata, _flags, rc, *_):
        if rc != 0:
            self.get_logger().error(f"MQTT connect failed: rc={rc}")
            return
        self.connected = True
        self.last_status = None  # republish retained state right away
        self.get_logger().info(f"MQTT connected; publishing telemetry for rover '{self.rover_id}'")

    def on_disconnect(self, _client, _userdata, rc, *_):
        self.connected = False
        if rc != 0:
            # A second Gateway with the same ROVER_ID takes over the broker session and the
            # two keep kicking each other off: run one Gateway per rover.
            self.get_logger().warn(
                f"MQTT disconnected (rc={rc}), reconnecting; is another Gateway running for '{self.rover_id}'?",
                throttle_duration_sec=10.0,
            )


def main():
    rover_id = os.environ.get("ROVER_ID", "")
    runtime_mode = os.environ.get("ROVER_MODE", "")
    if not rover_id:
        raise SystemExit("ROVER_ID is not set")
    if runtime_mode not in ("gazebo", "real"):
        raise SystemExit(f"ROVER_MODE must be 'gazebo' or 'real' for the ROS Gateway (got {runtime_mode!r})")
    host = os.environ.get("MQTT_HOST") or "127.0.0.1"
    port = int(os.environ.get("MQTT_PORT") or 1883)
    contract = Contract(Path(get_package_share_directory("rover_gateway")) / "contract", rover_id)

    rclpy.init()
    client = make_client(f"rover-gateway-{rover_id}")
    if os.environ.get("MQTT_USERNAME"):
        client.username_pw_set(os.environ["MQTT_USERNAME"], os.environ.get("MQTT_PASSWORD") or None)
    node = TelemetryGateway(contract, rover_id, runtime_mode, client)
    client.on_connect, client.on_disconnect = node.on_connect, node.on_disconnect
    node.get_logger().info(
        f"MQTT contract {contract.contract_version}, broker {host}:{port}, rover '{rover_id}', mode {runtime_mode}"
    )
    client.connect_async(host, port, keepalive=30)
    client.loop_start()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except RuntimeError:
        if rclpy.ok():  # Humble take_message race during SIGINT teardown
            raise
    finally:
        client.loop_stop()
        client.disconnect()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
