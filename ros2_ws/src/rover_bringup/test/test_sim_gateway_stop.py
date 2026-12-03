"""MVP R12 operator stop over MQTT during a survey (EXP_GATEWAY_003).

Headless sim with Nav2 and the ROS-side Gateway; an MQTT client plays the Ground
Station. It sends command/survey_area for the EXP_SURVEY_001 polygon (4 x 3 m,
no obstacles), and once a quarter of the reachable area is scanned it sends
command/stop. The test checks that the rover halts and stays still, that the
mission and survey end `cancelled` with honest partial area accounting, that
nothing survey-related is sent afterwards and that the map archive records the
cancelled outcome.

Needs an MQTT broker at MQTT_HOST:MQTT_PORT (default 127.0.0.1:1883) like
EXP_GATEWAY_001. Thresholds are fixed here before the run. Simulation evidence
only: no safety or clearance claim.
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
from rover_survey import map_archive
from std_srvs.srv import Trigger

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

POLYGON = [(1.0, -3.0), (5.0, -3.0), (5.0, 0.0), (1.0, 0.0)]  # EXP_SURVEY_001
STOP_AT_PROGRESS = 25.0             # percent of the reachable area scanned when the operator stops
CANCEL_LIMIT_S = 10.0               # stop -> mission_status cancelled (wall)
HALT_LIMIT_S = 15.0                 # stop -> rover below HALT_SPEED (wall; ~5 s sim at RTF 0.35)
HALT_SPEED = 0.05                   # m per sim second, ground truth over a 2 s wall window
STILL_WINDOW_S = 30.0               # wall seconds after the halt that are watched
STILL_MAX_DISPLACEMENT = 0.10       # m, ground truth, over STILL_WINDOW_S
AUTONOMOUS_CLEARED_S = 10.0         # stop -> telemetry/status no longer `autonomous`
FORBIDDEN = r"(?i)\b(safe|clear|cleared|mine-free)\b"

TEARDOWN_ABORTS = ("feedback publisher is invalid", "failed to publish message: failed to publish data")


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
        self.messages = []  # (monotonic time, key, retain, payload dict or None, schema errors)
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

    def of(self, key, mission_id=None, since=None):
        with self.lock:
            items = [m for m in self.messages if m[1] == key and (since is None or m[0] >= since)]
        if mission_id is not None:
            items = [m for m in items if (m[3] or {}).get("data", {}).get("mission_id") == mission_id]
        return items

    def send(self, key, data):
        message = envelope(ROVER_ID, data)
        topic = self.contract[key]
        self.client.publish(topic.path, json.dumps(message), qos=topic.qos, retain=False).wait_for_publish()
        return message


class TestGatewayStop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert broker_reachable(), f"no MQTT broker at {MQTT_HOST}:{MQTT_PORT} (see the module docstring)"
        rclpy.init()
        cls.node = node = rclpy.create_node("r12_stop_probe")
        cls.track = []  # (monotonic wall time, sim time s, x, y) ground truth
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 10)
        cls.contract = Contract(Path(get_package_share_directory("rover_gateway")) / "contract", ROVER_ID)
        cls.gs = GroundStation(cls.contract, f"r12-stop-gs-{uuid.uuid4().hex[:6]}")
        assert cls.gs.start(), "test client could not connect to the broker"
        survey = ActionClient(node, SurveyArea, "survey_area")
        assert cls.spin_until(lambda: cls.track, 240), "simulation did not start"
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
        cls.started_wall = time.time()

    @classmethod
    def on_truth(cls, msg):
        p, stamp = msg.pose.pose.position, msg.header.stamp
        cls.track.append((time.monotonic(), stamp.sec + stamp.nanosec * 1e-9, p.x, p.y))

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

    def speed_at(self, t, window=2.0):
        """Ground-truth planar speed (m per sim second) over the wall window [t - window, t]."""
        pts = [p for p in self.track if t - window <= p[0] <= t]
        if len(pts) < 2 or pts[-1][1] - pts[0][1] <= 0.0:
            return float("inf")
        (_, s0, x0, y0), (_, s1, x1, y1) = pts[0], pts[-1]
        return math.hypot(x1 - x0, y1 - y0) / (s1 - s0)

    def progress(self, mission):
        items = self.gs.of("mission_survey_status", mission)
        return items[-1][3]["data"]["progress_percent"] if items else 0.0

    def test_operator_stop_halts_the_survey_and_reports_it_cancelled(self):
        mission = "r12-mqtt-stop"
        data = {"mission_id": mission, "coordinate_system": "local_map", "frame_id": "map",
                "policy_version": "survey-policy-v0.1",
                "boundary": [{"x_m": x, "y_m": y} for x, y in POLYGON]}
        self.gs.send("command_survey_area", data)
        # Stop while the rover drives (not during an in-place turn), so the halt is exercised.
        self.assertTrue(self.spin_until(lambda: self.progress(mission) >= STOP_AT_PROGRESS
                                        and self.speed_at(time.monotonic()) > 2 * HALT_SPEED, 1200),
                        f"survey never reached {STOP_AT_PROGRESS} % while driving")
        moving = self.speed_at(time.monotonic())
        self.gs.send("command_stop", {"mission_id": mission, "reason": "operator_request"})
        stopped_at = time.monotonic()

        # 2. Mission cancelled quickly.
        cancelled = self.spin_until(
            lambda: any(m[3]["data"]["state"] == "cancelled" for m in self.gs.of("mission_status", mission)),
            CANCEL_LIMIT_S + 20.0)
        self.assertTrue(cancelled, "mission never cancelled")
        cancel_delay = next(m[0] for m in self.gs.of("mission_status", mission)
                            if m[3]["data"]["state"] == "cancelled") - stopped_at

        # 3. The rover halts and stays still.
        halted = self.spin_until(lambda: self.speed_at(time.monotonic()) < HALT_SPEED, HALT_LIMIT_S + 30.0)
        halt_delay = time.monotonic() - stopped_at
        self.assertTrue(halted, "rover never halted")
        halt_pos = self.track[-1]
        self.spin_until(lambda: False, STILL_WINDOW_S)
        drift = max(math.hypot(x - halt_pos[2], y - halt_pos[3]) for t, _s, x, y in self.track if t >= halt_pos[0])
        autonomous_after = [m for m in self.gs.of("telemetry_status", since=stopped_at + AUTONOMOUS_CLEARED_S)
                            if m[3] and m[3]["data"].get("operating_state") == "autonomous"]
        print(f"EXP_GATEWAY_003: speed before stop {moving:.2f} m/s; cancelled after {cancel_delay:.1f} s, "
              f"halted (< {HALT_SPEED} m/s) after {halt_delay:.1f} s, drift over {STILL_WINDOW_S:.0f} s "
              f"{drift:.3f} m; autonomous after {AUTONOMOUS_CLEARED_S:.0f} s: {len(autonomous_after)}", flush=True)
        self.assertGreater(moving, HALT_SPEED, "rover was not moving when stopped (test did not exercise a halt)")
        self.assertLessEqual(cancel_delay, CANCEL_LIMIT_S)
        self.assertLessEqual(halt_delay, HALT_LIMIT_S)
        self.assertLessEqual(drift, STILL_MAX_DISPLACEMENT)
        self.assertEqual(autonomous_after, [])

        # 2/4. States and honest partial accounting.
        states = [m[3]["data"]["state"] for m in self.gs.of("mission_status", mission)]
        self.assertEqual(states.count("accepted"), 1, states)
        self.assertNotIn("completed", states)
        self.assertEqual(states[-1], "cancelled", states)
        final = self.gs.of("mission_survey_status", mission)[-1][3]["data"]
        areas = final["areas_m2"]
        print(f"EXP_GATEWAY_003: survey phase {final['phase']} progress {final['progress_percent']} areas {areas}; "
              f"detail '{final.get('detail', '')}'", flush=True)
        self.assertEqual(final["phase"], "cancelled")
        self.assertLess(final["progress_percent"], 100.0)
        self.assertLess(areas["valid_scanned"], areas["reachable"])
        for m in self.gs.of("mission_survey_status", mission):
            self.assertNotRegex(m[3]["data"].get("detail", "").replace("not a safety certification", ""), FORBIDDEN)

        # 6. Nothing new for the survey after the cancel (retained refreshes repeat the last route only).
        settle = stopped_at + cancel_delay + 3.0
        routes_after = {m[3]["data"]["route_revision"] for m in self.gs.of("navigation_survey_route", mission,
                                                                           since=settle)}
        routes_before = {m[3]["data"]["route_revision"] for m in self.gs.of("navigation_survey_route", mission)
                         if m[0] < settle}
        self.assertTrue(routes_after <= {max(routes_before)} if routes_before else not routes_after, routes_after)
        self.assertEqual(self.gs.of("perception_ground_anomalies", mission, since=settle), [])

        # 5. The map archive records the cancelled outcome.
        root = Path(os.path.expanduser("~")) / ".ros" / "ika_mission_maps"
        path = None
        deadline = time.monotonic() + 30.0
        while time.monotonic() < deadline:
            path = map_archive.latest_archive(root, mission)
            if path is not None and path.stat().st_mtime >= self.started_wall:
                break
            path = None
            self.spin_until(lambda: False, 1.0)
        self.assertIsNotNone(path, f"no map archive for {mission}")
        manifest, _grids, _points, _zones = map_archive.load_archive(path)
        print(f"EXP_GATEWAY_003: map archive {path}: outcome {manifest['outcome']}", flush=True)
        self.assertEqual(manifest["outcome"]["phase"], "cancelled")
        self.assertEqual(manifest["missing"], [])

        # 1. Every message is valid against the shared contract.
        with self.gs.lock:
            invalid = [(m[1], m[4]) for m in self.gs.messages if m[4]]
        self.assertEqual(invalid, [])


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
