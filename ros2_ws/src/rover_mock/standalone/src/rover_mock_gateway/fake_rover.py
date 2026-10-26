"""Standalone Fake Rover: emulates the Rover Gateway boundary over MQTT.

Version 0.1 subscribes to three command topics and publishes five outward topics
from compatibility/mqtt_contract.yaml. Survey topics are a later milestone. Behaviour follows
docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md. Plain Python, no ROS.

Run from ros2_ws/src/rover_mock/standalone:
    uv run --python 3.10 rover-mock --home 0,0
    """

from __future__ import annotations

import argparse
import json
import logging
import math
import random
import signal
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass

import paho.mqtt.client as mqtt

from .contract import Contract, envelope, find_repo_root, load_env

log = logging.getLogger("fake_rover")

# Simulation constants (fake values, not hardware measurements).
SPEED_MPS = 0.5
ARRIVAL_TOLERANCE_M = 0.2
TICK_S = 0.1
POSE_PERIOD_S = 0.5
STATUS_PERIOD_S = 2.0       # contract: stale after 10 s
BATTERY_PERIOD_S = 10.0     # contract: stale after 60 s
MISSION_PERIOD_S = 2.0      # contract: stale after 30 s
DETECTION_PERIOD_S = 3.0
DRAIN_MOVING_PCT_S = 0.05
DRAIN_IDLE_PCT_S = 0.005
LOW_BATTERY_PCT = 20.0
DEDUPE_WINDOW = 1000

# Fake-rover-local error codes published in mission_status.error_code.
ERR_INVALID_COMMAND = "INVALID_COMMAND"
ERR_ROVER_ID_MISMATCH = "ROVER_ID_MISMATCH"
ERR_WGS84_UNSUPPORTED = "WGS84_NOT_SUPPORTED_BY_FAKE_ROVER"
ERR_HOME_NOT_CONFIGURED = "HOME_NOT_CONFIGURED"
ERR_PREEMPTED = "PREEMPTED_BY_NEW_MISSION"


@dataclass
class Mission:
    mission_id: str
    target_x: float
    target_y: float
    target_yaw: float | None
    start_distance: float
    state: str = "accepted"
    detail: str = ""


