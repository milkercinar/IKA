"""MVP R12 MQTT broker outage during a survey (EXP_GATEWAY_002).

Same set-up as test_sim_gateway_survey (EXP_GATEWAY_001): headless sim with Nav2,
the ROS-side Gateway and an MQTT client playing the Ground Station, survey of the
EXP_HAZARD_001 polygon. Once the survey runs and a suspected anomaly has reached
the broker, the test asks the harness to take the broker down for OUTAGE_S and
bring it back *without* its retained messages (mosquitto without persistence, as
after a broker restart). It then measures what a Ground Station sees.

Harness protocol (files inside the sim container): the test creates
OUTAGE_REQUEST; the harness stops the broker, waits OUTAGE_S, starts it again and
creates OUTAGE_DONE. Without the harness the test fails with an explicit message.
Example (host): `docker stop -t 1 <broker>; sleep 20; docker start <broker>`.

Needs an MQTT broker at MQTT_HOST:MQTT_PORT (default 127.0.0.1:1883) like
EXP_GATEWAY_001. Thresholds are fixed here before the run. Simulation evidence
only: no detection-performance, safety or clearance claim.
"""

import importlib.util
from datetime import datetime, timezone
import json
import math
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
from nav_msgs.msg import Odometry
import pytest
import rclpy
from rclpy.action import ActionClient
from rover_gateway.contract import Contract, envelope
from rover_gateway.telemetry_node import make_client
from rover_interfaces.action import SurveyArea
from std_srvs.srv import Trigger
import yaml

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
OUTAGE_REQUEST = Path(os.environ.get("IKA_BROKER_OUTAGE_REQUEST", "/tmp/ika_broker_outage.request"))
OUTAGE_DONE = Path(os.environ.get("IKA_BROKER_OUTAGE_DONE", "/tmp/ika_broker_outage.done"))

POLYGON = [(1.0, 0.0), (4.5, 0.0), (4.5, 2.8), (1.0, 2.8)]  # EXP_HAZARD_001
TARGET_ID = "inert_01"
SURVEY_WALL_TIMEOUT_S = 2400.0
OUTAGE_HARNESS_TIMEOUT_S = 120.0     # request -> broker back (OUTAGE_S 20 s + docker)
RESTORE_LIMIT_S = 10.0               # broker back -> retained mission state delivered (Gateway retry <= 5 s)
ANOMALY_LIMIT_S = 20.0               # broker back -> anomaly list delivered (retry <= 5 s + refresh 10 s)
STALE_LIMIT_S = 30.0                 # stale_after_seconds of the three retained mission topics (contract 1.1.0)
LATE_SUBSCRIBER_DELAY_S = 40.0       # after the mission ended: longer than STALE_LIMIT_S
ZONE_BLOCKED_REASON = "reachable only through a suspected-hazard keep-out zone, not entered"
RETAINED_KEYS = ("mission_status", "mission_survey_status", "navigation_survey_route")

TEARDOWN_ABORTS = ("feedback publisher is invalid", "failed to publish message: failed to publish data")


def target_xy():
    path = os.path.join(get_package_share_directory("rover_simulation"), "config", "synthetic_ground_targets.yaml")
    with open(path, encoding="utf-8") as f:
        targets = yaml.safe_load(f)["targets"]
    t = next(t for t in targets if t["id"] == TARGET_ID)
    return float(t["x"]), float(t["y"])


def broker_reachable():
    try:
        with socket.create_connection((MQTT_HOST, MQTT_PORT), timeout=2.0):
            return True
    except OSError:
        return False


def age_s(payload):
    stamp = datetime.fromisoformat(payload["timestamp"].replace("Z", "+00:00"))
    return (datetime.now(timezone.utc) - stamp).total_seconds()


