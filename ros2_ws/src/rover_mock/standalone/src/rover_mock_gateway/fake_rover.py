"""Standalone Fake Rover: emulates the Rover Gateway boundary over MQTT.

Version 0.2 subscribes to four command topics (navigate, survey_area, stop,
return_home) and publishes the outward topics from compatibility/mqtt_contract.yaml
(nine since MQTT 1.2.0: the live 3D map `mapping_cloud`, made up in live_map.py, is
sent every 5 s while the contract has that topic; MQTT 1.3.0 adds `navigation_georeference`,
sent only with --wgs84, and the optional `gnss` quality, sent only with --rtk). Survey bookkeeping lives in survey.py. Behaviour follows
docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md. Plain Python, no ROS.

Run from ros2_ws/src/rover_mock/standalone:
    uv run --python 3.10 rover-mock --home 0,0
    uv run --python 3.10 rover-mock --home 0,0 --scenario repeated_anomaly --time-scale 4
    uv run --python 3.10 rover-mock --home 0,0 --wgs84 41.0,29.0   # also a fake WGS84 pose
    uv run --python 3.10 rover-mock --home 0,0 --wgs84 41.0082,28.9784 --rtk fixed   # W12: RTK fixed + georeference
    uv run --python 3.10 rover-mock --home 0,0 --wgs84 41.0082,28.9784 --rtk fixed --rtk-offset 0.6,-0.3   # RTK and map disagree
    """

from __future__ import annotations

import argparse
import json
import logging
import math
import random
import signal
import socket
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field

import paho.mqtt.client as mqtt

from . import live_map
from .contract import Contract, envelope, find_repo_root, load_env, utc_now
from .survey import SCENARIOS, SurveyRun, validate_boundary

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
ROUTE_PERIOD_S = 10.0       # contract: survey_route stale after 30 s
# paho doubles the reconnect wait up to 120 s by default, so after a long broker
# outage data came back only ~22 s later. Same bound as the Gateway and backend.
RECONNECT_MIN_DELAY_S = 1
RECONNECT_MAX_DELAY_S = 10
DRAIN_MOVING_PCT_S = 0.05
DRAIN_IDLE_PCT_S = 0.005
LOW_BATTERY_PCT = 20.0      # warning: running survey continues, a new survey is refused
CRITICAL_BATTERY_PCT = 10.0 # critical: survey stops, rover retraces its track to the survey start
TRACK_STEP_M = 0.25         # survey track point spacing used for the retrace
# Battery thresholds are simulation placeholders, the same as Gazebo (DECISIONS.md,
# "R12 Düşük Batarya Politikası"); not a measured battery model.
DEDUPE_WINDOW = 1000

# Fake-rover-local error codes published in mission_status.error_code.
ERR_INVALID_COMMAND = "INVALID_COMMAND"
ERR_ROVER_ID_MISMATCH = "ROVER_ID_MISMATCH"
ERR_WGS84_UNSUPPORTED = "WGS84_NOT_SUPPORTED_BY_FAKE_ROVER"
ERR_HOME_NOT_CONFIGURED = "HOME_NOT_CONFIGURED"
ERR_PREEMPTED = "PREEMPTED_BY_NEW_MISSION"
ERR_BATTERY_LOW = "BATTERY_LOW"    # same code as Gazebo


@dataclass
class Mission:
    mission_id: str
    target_x: float
    target_y: float
    target_yaw: float | None
    start_distance: float
    state: str = "accepted"
    detail: str = ""
    survey: SurveyRun | None = None     # set only for survey_area missions
    phase: str = "created"              # survey phase (mission_survey_status)
    policy_version: str = ""
    track: list = field(default_factory=list)   # survey: where the rover drove (for the retrace)
    retracing: bool = False                     # survey: battery critical, driving back
    retrace_m: float = 0.0