class FakeRover:
    def __init__(self, contract: Contract, rover_id: str, runtime_mode: str,
                 home: tuple[float, float] | None, battery: float):
        self.contract = contract
        self.rover_id = rover_id
        self.runtime_mode = runtime_mode
        self.home = home
        self.lock = threading.Lock()
        self.seen_ids: OrderedDict[str, None] = OrderedDict()

        self.x, self.y, self.yaw = 0.0, 0.0, 0.0
        self.speed = 0.0
        self.battery = battery
        self.operating_state = "idle"
        self.mission: Mission | None = None

        self.client: mqtt.Client | None = None
        self.last_mission_pub = 0.0

    # ---------- publishing ----------

    def publish(self, key: str, data: dict) -> None:
        topic = self.contract[key]
        message = envelope(self.rover_id, data)
        errors = self.contract.errors(topic, message)
        if errors:  # producer validates before publish
            log.error("NOT publishing invalid %s: %s", key, errors)
            return
        self.client.publish(topic.path, json.dumps(message), qos=topic.qos, retain=topic.retain)
        log.debug("-> %s %s", topic.path, data)

    def publish_pose(self) -> None:
        self.publish("telemetry_pose", {
            "coordinate_system": "local_map",
            "frame_id": "map",
            "pose": {"x_m": round(self.x, 3), "y_m": round(self.y, 3), "z_m": 0.0,
                     "yaw_rad": round(self.yaw, 4)},
            "linear_speed_mps": round(self.speed, 3),
            "mission_id": self.mission.mission_id if self.active() else None,
        })

    def publish_status(self) -> None:
        low = self.battery < LOW_BATTERY_PCT
        self.publish("telemetry_status", {
            "operating_state": self.operating_state,
            "health": "warning" if low else "ok",
            "runtime_mode": self.runtime_mode,
            "fault_codes": ["LOW_BATTERY"] if low else [],
        })

    def publish_battery(self) -> None:
        self.publish("telemetry_battery", {
            "percentage": round(self.battery, 1),
            "voltage_v": None,   # TBD: no battery model yet
            "current_a": None,
            "charging": False,
        })

    def publish_mission(self, mission_id: str, state: str, progress: float,
                        detail: str, error_code: str | None = None) -> None:
        self.publish("mission_status", {
            "mission_id": mission_id,
            "state": state,
            "progress_percent": round(max(0.0, min(100.0, progress)), 1),
            "detail": detail,
            "error_code": error_code,
        })
        self.last_mission_pub = time.monotonic()
        log.info("mission %s -> %s (%s)", mission_id, state, detail)

    def publish_detection(self) -> None:
        self.publish("perception_detections", {
            "source": {"sensor": "camera_front", "frame_id": "camera_front_optical_frame",
                       "model_version": "fake-rover", "dataset_version": "none"},
            "image": {"width_px": 1280, "height_px": 720},
            "detections": [{
                "class_id": "person",
                "confidence": round(random.uniform(0.6, 0.95), 2),
                "bbox_px": {"center_x": random.randint(200, 1080),
                            "center_y": random.randint(200, 520),
                            "width": 120, "height": 280},
            }] if random.random() < 0.5 else [],
        })

    # ---------- mission helpers ----------

    def active(self) -> bool:
        return self.mission is not None and self.mission.state in ("accepted", "running")

    def progress(self) -> float:
        m = self.mission
        if m.start_distance <= ARRIVAL_TOLERANCE_M:
            return 100.0
        remaining = math.hypot(m.target_x - self.x, m.target_y - self.y)
        return 100.0 * (1.0 - remaining / m.start_distance)

    def start_mission(self, mission_id: str, x: float, y: float, yaw: float | None,
                      detail: str) -> None:
        if self.active():
            old = self.mission
            old.state = "cancelled"
            self.publish_mission(old.mission_id, "cancelled", self.progress(),
                                 "Replaced by a new mission", ERR_PREEMPTED)
        dist = math.hypot(x - self.x, y - self.y)
        self.mission = Mission(mission_id, x, y, yaw, dist, "accepted", detail)
        self.publish_mission(mission_id, "accepted", 0, detail)
        self.mission.state = "running"
        self.operating_state = "autonomous"
        self.publish_mission(mission_id, "running", 0, detail)
        self.publish_status()

    def fail(self, mission_id: str | None, error_code: str, detail: str) -> None:
        log.warning("command rejected: %s (%s)", detail, error_code)
        if mission_id:
            self.publish_mission(mission_id, "failed", 0, detail, error_code)

    # ---------- commands ----------

    def on_message(self, _client, _userdata, msg: mqtt.MQTTMessage) -> None:
        if msg.retain:  # rule 4: never execute retained commands
            log.warning("ignoring retained command on %s", msg.topic)
            return
        topic = self.contract.by_path(msg.topic)
        if topic is None or topic.key not in {
            "command_navigate", "command_stop", "command_return_home"
        }:
            log.warning("ignoring unsupported MQTT topic %s", msg.topic)
            return
        try:
            message = json.loads(msg.payload)
        except (ValueError, UnicodeDecodeError):
            log.warning("ignoring non-JSON payload on %s", msg.topic)
            return
        data = message.get("data") if isinstance(message, dict) else None
        mission_id = data.get("mission_id") if isinstance(data, dict) else None
        mission_id = mission_id if isinstance(mission_id, str) and mission_id else None

        errors = self.contract.errors(topic, message)
        if errors:  # rule 1/9: validate before executing
            self.fail(mission_id, ERR_INVALID_COMMAND, "; ".join(errors)[:300])
            return
        if message["rover_id"] != self.rover_id:
            self.fail(mission_id, ERR_ROVER_ID_MISMATCH,
                      f"rover_id {message['rover_id']} != {self.rover_id}")
            return

        with self.lock:
            msg_id = message["message_id"]
            if msg_id in self.seen_ids:  # rule 2: dedupe
                log.info("duplicate message_id %s ignored", msg_id)
                return
            self.seen_ids[msg_id] = None
            if len(self.seen_ids) > DEDUPE_WINDOW:
                self.seen_ids.popitem(last=False)

            handler = {"command_navigate": self.cmd_navigate,
                       "command_stop": self.cmd_stop,
                       "command_return_home": self.cmd_return_home}[topic.key]
            handler(message["data"])

    def cmd_navigate(self, data: dict) -> None:
        if data["coordinate_system"] != "local_map":
            # The Fake Rover never silently converts WGS84 to local_map.
            self.fail(data["mission_id"], ERR_WGS84_UNSUPPORTED,
                      "Fake Rover only simulates local_map targets")
            return
        t = data["target"]
        self.start_mission(data["mission_id"], t["x_m"], t["y_m"], t["yaw_rad"],
                           "Navigating to local-map target")

    def cmd_stop(self, data: dict) -> None:
        self.speed = 0.0
        self.operating_state = "stopped"
        if self.active():
            m = self.mission
            m.state = "cancelled"
            self.publish_mission(m.mission_id, "cancelled", self.progress(),
                                 f"Stopped: {data['reason']}")
        else:
            log.info("stop received with no active mission")
        self.publish_status()

    def cmd_return_home(self, data: dict) -> None:
        if self.home is None:  # rule 8: fail explicitly, never invent home
            self.fail(data["mission_id"], ERR_HOME_NOT_CONFIGURED,
                      "No home configured (start rover-mock with --home X,Y)")
            return
        self.start_mission(data["mission_id"], self.home[0], self.home[1], None,
                           f"Returning home: {data['reason']}")

    # ---------- simulation loop ----------

    def step(self, dt: float) -> None:
        if self.active():
            m = self.mission
            dx, dy = m.target_x - self.x, m.target_y - self.y
            dist = math.hypot(dx, dy)
            if dist <= ARRIVAL_TOLERANCE_M:
                self.x, self.y, self.speed = m.target_x, m.target_y, 0.0
                if m.target_yaw is not None:
                    self.yaw = m.target_yaw
                m.state = "completed"
                self.operating_state = "idle"
                self.publish_mission(m.mission_id, "completed", 100, "Target reached")
                self.publish_status()
            else:
                self.yaw = math.atan2(dy, dx)
                move = min(SPEED_MPS * dt, dist)
                self.x += move * math.cos(self.yaw)
                self.y += move * math.sin(self.yaw)
                self.speed = SPEED_MPS
        drain = DRAIN_MOVING_PCT_S if self.speed > 0 else DRAIN_IDLE_PCT_S
        self.battery = max(0.0, self.battery - drain * dt)

    def run(self, stop_event: threading.Event) -> None:
        last = {"pose": 0.0, "status": 0.0, "battery": 0.0, "det": 0.0}
        prev = time.monotonic()
        while not stop_event.is_set():
            now = time.monotonic()
            with self.lock:
                self.step(now - prev)
                if now - last["pose"] >= POSE_PERIOD_S:
                    self.publish_pose(); last["pose"] = now
                if now - last["status"] >= STATUS_PERIOD_S:
                    self.publish_status(); last["status"] = now
                if now - last["battery"] >= BATTERY_PERIOD_S:
                    self.publish_battery(); last["battery"] = now
                if self.active() and now - self.last_mission_pub >= MISSION_PERIOD_S:
                    m = self.mission
                    self.publish_mission(m.mission_id, "running", self.progress(), m.detail)
                if self.active() and now - last["det"] >= DETECTION_PERIOD_S:
                    self.publish_detection(); last["det"] = now
            prev = now
            stop_event.wait(TICK_S)