@pytest.mark.launch_test
def generate_test_description():
    share = get_package_share_directory
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(share("rover_bringup"), "launch", "sim.launch.py")),
        launch_arguments={"headless": "true", "navigation": "true"}.items(),
    )
    gateway = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(share("rover_gateway"), "launch", "telemetry.launch.py")),
        launch_arguments={"home_xy": "0,0"}.items(),
    )
    return launch.LaunchDescription([sim, gateway, launch_testing.actions.ReadyToTest()])


class GroundStation:
    """MQTT side of the test: records every rover topic with receive time, retain flag and age."""

    def __init__(self, contract, client_id):
        self.contract = contract
        self.by_path = {t.path: t for t in contract.topics.values()}
        self.lock = threading.Lock()
        self.messages = []  # (monotonic time, key, retain, payload dict or None, schema errors, age s)
        self.connected = threading.Event()
        self.client = make_client(client_id)
        self.client.reconnect_delay_set(min_delay=1, max_delay=2)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    def start(self, timeout=10.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                self.client.connect(MQTT_HOST, MQTT_PORT, keepalive=30)
                break
            except OSError:
                time.sleep(0.2)
        else:
            return False
        self.client.loop_start()
        return self.connected.wait(max(deadline - time.monotonic(), 1.0))

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()

    def on_connect(self, client, _userdata, _flags, rc, *_):
        if rc == 0:
            client.subscribe(f"rover/{ROVER_ID}/#", qos=1)
            self.connected.set()

    def on_message(self, _client, _userdata, msg):
        topic = self.by_path.get(msg.topic)
        key = topic.key if topic else msg.topic
        try:
            payload = json.loads(msg.payload)
            errors = Contract.errors(topic, payload) if topic else ["unregistered topic"]
            age = age_s(payload) if not errors else None
        except ValueError as exc:
            payload, errors, age = None, [f"not JSON: {exc}"], None
        with self.lock:
            self.messages.append((time.monotonic(), key, bool(msg.retain), payload, errors, age))

    def of(self, key, mission_id=None, since=None):
        with self.lock:
            items = [m for m in self.messages if m[1] == key and (since is None or m[0] >= since)]
        if mission_id is not None:
            items = [m for m in items if (m[3] or {}).get("data", {}).get("mission_id") == mission_id]
        return items

    def invalid(self):
        with self.lock:
            return [(m[1], m[4]) for m in self.messages if m[4]]

    def send(self, key, data):
        message = envelope(ROVER_ID, data)
        topic = self.contract[key]
        self.client.publish(topic.path, json.dumps(message), qos=topic.qos, retain=False).wait_for_publish()
        return message


class TestGatewayReconnect(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for marker in (OUTAGE_REQUEST, OUTAGE_DONE):
            marker.unlink(missing_ok=True)
        assert broker_reachable(), f"no MQTT broker at {MQTT_HOST}:{MQTT_PORT} (see the module docstring)"
        rclpy.init()
        cls.node = node = rclpy.create_node("r12_gateway_probe")
        cls.truth = None
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", lambda m: setattr(cls, "truth", m), 10)
        cls.contract = Contract(Path(get_package_share_directory("rover_gateway")) / "contract", ROVER_ID)
        cls.gs = GroundStation(cls.contract, f"r12-test-gs-{uuid.uuid4().hex[:6]}")
        cls.clients = [cls.gs]
        assert cls.gs.start(), "test client could not connect to the broker"
        survey = ActionClient(node, SurveyArea, "survey_area")
        assert cls.spin_until(lambda: cls.truth is not None, 240), "simulation did not start"
        assert survey.wait_for_server(timeout_sec=240), "no survey_area server"
        active = node.create_client(Trigger, "/lifecycle_manager_navigation/is_active")
        deadline = time.monotonic() + 300
        while time.monotonic() < deadline:
            if active.wait_for_service(timeout_sec=1.0):
                future = active.call_async(Trigger.Request())
                if cls.spin_until(future.done, 5) and future.result().success:
                    break
            cls.spin_until(lambda: False, 2.0)
        else:
            raise AssertionError("Nav2 never became active")
        assert cls.spin_until(lambda: cls.gs.of("telemetry_status"), 60), "Gateway publishes no telemetry/status"

    @classmethod
    def tearDownClass(cls):
        for client in cls.clients:
            client.stop()
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def spin_until(cls, predicate, wall_timeout):
        deadline = time.monotonic() + wall_timeout
        while time.monotonic() < deadline and not predicate():
            rclpy.spin_once(cls.node, timeout_sec=0.05)
        return bool(predicate())

    def new_client(self, name):
        client = GroundStation(self.contract, f"r12-test-{name}-{uuid.uuid4().hex[:6]}")
        self.clients.append(client)
        self.assertTrue(client.start(15.0), f"{name} client could not connect")
        return client

    def test_broker_outage_during_a_survey_is_recovered_without_operator_action(self):
        mission = "r12-mqtt-outage"
        data = {"mission_id": mission, "coordinate_system": "local_map", "frame_id": "map",
                "policy_version": "survey-policy-v0.1",
                "boundary": [{"x_m": x, "y_m": y} for x, y in POLYGON]}
        self.gs.send("command_survey_area", data)
        self.assertTrue(self.spin_until(lambda: self.gs.of("perception_ground_anomalies", mission), 1500),
                        "no suspected anomaly reached the broker before the outage")
        states = [m[3]["data"]["state"] for m in self.gs.of("mission_status", mission)]
        self.assertEqual(states[-1], "running", states)
        ids_before = {a["anomaly_id"] for a in self.gs.of("perception_ground_anomalies", mission)[-1][3]["data"]
                      ["anomalies"]}

        # Broker down for OUTAGE_S, back without retained messages.
        OUTAGE_REQUEST.touch()
        requested = time.monotonic()
        self.assertTrue(self.spin_until(OUTAGE_DONE.exists, OUTAGE_HARNESS_TIMEOUT_S),
                        f"no broker outage harness: {OUTAGE_DONE} never appeared (see the module docstring)")
        back = time.monotonic()
        # A Ground Station connecting right after the restart: the broker has nothing retained
        # yet; the Gateway must deliver mission, survey status, route and anomalies by itself.
        fresh = self.new_client("fresh")
        restored = self.spin_until(
            lambda: all(fresh.of(k, mission) for k in (*RETAINED_KEYS, "perception_ground_anomalies")),
            ANOMALY_LIMIT_S + 5.0)
        got = {k: fresh.of(k, mission) for k in (*RETAINED_KEYS, "perception_ground_anomalies")}
        first = {k: (v[0][0] - back if v else None) for k, v in got.items()}
        print(f"EXP_GATEWAY_002: outage {back - requested:.1f} s wall; first message after the broker came "
              f"back (s): {({k: (None if t is None else round(t, 1)) for k, t in first.items()})}", flush=True)
        self.assertTrue(restored, f"not restored: {[k for k, v in got.items() if not v]}")
        # 3. Restored within the limits; the mission still running and the same anomaly ids.
        for key in RETAINED_KEYS:
            self.assertLessEqual(first[key], RESTORE_LIMIT_S, key)
        self.assertLessEqual(first["perception_ground_anomalies"], ANOMALY_LIMIT_S)
        self.assertEqual(got["mission_status"][0][3]["data"]["state"], "running")
        ids_after = {a["anomaly_id"] for a in got["perception_ground_anomalies"][0][3]["data"]["anomalies"]}
        self.assertTrue(ids_before <= ids_after, (ids_before, ids_after))

        # 4. A Ground Station connecting later finds the retained state, fresh by the contract rule.
        self.spin_until(lambda: False, 10.0)
        later = self.new_client("later")
        self.spin_until(lambda: all(later.of(k, mission) for k in RETAINED_KEYS), 5.0)
        for key in RETAINED_KEYS:
            items = later.of(key, mission)
            self.assertTrue(items and items[0][2], f"{key} not retained after the restart")
            self.assertLessEqual(items[0][5], STALE_LIMIT_S, f"{key} retained but stale ({items[0][5]:.1f} s)")
        later.stop()

        # 2. The mission finishes; the command never ran twice.
        terminal = ("completed", "failed", "cancelled")
        done = self.spin_until(
            lambda: any(m[3]["data"]["state"] in terminal for m in fresh.of("mission_status", mission)),
            SURVEY_WALL_TIMEOUT_S)
        self.assertTrue(done, "survey did not finish")
        ended = time.monotonic()
        all_states = [m[3]["data"]["state"] for c in self.clients for m in c.of("mission_status", mission)]
        print(f"EXP_GATEWAY_002: accepted {all_states.count('accepted')}, last state "
              f"{[m[3]['data']['state'] for m in fresh.of('mission_status', mission)][-1]}", flush=True)
        self.assertEqual(all_states.count("accepted"), 1)
        self.assertEqual(fresh.of("mission_status", mission)[-1][3]["data"]["state"], "completed")
        final = fresh.of("mission_survey_status", mission)[-1][3]["data"]
        print(f"EXP_GATEWAY_002: survey phase {final['phase']} code {final.get('completion_code')}; "
              f"detail '{final.get('detail', '')}'", flush=True)
        self.assertIn(final["phase"], ("completed", "partial"))
        if final["phase"] == "partial":
            self.assertIn(ZONE_BLOCKED_REASON, final.get("detail", ""))

        # 5. Long after the end, the result is still readable and fresh (retained refresh).
        self.spin_until(lambda: time.monotonic() - ended >= LATE_SUBSCRIBER_DELAY_S, LATE_SUBSCRIBER_DELAY_S + 5)
        late = self.new_client("late")
        self.spin_until(lambda: all(late.of(k, mission) for k in RETAINED_KEYS), 5.0)
        ages = {k: (round(late.of(k, mission)[0][5], 1) if late.of(k, mission) else None) for k in RETAINED_KEYS}
        print(f"EXP_GATEWAY_002: {LATE_SUBSCRIBER_DELAY_S:.0f} s after the end, retained ages (s) {ages}", flush=True)
        for key in RETAINED_KEYS:
            items = late.of(key, mission)
            self.assertTrue(items and items[0][2], f"{key} not retained after the end")
            self.assertLessEqual(items[0][5], STALE_LIMIT_S, f"{key} stale after the end")
        self.assertEqual(late.of("mission_status", mission)[0][3]["data"]["state"], "completed")
        self.assertEqual(late.of("perception_ground_anomalies"), [])  # never retained

        # 1. Every message any client received is valid against the shared contract.
        invalid = [i for c in self.clients for i in c.invalid()]
        counts = {}
        for c in self.clients:
            for m in c.messages:
                counts[m[1]] = counts.get(m[1], 0) + 1
        print(f"EXP_GATEWAY_002: messages per topic {dict(sorted(counts.items()))}, invalid {len(invalid)}",
              flush=True)
        self.assertEqual(invalid, [])
        tx, ty = target_xy()
        last = fresh.of("perception_ground_anomalies", mission)[-1][3]["data"]["anomalies"]
        print(f"EXP_GATEWAY_002: nearest anomaly error "
              f"{min(math.hypot(a['position']['x_m'] - tx, a['position']['y_m'] - ty) for a in last):.2f} m",
              flush=True)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        # Same teardown tolerances as test_sim_hazard.
        for info in proc_info:
            if info.process_name.startswith("collision_monitor") and info.returncode == -11:
                continue
            if info.process_name.startswith(("behavior_server", "bt_navigator")) and info.returncode == -6:
                text = "".join(o.text.decode(errors="replace") for o in proc_output
                               if o.process_name == info.process_name)
                if "signal_handler(SIGINT" in text and any(sig in text for sig in TEARDOWN_ABORTS):
                    continue
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
