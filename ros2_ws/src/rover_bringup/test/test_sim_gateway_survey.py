"""MVP R9 headless end-to-end survey over MQTT (EXP_GATEWAY_001).

sim.launch.py navigation:=true plus the ROS-side Gateway (rover_gateway
telemetry.launch.py). A plain MQTT client plays the Ground Station: it sends
command/survey_area for the EXP_HAZARD_001 polygon around the inert virtual
target inert_01 and records every rover topic. The survey, the anomaly baseline
(stand-in for the AI node B4), the keep-out reaction and the replanning run
exactly as in test_sim_hazard; this test checks what reaches the broker.

Needs an MQTT broker at MQTT_HOST:MQTT_PORT (default 127.0.0.1:1883), e.g.
`docker run --rm -d --network container:<sim container> eclipse-mosquitto:2.0.18
mosquitto -c /mosquitto-no-auth.conf` (the broker then exists only inside the sim
container's network namespace). Thresholds are fixed here before the run. The test
may read the synthetic target ground truth (test code). Simulation evidence only:
no detection-performance, safety or clearance claim.
"""

import importlib.util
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

POLYGON = [(1.0, 0.0), (4.5, 0.0), (4.5, 2.8), (1.0, 2.8)]  # EXP_HAZARD_001
TARGET_ID = "inert_01"
MAX_ANOMALY_ERROR_M = 0.35          # same as EXP_HAZARD_001
MIN_ANOMALY_PERIOD_S = 0.9          # Gateway sends at most once a second (1 s timer, receive jitter)
SURVEY_WALL_TIMEOUT_S = 2400.0
ZONE_BLOCKED_REASON = "reachable only through a suspected-hazard keep-out zone, not entered"
FORBIDDEN = r"(?i)\b(safe|clear|cleared|mine-free)\b"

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
    """MQTT side of the test: records every rover topic with receive time and retain flag."""

    def __init__(self, contract, client_id):
        self.contract = contract
        self.by_path = {t.path: t for t in contract.topics.values()}
        self.lock = threading.Lock()
        self.messages = []  # (wall time, key, retain, payload dict or None, schema errors)
        self.connected = threading.Event()
        self.client = make_client(client_id)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    def start(self):
        self.client.connect(MQTT_HOST, MQTT_PORT, keepalive=30)
        self.client.loop_start()
        return self.connected.wait(10.0)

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
        except ValueError as exc:
            payload, errors = None, [f"not JSON: {exc}"]
        with self.lock:
            self.messages.append((time.monotonic(), key, bool(msg.retain), payload, errors))

    def of(self, key, mission_id=None):
        with self.lock:
            items = [m for m in self.messages if m[1] == key]
        if mission_id is not None:
            items = [m for m in items if (m[3] or {}).get("data", {}).get("mission_id") == mission_id]
        return items

    def send(self, key, data, message=None):
        message = message or envelope(ROVER_ID, data)
        topic = self.contract[key]
        self.client.publish(topic.path, json.dumps(message), qos=topic.qos, retain=False).wait_for_publish()
        return message