def parse_home(text: str | None) -> tuple[float, float] | None:
    if not text:
        return None
    x, y = (float(v) for v in text.split(","))
    return x, y


def main() -> None:
    parser = argparse.ArgumentParser(description="IKA standalone Fake Rover (MQTT)")
    parser.add_argument("--home", help="configured home in local_map metres, e.g. 0,0")
    parser.add_argument("--battery", type=float, default=100.0, help="start battery %%")
    parser.add_argument("--host", help="override MQTT_HOST from .env")
    parser.add_argument("-v", "--verbose", action="store_true", help="log every publish")
    args = parser.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")

    repo_root = find_repo_root()
    env = load_env(repo_root)
    rover_id = env.get("ROVER_ID")
    mode = env.get("ROVER_MODE")
    if not rover_id:
        raise SystemExit("ROVER_ID is missing in .env")
    if mode != "fake":
        raise SystemExit(f"ROVER_MODE must be 'fake' for the Fake Rover (got {mode!r})")

    contract = Contract(repo_root, rover_id)
    rover = FakeRover(contract, rover_id, mode, parse_home(args.home), args.battery)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"fake-rover-{rover_id}")
    if env.get("MQTT_USERNAME"):
        client.username_pw_set(env["MQTT_USERNAME"], env.get("MQTT_PASSWORD") or None)
    rover.client = client

    command_keys = ("command_navigate", "command_stop", "command_return_home")
    stop_event = threading.Event()

    def on_connect(c, _u, _flags, reason_code, _props):
        if reason_code.is_failure:
            log.error("MQTT connect failed: %s", reason_code)
            return
        log.info("connected as rover %s, listening for commands", rover_id)
        for key in command_keys:
            c.subscribe(contract[key].path, qos=contract[key].qos)
        with rover.lock:
            rover.publish_status()
            rover.publish_battery()

    def on_disconnect(_c, _u, _flags, reason_code, _props):
        if not stop_event.is_set():
            log.warning("MQTT disconnected (%s), reconnecting...", reason_code)

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = rover.on_message

    host = args.host or env.get("MQTT_HOST") or "127.0.0.1"
    port = int(env.get("MQTT_PORT") or 1883)
    log.info("connecting to %s:%s (home=%s)", host, port, args.home or "not configured")
    client.connect_async(host, port, keepalive=30)
    client.loop_start()

    signal.signal(signal.SIGINT, lambda *_: stop_event.set())
    signal.signal(signal.SIGTERM, lambda *_: stop_event.set())
    try:
        rover.run(stop_event)
    finally:
        client.loop_stop()
        client.disconnect()
        log.info("fake rover stopped")


if __name__ == "__main__":
    main()
