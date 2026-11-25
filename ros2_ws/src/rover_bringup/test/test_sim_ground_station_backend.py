"""Ground Station backend over the Gazebo Gateway, headless (EXP_GCS_001/002, MVP R12).

The simulation test plan's chain without the browser:
  HTTP (as the UI) -> Ground Station backend -> MQTT -> Gateway -> ROS 2/Gazebo
  -> telemetry/events -> backend snapshot and event log.
sim.launch.py navigation:=true, the ROS-side Gateway (rover_gateway
telemetry.launch.py) and Zeynep's unmodified FastAPI backend
(ground_station/backend, started from this repository's source) run together. The
test only uses the backend's HTTP routes: POST a survey, poll /api/rover,
/api/missions and /api/events, POST stop (EXP_GCS_001); POST navigate and
return_home, plus two requests the backend itself refuses (EXP_GCS_002).

Needs, besides the broker of test_sim_gateway_survey.py (MQTT_HOST:MQTT_PORT):
- the backend's Python dependencies (fastapi, uvicorn, paho-mqtt >= 2.1,
  jsonschema >= 4.18, ...; ground_station/backend/uv.lock). The sim image has no
  network, so they come from a directory given in GS_BACKEND_SITE (e.g. the
  site-packages of a `uv sync --locked` environment copied into the container).
- the repository tree (found upwards from this file), because the backend reads
  compatibility/mqtt_contract.yaml and interfaces/schemas at start.
It is not registered in CMake (the image lacks the backend dependencies); run it
by name: `bash scripts/run_sim_acceptance.sh test_sim_ground_station_backend`.

Thresholds are fixed here before the run. The test may read the synthetic target
ground truth (test code). Simulation evidence only: no detection-performance,
safety or clearance claim.
"""

import importlib.util
import json
import math
import os
from pathlib import Path
import re
import socket
import time
import unittest
import urllib.error
import urllib.request
import uuid

from ament_index_python.packages import get_package_share_directory
import launch
from launch.actions import ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from nav_msgs.msg import Odometry
import pytest
import rclpy
from rclpy.action import ActionClient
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


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def repo_root() -> Path:
    for candidate in Path(__file__).resolve().parents:
        if (candidate / "compatibility" / "mqtt_contract.yaml").is_file() and \
                (candidate / "ground_station" / "backend" / "src" / "gs_backend").is_dir():
            return candidate
    raise RuntimeError("repository tree with ground_station/backend not found above this test")


HTTP_PORT = free_port()
BASE = f"http://127.0.0.1:{HTTP_PORT}"

HAZARD_POLYGON = [(1.0, 0.0), (4.5, 0.0), (4.5, 2.8), (1.0, 2.8)]  # EXP_HAZARD_001 / EXP_GATEWAY_001
STOP_POLYGON = [(1.0, -3.0), (5.0, -3.0), (5.0, 0.0), (1.0, 0.0)]  # EXP_SURVEY_001
TARGET_ID = "inert_01"
MAX_ANOMALY_ERROR_M = 0.35            # same as EXP_HAZARD_001 / EXP_GATEWAY_001
RUNNING_WALL_TIMEOUT_S = 120.0
SURVEY_WALL_TIMEOUT_S = 2400.0
MAX_POSE_AGE_S = 3.0                  # backend snapshot: newest local_map pose while the mission runs
STOP_CANCELLED_WALL_S = 15.0          # POST stop -> mission `cancelled` in /api/missions
STOP_HALT_WALL_S = 15.0               # POST stop -> ground-truth speed < 0.05 m/s
HALT_SPEED_MPS = 0.05
MAX_DRIFT_AFTER_HALT_M = 0.05         # over 10 s wall after the halt
ZONE_BLOCKED_REASON = "reachable only through a suspected-hazard keep-out zone, not entered"
# The backend's own hazard event says "güvenli demek değil, aday" (not safe, a candidate);
# that exact negation is removed before the check.
FORBIDDEN = re.compile(r"(?i)\b(safe|clear|cleared|mine-free|güvenli|temiz|mayınsız)\b")
BACKEND_NEGATION = "güvenli demek değil"
HARD_REJECTIONS = ("invalid_json", "schema_invalid", "rover_id_mismatch")
# EXP_GCS_002 (navigate / return home through the backend)
NAV_TARGET = (2.0, -1.5)              # open ground inside the EXP_SURVEY_001 polygon, away from inert_01
HOME = (0.0, 0.0)                     # Gateway home_xy in this launch
NAV_WALL_TIMEOUT_S = 300.0
MAX_ARRIVAL_ERROR_M = 0.45            # Nav2 xy_goal_tolerance 0.3 m + map/world frame offset (EXP_SURVEY_006)