class FakeRover:
    def __init__(self, contract: Contract, rover_id: str, runtime_mode: str,
                 home: tuple[float, float] | None, battery: float,
                 scenario: str = "no_indication", seed: int = 42):
        self.contract = contract
        self.scenario = scenario     # provider config, never sent by the Ground Station
        self.seed = seed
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

        # Optional fake WGS84 origin (lat, lon) for local_map (0, 0). Without --rtk the
        # WGS84 pose claims no fix (no `gnss` object) and the Ground Station must not trust it.
        self.wgs84_origin: tuple[float, float] | None = None
        # MQTT 1.3.0 (W12 proposal): --rtk adds a `gnss` quality object to the WGS84 pose.
        # None = leave it out (same as 1.2.0). rtk_offset (east, north metres) moves the
        # WGS84 pose away from the map pose, to show the Ground Station a disagreement.
        self.rtk_fix: str | None = None
        self.rtk_offset: tuple[float, float] = (0.0, 0.0)

        # MQTT 1.2.0 live 3D map (ADR 2026-12-03): only when the contract has the topic,
        # like the Gazebo Gateway. None = off.
        self.live_map: live_map.FakeLiveMap | None = (
            live_map.FakeLiveMap() if "mapping_cloud" in contract.topics else None
        )

        self.client: mqtt.Client | None = None
        self.last_mission_pub = 0.0
        self.last_route_pub = 0.0

    # ---------- publishing ----------

    def publish(self, key: str, data: dict) -> None:
        topic = self.contract[key]
        message = envelope(self.rover_id, data)
        errors = self.contract.errors(topic, message)
        if errors:  # producer validates before publish
            log.error("NOT publishing invalid %s: %s", key, errors)
            return
        payload = json.dumps(message)
        self.client.publish(topic.path, payload, qos=topic.qos, retain=topic.retain)
        if self.scenario == "noisy_duplicate" and key == "perception_ground_anomalies":
            # The same message (same message_id) a second time, like a QoS 1 redelivery:
            # the Ground Station must drop it as a duplicate.
            self.client.publish(topic.path, payload, qos=topic.qos, retain=topic.retain)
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
        if self.wgs84_origin is not None:
            east, north = self.rtk_offset
            lat, lon = local_to_wgs84(self.wgs84_origin, self.x + east, self.y + north)
            data = {
                "coordinate_system": "wgs84",
                "pose": {"latitude_deg": round(lat, 8), "longitude_deg": round(lon, 8)},
                "linear_speed_mps": round(self.speed, 3),
                "mission_id": self.mission.mission_id if self.active() else None,
            }
            if self.rtk_fix is not None:
                data["gnss"] = gnss_quality(self.rtk_fix)
            self.publish("telemetry_pose", data)

    def publish_georeference(self) -> None:
        """MQTT 1.3.0: where map (0, 0) sits on Earth. Fake: the --wgs84 origin, +x = east."""
        if self.wgs84_origin is None or "navigation_georeference" not in self.contract.topics:
            return
        lat, lon = self.wgs84_origin
        self.publish("navigation_georeference", {
            "frame_id": "map",
            "valid": True,
            "method": "sim_world_origin",
            "origin": {"latitude_deg": lat, "longitude_deg": lon},
            "map_x_heading_deg": 90.0,
        })

    def fault_codes(self) -> list[str]:
        codes = ["LOW_BATTERY"] if self.battery <= LOW_BATTERY_PCT else []
        run = self.mission.survey if self.active() and self.mission.survey is not None else None
        if run is not None and run.detector_degraded(self.x):
            codes.append("DETECTOR_DEGRADED")   # degraded_detector scenario
        if run is not None and run.localization_lost():
            codes.append("LOCALIZATION_LOST")   # localization_loss scenario
        return codes

    def publish_status(self) -> None:
        codes = self.fault_codes()
        self.publish("telemetry_status", {
            "operating_state": self.operating_state,
            "health": "warning" if codes else "ok",
            "runtime_mode": self.runtime_mode,
            "fault_codes": codes,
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

    def publish_live_map(self) -> None:
        """mapping_cloud: the whole (made-up) map seen so far, like the Gateway every 5 s."""
        if self.live_map is None:
            return
        self.live_map.maybe_observe(self.x, self.y)
        self.publish("mapping_cloud", self.live_map.data(utc_now()))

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

    def publish_survey_status(self, state: str, detail: str,
                              completion_code: str | None = None,
                              error_code: str | None = None) -> None:
        m = self.mission
        run = m.survey
        progress = 100.0 if state == "completed" else run.progress()
        self.publish("mission_survey_status", {
            "mission_id": m.mission_id,
            "state": state,
            "phase": m.phase,
            "progress_percent": round(progress, 1),
            "areas_m2": run.areas(),
            "suspected_hazard_count": sum(1 for a in run.anomalies if a.listed),
            "detail": detail,
            "completion_code": completion_code,
            "policy_version": m.policy_version,
        })
        self.publish_mission(m.mission_id, state, progress, detail, error_code)

    def publish_route(self) -> None:
        m = self.mission
        here = [(round(self.x, 2), round(self.y, 2))]
        points = here + [(round(x, 2), round(y, 2)) for x, y in m.survey.route]
        self.publish("navigation_survey_route", {
            "mission_id": m.mission_id,
            "coordinate_system": "local_map",
            "frame_id": "map",
            "route_revision": m.survey.route_revision,
            "classification": "candidate_hazard_avoiding_route_not_safety_certification",
            "points": [{"x_m": x, "y_m": y} for x, y in points],
        })
        self.last_route_pub = time.monotonic()

    def publish_anomalies(self) -> None:
        m = self.mission
        self.publish("perception_ground_anomalies", {
            "mission_id": m.mission_id,
            "coordinate_system": "local_map",
            "frame_id": "map",
            "anomalies": [a.as_message() for a in m.survey.anomalies if a.listed],
        })

    # ---------- mission helpers ----------

    def active(self) -> bool:
        return self.mission is not None and self.mission.state in ("accepted", "running")

    def progress(self) -> float:
        m = self.mission
        if m.survey is not None:
            return m.survey.progress()
        if m.start_distance <= ARRIVAL_TOLERANCE_M:
            return 100.0
        remaining = math.hypot(m.target_x - self.x, m.target_y - self.y)
        return 100.0 * (1.0 - remaining / m.start_distance)

    def cancel_active(self, detail: str, error_code: str | None = None) -> None:
        m = self.mission
        m.state = "cancelled"
        if m.survey is not None:
            m.phase = "cancelled"
            self.publish_survey_status("cancelled", detail, error_code=error_code)
        else:
            self.publish_mission(m.mission_id, "cancelled", self.progress(), detail, error_code)

    def start_mission(self, mission_id: str, x: float, y: float, yaw: float | None,
                      detail: str) -> None:
        if self.active():
            self.cancel_active("Replaced by a new mission", ERR_PREEMPTED)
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
            "command_navigate", "command_survey_area", "command_stop", "command_return_home"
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
                       "command_survey_area": self.cmd_survey_area,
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

    def cmd_survey_area(self, data: dict) -> None:
        boundary = [(p["x_m"], p["y_m"]) for p in data["boundary"]]
        problem = validate_boundary(boundary)
        if problem:
            self.fail(data["mission_id"], *problem)
            return
        if self.active():
            self.cancel_active("Replaced by a new mission", ERR_PREEMPTED)
        run = SurveyRun(boundary, self.scenario, self.seed, (self.x, self.y))
        self.mission = Mission(data["mission_id"], self.x, self.y, None, 0.0,
                               "accepted", "Survey accepted", survey=run,
                               policy_version=data["policy_version"], track=[(self.x, self.y)])
        if self.battery <= LOW_BATTERY_PCT:   # same reaction as Gazebo: refuse, nothing scanned
            self.mission.state, self.mission.phase = "failed", "failed"
            self.publish_survey_status(
                "failed", f"Battery low ({self.battery:.0f} % <= {LOW_BATTERY_PCT:.0f} %): new survey refused",
                ERR_BATTERY_LOW, ERR_BATTERY_LOW)
            return
        log.info("survey %s: %.1f m2, scenario %s, seed %s",
                 data["mission_id"], run.requested_m2, self.scenario, self.seed)
        self.publish_survey_status("accepted", "Survey polygon accepted")
        self.mission.state = "running"
        self.mission.phase = "mapping_boundary"
        self.operating_state = "autonomous"
        self.publish_survey_status("running", "Mapping boundary, planning lanes")
        self.publish_route()
        self.mission.phase = "surveying"
        self.mission.detail = "Surveying reachable lanes"
        self.publish_survey_status("running", self.mission.detail)
        self.publish_status()

    def cmd_stop(self, data: dict) -> None:
        self.speed = 0.0
        self.operating_state = "stopped"
        if self.active():
            self.cancel_active(f"Stopped: {data['reason']}")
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
        if self.active() and self.mission.survey is not None:
            self.step_survey(dt)
        elif self.active():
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
        if self.live_map is not None:
            self.live_map.maybe_observe(self.x, self.y)
        drain = DRAIN_MOVING_PCT_S if self.speed > 0 else DRAIN_IDLE_PCT_S
        self.battery = max(0.0, self.battery - drain * dt)

    def step_survey(self, dt: float) -> None:
        m, run = self.mission, self.mission.survey
        target = run.next_waypoint()
        while target and math.hypot(target[0] - self.x, target[1] - self.y) <= ARRIVAL_TOLERANCE_M:
            run.reached_waypoint()
            target = run.next_waypoint()
        if target is None:  # route used up
            self.speed = 0.0
            m.phase, code, detail = run.finish_phase()
            if m.retracing:
                start = m.track[0] if m.track else (self.x, self.y)
                m.phase, code = "partial", "PARTIAL_UNSCANNED_OR_UNREACHABLE"
                detail = (f"Battery critical ({self.battery:.0f} % <= {CRITICAL_BATTERY_PCT:.0f} %): survey stopped; "
                          f"retraced own track towards the survey start ({m.retrace_m:.1f} m, succeeded, "
                          f"{math.hypot(start[0] - self.x, start[1] - self.y):.1f} m from the start) "
                          "(not a safety certification)")
            m.state = "completed"
            self.operating_state = "idle"
            self.publish_survey_status("completed", detail, code)
            self.publish_status()
            return
        if not m.retracing and self.battery <= CRITICAL_BATTERY_PCT:
            self.start_retrace()
            return
        loc = run.check_localization(dt)
        if loc == "lost":
            self.speed = 0.0
            m.detail = "Localization lost: holding position until relocalized (no scanning)"
            self.publish_survey_status("running", m.detail)
            self.publish_status()
            return
        if run.localization_lost():
            self.speed = 0.0
            return
        if loc == "back":
            m.phase = "replanning"
            run.route_revision += 1
            self.publish_survey_status("running", "Relocalized; replanning remaining coverage")
            self.publish_route()
            m.phase = "surveying"
            m.detail = "Continuing coverage after relocalization"
            self.publish_survey_status("running", m.detail)
            self.publish_status()
        was_degraded = run.detector_degraded(self.x)
        dx, dy = target[0] - self.x, target[1] - self.y
        self.yaw = math.atan2(dy, dx)
        move = min(SPEED_MPS * dt, math.hypot(dx, dy))
        self.x += move * math.cos(self.yaw)
        self.y += move * math.sin(self.yaw)
        self.speed = SPEED_MPS
        if m.retracing:
            m.retrace_m += move
            return   # driving back over its own track: no new scanning or replanning
        if math.hypot(self.x - m.track[-1][0], self.y - m.track[-1][1]) >= TRACK_STEP_M:
            m.track.append((self.x, self.y))
        if run.detector_degraded(self.x) != was_degraded:
            self.publish_status()   # detector health changed (degraded_detector)
        anomaly = run.update(self.x, self.y, dt)
        if run.drop_stale():
            self.publish_anomalies()   # a one-off noise reading left the list (noisy_duplicate)
        if anomaly is None:
            return
        self.publish_anomalies()
        if anomaly.transient:
            return   # one weak reading: no keep-out, no new route
        if anomaly.observation_count == 1:  # new suspected hazard -> keep-out + new route
            m.phase = "replanning"
            self.publish_survey_status("running", "Suspected-hazard keep-out applied; replanning")
            self.publish_route()
            m.phase = "surveying"
            m.detail = "Continuing reachable coverage around keep-out"
            self.publish_survey_status("running", m.detail)

    def start_retrace(self) -> None:
        """Battery critical: stop surveying and drive back along the own track."""
        m = self.mission
        m.retracing, m.retrace_m = True, 0.0
        m.survey.route = list(reversed(m.track))
        m.detail = "Battery critical: survey stopped, retracing own track to the survey start"
        self.publish_survey_status("running", m.detail)
        self.publish_route()

    def run(self, stop_event: threading.Event, time_scale: float = 1.0) -> None:
        last = {"pose": 0.0, "status": 0.0, "battery": 0.0, "det": 0.0, "map": 0.0, "georef": 0.0}
        prev = time.monotonic()
        while not stop_event.is_set():
            now = time.monotonic()
            with self.lock:
                self.step((now - prev) * time_scale)
                if now - last["pose"] >= POSE_PERIOD_S:
                    lost = self.active() and self.mission.survey is not None \
                        and self.mission.survey.localization_lost()
                    if not lost:   # localization_loss: no pose while the rover does not know where it is
                        self.publish_pose()
                    last["pose"] = now
                if now - last["status"] >= STATUS_PERIOD_S:
                    self.publish_status(); last["status"] = now
                if now - last["battery"] >= BATTERY_PERIOD_S:
                    self.publish_battery(); last["battery"] = now
                if self.active() and now - self.last_mission_pub >= MISSION_PERIOD_S:
                    m = self.mission
                    if m.survey is not None:
                        self.publish_survey_status("running", m.detail)
                    else:
                        self.publish_mission(m.mission_id, "running", self.progress(), m.detail)
                if self.active() and self.mission.survey is not None \
                        and now - self.last_route_pub >= ROUTE_PERIOD_S:
                    self.publish_route()
                if self.active() and now - last["det"] >= DETECTION_PERIOD_S:
                    self.publish_detection(); last["det"] = now
                if self.live_map is not None and now - last["map"] >= live_map.PERIOD_S:
                    self.publish_live_map(); last["map"] = now
                if now - last["georef"] >= GEOREF_PERIOD_S:
                    self.publish_georeference(); last["georef"] = now
            prev = now
            stop_event.wait(TICK_S)


# Fake receiver numbers per --rtk value (fixed, deterministic; not datasheet values).
GNSS_FAKE = {
    "fixed": {"fix_type": "rtk_fixed", "horizontal_accuracy_m": 0.02, "vertical_accuracy_m": 0.04,
              "satellites_used": 24, "correction_age_s": 1.0},
    "float": {"fix_type": "rtk_float", "horizontal_accuracy_m": 0.3, "vertical_accuracy_m": 0.6,
              "satellites_used": 18, "correction_age_s": 2.0},
    "single": {"fix_type": "single", "horizontal_accuracy_m": 2.5, "vertical_accuracy_m": 4.0,
               "satellites_used": 12},
    "none": {"fix_type": "none", "satellites_used": 3},
}
GEOREF_PERIOD_S = 5.0


def gnss_quality(name: str) -> dict:
    return dict(GNSS_FAKE[name])


def local_to_wgs84(origin: tuple[float, float], x_m: float, y_m: float) -> tuple[float, float]:
    """Flat-earth offset on the WGS84 ellipsoid (x east, y north), the same formula as the
    Ground Station's gnss.py, so a zero --rtk-offset gives a zero gap. Fake only."""
    lat0, lon0 = origin
    s = math.sin(math.radians(lat0))
    w = 1.0 - 6.69437999014e-3 * s * s
    meridian = 6378137.0 * (1.0 - 6.69437999014e-3) / w ** 1.5
    prime = 6378137.0 / math.sqrt(w)
    lat = lat0 + math.degrees(y_m / meridian)
    lon = lon0 + math.degrees(x_m / (prime * math.cos(math.radians(lat0))))
    return lat, lon


def parse_home(text: str | None) -> tuple[float, float] | None:
    if not text:
        return None
    x, y = (float(v) for v in text.split(","))
    return x, y


def make_client(rover_id: str, env: dict[str, str]) -> mqtt.Client:
    """MQTT client with credentials from .env and a bounded reconnect wait."""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"fake-rover-{rover_id}")
    if env.get("MQTT_USERNAME"):
        client.username_pw_set(env["MQTT_USERNAME"], env.get("MQTT_PASSWORD") or None)
    client.reconnect_delay_set(min_delay=RECONNECT_MIN_DELAY_S, max_delay=RECONNECT_MAX_DELAY_S)
    client.on_socket_open = no_delay
    return client


def no_delay(_client, _userdata, sock) -> None:
    """Send small MQTT packets at once. Without TCP_NODELAY, a message published
    right after another one could wait ~40 ms (Nagle + delayed ACK, EXP_GCS_005)."""
    try:
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    except (OSError, AttributeError):
        pass   # not a TCP socket (e.g. websockets transport): nothing to tune


def main() -> None:
    parser = argparse.ArgumentParser(description="IKA standalone Fake Rover (MQTT)")
    parser.add_argument("--home", help="configured home in local_map metres, e.g. 0,0")
    parser.add_argument("--battery", type=float, default=100.0, help="start battery %%")
    parser.add_argument("--host", help="override MQTT_HOST from .env")
    parser.add_argument("--scenario", choices=SCENARIOS, default="no_indication",
                        help="fake survey scenario (provider config, not a command field)")
    parser.add_argument("--seed", type=int, default=42, help="same seed -> same survey")
    parser.add_argument("--time-scale", type=float, default=1.0,
                        help="run the simulation faster, e.g. 4 = four times faster")
    parser.add_argument("--wgs84", metavar="LAT,LON",
                        help="also publish a fake WGS84 pose around this origin (no fix claimed)")
    parser.add_argument("--rtk", choices=sorted(GNSS_FAKE),
                        help="with --wgs84: add a fake receiver quality (MQTT 1.3.0 gnss), e.g. fixed")
    parser.add_argument("--rtk-offset", metavar="EAST,NORTH",
                        help="with --rtk: move the WGS84 pose this many metres from the map pose")
    parser.add_argument("--no-live-map", action="store_true",
                        help="do not send the live 3D map (mapping_cloud), e.g. to see the screen's 'no map' state")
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
    rover = FakeRover(contract, rover_id, mode, parse_home(args.home), args.battery,
                      args.scenario, args.seed)

    if args.no_live_map:
        rover.live_map = None
    client = make_client(rover_id, env)
    rover.client = client
    if args.wgs84:
        lat, lon = parse_home(args.wgs84)
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise SystemExit("--wgs84 must be LAT,LON in degrees, e.g. 41.0,29.0")
        rover.wgs84_origin = (lat, lon)
    if (args.rtk or args.rtk_offset) and not args.wgs84:
        raise SystemExit("--rtk and --rtk-offset need --wgs84 LAT,LON")
    if args.rtk and "navigation_georeference" not in contract.topics:
        raise SystemExit("--rtk needs MQTT contract 1.3.0 (navigation_georeference); this repo's contract is older")
    rover.rtk_fix = args.rtk
    if args.rtk_offset:
        rover.rtk_offset = parse_home(args.rtk_offset)

    command_keys = ("command_navigate", "command_survey_area", "command_stop",
                    "command_return_home")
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
    log.info("connecting to %s:%s (home=%s, scenario=%s, seed=%s)", host, port,
             args.home or "not configured", args.scenario, args.seed)
    client.connect_async(host, port, keepalive=30)
    client.loop_start()

    signal.signal(signal.SIGINT, lambda *_: stop_event.set())
    signal.signal(signal.SIGTERM, lambda *_: stop_event.set())
    try:
        rover.run(stop_event, args.time_scale)
    finally:
        client.loop_stop()
        client.disconnect()
        log.info("fake rover stopped")


if __name__ == "__main__":
    main()