class TestGatewaySurvey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert broker_reachable(), f"no MQTT broker at {MQTT_HOST}:{MQTT_PORT} (see the module docstring)"
        rclpy.init()
        cls.node = node = rclpy.create_node("r9_gateway_probe")
        cls.truth = None
        cls.target = target_xy()
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", lambda m: setattr(cls, "truth", m), 10)
        contract_dir = Path(get_package_share_directory("rover_gateway")) / "contract"
        cls.contract = Contract(contract_dir, ROVER_ID)
        cls.gs = GroundStation(cls.contract, f"r9-test-gs-{uuid.uuid4().hex[:6]}")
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
        cls.gs.stop()
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def spin_until(cls, predicate, wall_timeout):
        deadline = time.monotonic() + wall_timeout
        while time.monotonic() < deadline and not predicate():
            rclpy.spin_once(cls.node, timeout_sec=0.05)
        return bool(predicate())

    def mission_states(self, mission):
        return [m[3]["data"]["state"] for m in self.gs.of("mission_status", mission)]

    def test_survey_over_mqtt_reports_suspected_anomalies_and_the_rule_7_outcome(self):
        mission = "r9-mqtt-survey"
        data = {"mission_id": mission, "coordinate_system": "local_map", "frame_id": "map",
                "policy_version": "survey-policy-v0.1",
                "boundary": [{"x_m": x, "y_m": y} for x, y in POLYGON]}
        command = self.gs.send("command_survey_area", data)
        self.assertTrue(self.spin_until(lambda: "running" in self.mission_states(mission), 120),
                        f"mission never running: {self.mission_states(mission)}")
        self.gs.send("command_survey_area", data, message=command)  # the same message_id again: never run twice
        terminal = ("completed", "failed", "cancelled")
        done = self.spin_until(lambda: any(s in terminal for s in self.mission_states(mission)),
                               SURVEY_WALL_TIMEOUT_S)
        self.spin_until(lambda: False, 5.0)  # last retained state and anomalies flushed
        states = self.mission_states(mission)
        print(f"EXP_GATEWAY_001: mission states {states}", flush=True)
        self.assertTrue(done, "survey did not finish")

        # 1. Every message on every rover topic is valid against the shared contract.
        with self.gs.lock:
            invalid = [(m[1], m[4]) for m in self.gs.messages if m[4]]
            counts = {}
            for m in self.gs.messages:
                counts[m[1]] = counts.get(m[1], 0) + 1
        print(f"EXP_GATEWAY_001: messages per topic {dict(sorted(counts.items()))}, invalid {len(invalid)}",
              flush=True)
        self.assertEqual(invalid, [])

        # 2. Mission lifecycle: accepted once (the duplicate message_id did not run), then
        #    running, then completed (a rule-7 partial survey still finishes the mission).
        self.assertEqual(states.count("accepted"), 1, states)
        self.assertEqual(states[-1], "completed", states)
        self.assertLess(states.index("accepted"), states.index("running"))

        # 3. Survey status: final phase completed, or partial only for rule 7 ground.
        surveys = self.gs.of("mission_survey_status", mission)
        self.assertTrue(surveys)
        final = surveys[-1][3]["data"]
        print(f"EXP_GATEWAY_001: survey phase {final['phase']} code {final.get('completion_code')}; "
              f"detail '{final.get('detail', '')}'", flush=True)
        self.assertIn(final["phase"], ("completed", "partial"))
        if final["phase"] == "partial":
            self.assertIn(ZONE_BLOCKED_REASON, final.get("detail", ""))
        for m in surveys:
            text = m[3]["data"].get("detail", "").replace("not a safety certification", "")
            self.assertNotRegex(text, FORBIDDEN)

        # 4. Ground anomalies: suspected only, the mission's id, near the target, stable ids,
        #    at most once a second.
        anomalies = self.gs.of("perception_ground_anomalies", mission)
        self.assertTrue(anomalies, "no perception/ground_anomalies message")
        first_ids = {a["anomaly_id"] for a in anomalies[0][3]["data"]["anomalies"]}
        last = anomalies[-1][3]["data"]["anomalies"]
        tx, ty = self.target
        errors = [math.hypot(a["position"]["x_m"] - tx, a["position"]["y_m"] - ty) for a in last]
        gaps = [b[0] - a[0] for a, b in zip(anomalies, anomalies[1:])]
        print(f"EXP_GATEWAY_001: ground_anomalies messages {len(anomalies)}, last ids "
              f"{[a['anomaly_id'] for a in last]}, nearest error {min(errors):.2f} m, "
              f"min gap {min(gaps) if gaps else float('nan'):.2f} s", flush=True)
        for m in anomalies:
            for a in m[3]["data"]["anomalies"]:
                self.assertEqual(a["classification"], "suspected_hazard")
                self.assertLess(a["confidence"], 1.0)
                self.assertGreaterEqual(a["observation_count"], 1)
        self.assertLessEqual(min(errors), MAX_ANOMALY_ERROR_M)
        self.assertTrue(first_ids <= {a["anomaly_id"] for a in last}, "an anomaly id disappeared")
        self.assertTrue(all(g >= MIN_ANOMALY_PERIOD_S for g in gaps), gaps)

        # 5. Route and autonomy flag reached the Ground Station.
        self.assertTrue(self.gs.of("navigation_survey_route", mission), "no navigation/survey_route")
        operating = {m[3]["data"].get("operating_state") for m in self.gs.of("telemetry_status") if m[3]}
        self.assertIn("autonomous", operating)

        # 6. Retained state as a newly connecting Ground Station sees it: survey status and
        #    mission status retained for this mission; anomalies never retained.
        late = GroundStation(self.contract, f"r9-test-late-{uuid.uuid4().hex[:6]}")
        self.assertTrue(late.start())
        time.sleep(3.0)
        late.stop()
        retained = {m[1] for m in late.messages if m[2]}
        print(f"EXP_GATEWAY_001: retained for a late subscriber {sorted(retained)}", flush=True)
        self.assertIn("mission_survey_status", retained)
        self.assertIn("mission_status", retained)
        self.assertNotIn("perception_ground_anomalies", retained)
        self.assertEqual([m for m in late.messages if m[4]], [])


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