TEARDOWN_ABORTS = ("feedback publisher is invalid", "failed to publish message: failed to publish data")


def target_xy():
    path = os.path.join(get_package_share_directory("rover_simulation"), "config", "synthetic_ground_targets.yaml")
    with open(path, encoding="utf-8") as f:
        targets = yaml.safe_load(f)["targets"]
    t = next(t for t in targets if t["id"] == TARGET_ID)
    return float(t["x"]), float(t["y"])


def http(method: str, path: str, body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(BASE + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5.0) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"null")


def iso_age_s(stamp: str, now: str) -> float:
    from datetime import datetime
    parse = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))  # noqa: E731
    return (parse(now) - parse(stamp)).total_seconds()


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
    backend_src = repo_root() / "ground_station" / "backend" / "src"
    site = os.environ.get("GS_BACKEND_SITE", "")
    backend = ExecuteProcess(
        cmd=["python3", "-c", "from gs_backend.main import run; run()"],
        name="gs_backend",
        output="screen",
        additional_env={
            "PYTHONPATH": os.pathsep.join(p for p in (site, str(backend_src)) if p),
            "ROVER_ID": ROVER_ID,
            "MQTT_HOST": MQTT_HOST,
            "MQTT_PORT": str(MQTT_PORT),
            # Environment wins over a local .env: the test broker takes no credentials.
            "MQTT_USERNAME": "",
            "MQTT_PASSWORD": "",
            "GS_HTTP_HOST": "127.0.0.1",
            "GS_HTTP_PORT": str(HTTP_PORT),
            "GS_EVENT_LOG": "off",
        },
    )
    return launch.LaunchDescription([sim, gateway, backend, launch_testing.actions.ReadyToTest()])


class TestGroundStationBackend(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = node = rclpy.create_node("r12_gcs_probe")
        cls.truth = None
        cls.target = target_xy()
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", lambda m: setattr(cls, "truth", m), 10)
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

        def backend_sees_rover():
            try:
                code, health = http("GET", "/api/health")
                if code != 200 or not health.get("broker_connected"):
                    return False
                _, snap = http("GET", "/api/rover")
                return "local_map" in snap["pose"] and "telemetry_status" in snap["topics"]
            except (OSError, ValueError, KeyError):
                return False
        assert cls.spin_until(backend_sees_rover, 120), (
            f"backend at {BASE} not up or not hearing the rover (GS_BACKEND_SITE, broker; module docstring)")

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def spin_until(cls, predicate, wall_timeout):
        deadline = time.monotonic() + wall_timeout
        while time.monotonic() < deadline and not predicate():
            rclpy.spin_once(cls.node, timeout_sec=0.05)
        return bool(predicate())

    def speed(self):
        v = self.truth.twist.twist.linear
        return math.hypot(v.x, v.y)

    def position(self):
        p = self.truth.pose.pose.position
        return p.x, p.y

    @staticmethod
    def mission(mission_id):
        _, missions = http("GET", "/api/missions")
        return next((m for m in missions if m["mission_id"] == mission_id), {})

    @staticmethod
    def latest(snapshot, key, mission_id):
        entry = snapshot["topics"].get(key)
        if entry and entry["message"]["data"].get("mission_id") == mission_id:
            return entry["message"]["data"]
        return None

    def post_survey(self, polygon):
        code, reply = http("POST", "/api/missions/survey",
                           {"boundary": [{"x_m": x, "y_m": y} for x, y in polygon]})
        self.assertEqual(code, 202, reply)
        mission_id = reply["mission_id"]
        self.assertTrue(self.spin_until(lambda: self.mission(mission_id).get("state") == "running",
                                        RUNNING_WALL_TIMEOUT_S),
                        f"mission never running: {self.mission(mission_id)}")
        return mission_id

    def test_1_survey_through_the_backend(self):
        mission_id = self.post_survey(HAZARD_POLYGON)
        states, max_pose_age, status_stale, broker_down = [], 0.0, 0, 0
        last_anomalies, last_survey = None, None
        started = time.monotonic()
        terminal = ("completed", "failed", "cancelled")
        while time.monotonic() - started < SURVEY_WALL_TIMEOUT_S:
            self.spin_until(lambda: False, 1.0)
            _, snap = http("GET", "/api/rover")
            state = self.mission(mission_id).get("state")
            if not states or states[-1] != state:
                states.append(state)
            if state in terminal:
                break
            broker_down += not snap["broker_connected"]
            status_stale += bool(snap["topics"].get("telemetry_status", {}).get("stale", True))
            pose = snap["pose"].get("local_map")
            max_pose_age = max(max_pose_age, iso_age_s(pose["received_at"], snap["generated_at"]) if pose else 1e9)
            last_anomalies = self.latest(snap, "perception_ground_anomalies", mission_id) or last_anomalies
            last_survey = self.latest(snap, "mission_survey_status", mission_id) or last_survey
        self.spin_until(lambda: False, 5.0)
        _, snap = http("GET", "/api/rover")
        last_survey = self.latest(snap, "mission_survey_status", mission_id) or last_survey
        last_anomalies = self.latest(snap, "perception_ground_anomalies", mission_id) or last_anomalies
        _, events = http("GET", "/api/events?limit=500")
        mine = [e for e in events if e.get("mission_id") == mission_id]
        kinds = sorted({e["kind"] for e in mine})
        rejected = snap["rejected"]
        print(f"EXP_GCS_001: {time.monotonic() - started:.0f} s wall; mission states seen {states}; "
              f"max pose age {max_pose_age:.2f} s, status stale polls {status_stale}, broker down polls "
              f"{broker_down}; rejected {rejected}", flush=True)
        print(f"EXP_GCS_001: survey phase {last_survey and last_survey['phase']} code "
              f"{last_survey and last_survey.get('completion_code')}; detail "
              f"'{last_survey and last_survey.get('detail', '')}'", flush=True)
        print(f"EXP_GCS_001: mission events {len(mine)} kinds {kinds}; texts "
              f"{[e['text'] for e in mine]}", flush=True)

        # 1-2. The UI path started the mission; it ran and finished completed (rule-7 partial
        #      survey still completes the mission, EXP_GATEWAY_001).
        self.assertIn("running", states)
        self.assertNotIn("failed", states)
        self.assertEqual(states[-1], "completed", states)
        # 3. Survey outcome as the backend holds it.
        self.assertIsNotNone(last_survey)
        self.assertIn(last_survey["phase"], ("completed", "partial"))
        if last_survey["phase"] == "partial":
            self.assertIn(ZONE_BLOCKED_REASON, last_survey.get("detail", ""))
        # 4. Suspected anomaly near the target reached the backend; candidate wording in the log.
        self.assertIsNotNone(last_anomalies, "no perception/ground_anomalies for the mission in the backend")
        tx, ty = self.target
        errors = [math.hypot(a["position"]["x_m"] - tx, a["position"]["y_m"] - ty)
                  for a in last_anomalies["anomalies"]]
        print(f"EXP_GCS_001: anomalies {len(errors)}, nearest error {min(errors) if errors else float('nan'):.2f} m",
              flush=True)
        self.assertTrue(errors)
        self.assertLessEqual(min(errors), MAX_ANOMALY_ERROR_M)
        self.assertTrue(all(a["classification"] == "suspected_hazard" for a in last_anomalies["anomalies"]))
        self.assertIn("survey_hazard", kinds)
        self.assertIn("mission_state", kinds)
        self.assertIn("survey_phase", kinds)
        # 5. Nothing the rover sent was refused for content.
        for reason in HARD_REJECTIONS:
            self.assertEqual(rejected.get(reason, 0), 0, rejected)
        # 6. Link continuity while the mission ran.
        self.assertEqual(broker_down, 0)
        self.assertEqual(status_stale, 0)
        self.assertLessEqual(max_pose_age, MAX_POSE_AGE_S)
        self.assertNotIn("rover_silent", {e["kind"] for e in events})
        # 7. No safety/clearance wording anywhere in the operator log or survey detail.
        for text in [e["text"] for e in events] + [last_survey.get("detail", "")]:
            text = text.replace(BACKEND_NEGATION, "").replace("not a safety certification", "")
            self.assertIsNone(FORBIDDEN.search(text), text)

    def test_2_stop_through_the_backend(self):
        mission_id = self.post_survey(STOP_POLYGON)
        self.assertTrue(self.spin_until(lambda: self.speed() > 0.1, 120), "rover never moved")
        self.spin_until(lambda: False, 10.0)
        code, reply = http("POST", f"/api/missions/{mission_id}/stop", {"reason": "operator_request"})
        self.assertEqual(code, 202, reply)
        sent = time.monotonic()
        cancelled = self.spin_until(lambda: self.mission(mission_id).get("state") == "cancelled",
                                    STOP_CANCELLED_WALL_S)
        cancelled_after = time.monotonic() - sent
        halted = self.spin_until(lambda: self.speed() < HALT_SPEED_MPS, STOP_HALT_WALL_S - cancelled_after)
        halted_after = time.monotonic() - sent
        at_halt = self.position()
        self.spin_until(lambda: False, 10.0)
        here = self.position()
        drift = math.hypot(here[0] - at_halt[0], here[1] - at_halt[1])
        _, snap = http("GET", "/api/rover")
        survey = self.latest(snap, "mission_survey_status", mission_id)
        operating = snap["topics"]["telemetry_status"]["message"]["data"]["operating_state"]
        _, events = http("GET", "/api/events?limit=500")
        stop_events = [e for e in events if e.get("mission_id") == mission_id and e["kind"] == "mission_state"]
        print(f"EXP_GCS_001 stop: cancelled after {cancelled_after:.1f} s, halted after {halted_after:.1f} s, "
              f"drift over 10 s {drift:.3f} m; survey phase {survey and survey['phase']}; operating "
              f"{operating}; events {[e['text'] for e in stop_events]}", flush=True)
        self.assertTrue(cancelled, self.mission(mission_id))
        self.assertTrue(halted, f"speed {self.speed():.3f} m/s")
        self.assertLessEqual(drift, MAX_DRIFT_AFTER_HALT_M)
        self.assertIsNotNone(survey)
        self.assertEqual(survey["phase"], "cancelled")
        self.assertNotEqual(operating, "autonomous")
        self.assertTrue(any(e["level"] == "warn" for e in stop_events), stop_events)

    def drive_mission(self, path, body, goal_xy, label):
        code, reply = http("POST", path, body)
        self.assertEqual(code, 202, reply)
        mission_id = reply["mission_id"]
        states, operating = [], set()
        started = time.monotonic()
        while time.monotonic() - started < NAV_WALL_TIMEOUT_S:
            self.spin_until(lambda: False, 1.0)
            state = self.mission(mission_id).get("state")
            if not states or states[-1] != state:
                states.append(state)
            _, snap = http("GET", "/api/rover")
            operating.add(snap["topics"]["telemetry_status"]["message"]["data"]["operating_state"])
            if state in ("completed", "failed", "cancelled"):
                break
        elapsed = time.monotonic() - started
        self.spin_until(lambda: False, 10.0)
        _, snap = http("GET", "/api/rover")
        after = snap["topics"]["telemetry_status"]["message"]["data"]["operating_state"]
        x, y = self.position()
        error = math.hypot(x - goal_xy[0], y - goal_xy[1])
        _, events = http("GET", "/api/events?limit=500")
        texts = [e["text"] for e in events if e.get("mission_id") == mission_id]
        print(f"EXP_GCS_002 {label}: {elapsed:.0f} s wall; states {states}; arrival error {error:.2f} m; "
              f"operating seen {sorted(operating)}, 10 s after {after}; rejected {snap['rejected']}; "
              f"events {texts}", flush=True)
        self.assertEqual(states[-1], "completed", states)
        self.assertNotIn("failed", states)
        self.assertLessEqual(error, MAX_ARRIVAL_ERROR_M)
        self.assertIn("autonomous", operating)
        self.assertNotEqual(after, "autonomous")
        for reason in HARD_REJECTIONS:
            self.assertEqual(snap["rejected"].get(reason, 0), 0, snap["rejected"])
        self.assertTrue(texts, "no mission events for the command")

    def test_3_navigate_through_the_backend(self):
        # Refused by the backend itself, nothing reaches the rover.
        code, reply = http("POST", "/api/missions/navigate",
                           {"coordinate_system": "wgs84", "target": {"latitude_deg": 39.9, "longitude_deg": 32.8}})
        print(f"EXP_GCS_002 wgs84 navigate: {code} {reply}", flush=True)
        self.assertEqual(code, 409, reply)
        code, reply = http("POST", "/api/missions/survey", {"boundary": [{"x_m": 1.0, "y_m": 1.0},
                                                                         {"x_m": 2.0, "y_m": 1.0}]})
        print(f"EXP_GCS_002 two-corner survey: {code}", flush=True)
        self.assertEqual(code, 422, reply)
        self.drive_mission("/api/missions/navigate",
                           {"coordinate_system": "local_map",
                            "target": {"x_m": NAV_TARGET[0], "y_m": NAV_TARGET[1], "yaw_rad": 0.0}},
                           NAV_TARGET, "navigate")

    def test_4_return_home_through_the_backend(self):
        self.drive_mission("/api/missions/return_home", {"reason": "operator_request"}, HOME, "return home")


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        # Same teardown tolerances as test_sim_gateway_survey.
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
