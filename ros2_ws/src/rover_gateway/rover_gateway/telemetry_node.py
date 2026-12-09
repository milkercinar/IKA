"""ROS-side Gateway: ROS 2 state -> MQTT telemetry, MQTT commands -> Nav2.

The Gazebo/physical side of the one MQTT contract the Fake Rover already speaks,
so the Ground Station backend switches provider by broker address only.
Telemetry slice (2026-11-08): reads /localization/pose, /localization/odometry,
/vehicle/status and /vehicle/battery; validates every payload against
interfaces/schemas before publishing; never sends raw point clouds, video or raw DDS (the thinned
live 3D map below is the one ADR-governed exception).
Command slice (2026-11-11, R9 pulled forward): command/navigate (local_map) ->
Nav2 NavigateToPose in `map`; command/stop -> cancel every NavigateToPose goal;
command/return_home -> NavigateToPose to the configured home (never invented);
command/survey_area -> rover_interfaces SurveyArea (`survey_area`, MVP R13) with
/mission/survey_status -> mission/survey_status and /navigation/survey_route ->
navigation/survey_route; progress and result -> mission/status.
Failure reasons (ADR 2026-12-03): when Nav2 aborts an operator goal, the /mapping/traversability
value at the goal and the rover's distance to it name the reason in mission/status error_code/detail.
Live 3D map (ADR 2026-12-03): /mapping/points thinned to map_cloud_voxel_m, at most map_cloud_max_points,
every map_cloud_period_s -> mapping/cloud. Off unless the loaded MQTT contract has that topic (1.2.0).
R9: /perception/ground_anomalies -> perception/ground_anomalies during a survey. The Gateway never publishes a velocity command: Nav2
output still passes twist_mux, the smoother, Collision Monitor and rover_vehicle.
R11: /perception/detections -> perception/detections (ADR 2026-11-24 "R11/R15 Algılama"): the AI
translation rover_gateway.detections (İlker) with the image size from the front camera_info and the
version labels read from the detector's read-only parameters (never hard-coded); not retained, the
newest list at most five times a second; parameter `detections` (default true) turns it off.

Configuration comes from the environment (no secret in parameters or source):
ROVER_ID (required), ROVER_MODE (gazebo|real; the Fake Rover owns "fake"),
MQTT_HOST (default 127.0.0.1), MQTT_PORT (1883), MQTT_USERNAME/MQTT_PASSWORD.
Input freshness is wall time since receipt, so a live simulation and a
`ros2 bag play` replay behave the same.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import queue
import threading
import time

from action_msgs.msg import GoalStatus
from action_msgs.srv import CancelGoal
from rcl_interfaces.srv import GetParameters

from ament_index_python.packages import get_package_share_directory
from diagnostic_msgs.msg import DiagnosticArray
from geometry_msgs.msg import Point32, PoseWithCovarianceStamped
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid, Odometry, Path as PathMsg
import paho.mqtt.client as mqtt
import rclpy
from rclpy.action import ActionClient
from rclpy.clock import Clock
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rover_interfaces.action import SurveyArea
from rover_interfaces.msg import GroundAnomalyArray, SurveyStatus
from sensor_msgs.msg import BatteryState, CameraInfo, PointCloud2
from sensor_msgs_py import point_cloud2
from vision_msgs.msg import Detection2DArray
import yaml

from rover_gateway import commands, map_cloud, telemetry
from rover_gateway.detections import detections_data
from rover_gateway.commands import Command, Rejection
from rover_gateway.contract import Contract, envelope, utc_now

# R12: retained mission-level topics the Gateway keeps fresh and restores after a reconnect
# (telemetry_status is re-sent every status_period_s and right after a connect already).
REFRESHED = ("mission_status", "mission_survey_status", "navigation_survey_route")
RECONNECT_MAX_DELAY_S = 5
MIN_ANOMALY_PERIOD_S = 0.95  # perception/ground_anomalies at most once a second (1 s flush timer, jitter)
MIN_DETECTION_PERIOD_S = 0.19  # perception/detections at most five times a second (newest list wins)
DETECTOR_NODE = "/perception_detector"  # rover_perception detections.launch.py
VERSION_PARAMETERS = ["model_version", "dataset_version"]

# compatibility/qos_profiles.yaml sensor_stream (camera_info) and state_reliable
SENSOR_STREAM = QoSProfile(
    depth=5, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.VOLATILE,
)
STATE_RELIABLE = QoSProfile(
    depth=10, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.VOLATILE,
)
# compatibility/qos_profiles.yaml map_latched (/mapping/traversability)
MAP_LATCHED = QoSProfile(
    depth=1, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
)


def make_client(client_id: str) -> mqtt.Client:
    """paho 1.x (Humble image) and 2.x with the same (1.x) callback signatures."""
    if hasattr(mqtt, "CallbackAPIVersion"):
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id=client_id)
    return mqtt.Client(client_id=client_id)


class TelemetryGateway(Node):
    def __init__(self, contract: Contract, rover_id: str, runtime_mode: str, client: mqtt.Client, **kwargs):
        super().__init__("rover_gateway_telemetry", **kwargs)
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

        # Command slice: paho thread parses/validates, the ROS thread executes.
        self.home = commands.parse_home(self.declare_parameter("home_xy", "").value)
        # EXP_NAV_031 (2026-12-09): an operator goal whose /mapping/traversability cell is lethal is first driven to a
        # stand-off point with room to turn in place: the nearest known-free cell at least this far (cell centres)
        # from every lethal cell. 1.3 m = the padded footprint's farthest corner (0.87 + 0.1, nav2_simulation.yaml)
        # + half a cell + one cell for rim cells marked only from near range (EXP_NAV_027). 0 = off (Nav2's own
        # nearest-reachable fallback, as before). Simulation placeholder derived from the placeholder footprint.
        self.standoff_m = float(self.declare_parameter("impassable_goal_standoff_m", 1.3).value)
        self.standoff_search_m = float(self.declare_parameter("impassable_goal_search_m", 5.0).value)
        self.standoff_free_m = float(self.declare_parameter("impassable_goal_free_m", 0.6).value)
        # EXP_NAV_035 option d (2026-12-09): no turn inside a narrow corridor. When Nav2's plan (/plan) for an operator
        # goal runs at least corridor_min_length_m through a stretch narrower than 2 * corridor_turn_radius_m between
        # lethal cells (the ramp: 1.6 m between its side bands), the rover is first sent to a point with turning room
        # before it and then to one after it, both facing along it (commands.narrow_corridor_waypoints). On the ramp the
        # map gate refused every turn and the rover locked there (EXP_NAV_034/035). 1.0 m = the padded footprint's
        # farthest corner (0.87 + 0.1, nav2_simulation.yaml); room 1.3 m as the stand-off above. Corridors more than
        # corridor_lookahead_m ahead wait until the rover is nearer (the map there is still being built).
        # corridor_min_length_m 0 = off. Simulation placeholders derived from the placeholder footprint.
        self.corridor_turn_m = float(self.declare_parameter("corridor_turn_radius_m", 1.0).value)
        self.corridor_room_m = float(self.declare_parameter("corridor_room_m", 1.3).value)
        self.corridor_min_m = float(self.declare_parameter("corridor_min_length_m", 1.5).value)
        self.corridor_lead_m = float(self.declare_parameter("corridor_lead_m", 1.0).value)
        self.corridor_lookahead_m = float(self.declare_parameter("corridor_lookahead_m", 8.0).value)
        self.corridor_max = int(self.declare_parameter("corridor_max_waypoints", 6).value)
        self.plan: tuple[PathMsg, float] | None = None  # Nav2's newest global plan, monotonic receipt time
        self.intake = commands.CommandIntake(contract, rover_id)
        self.inbox: queue.Queue = queue.Queue()
        self.navigate = ActionClient(self, NavigateToPose, "navigate_to_pose")
        self.cancel_all = self.create_client(CancelGoal, "navigate_to_pose/_action/cancel_goal")
        self.survey = ActionClient(self, SurveyArea, "survey_area")
        self.cancel_surveys = self.create_client(CancelGoal, "survey_area/_action/cancel_goal")
        self.survey_policy = self.read_survey_policy()
        # ADR 2026-12-03: the newest traversability grid, read only to explain a Nav2 abort.
        self.traversability: OccupancyGrid | None = None
        self.create_subscription(OccupancyGrid, "/mapping/traversability",
                                 lambda msg: setattr(self, "traversability", msg), MAP_LATCHED)
        if self.corridor_min_m > 0.0:
            # Nav2 planner_server's own plan topic (also shown in RViz): read only, the planner is never called here.
            self.create_subscription(PathMsg, "/plan", lambda msg: setattr(self, "plan", (msg, time.monotonic())), 1)
            self.create_timer(1.0, self.check_corridor, clock=Clock())
        # ADR 2026-12-03: thinned live 3D map, only when the contract carries mapping_cloud (1.2.0).
        self.cloud: tuple[PointCloud2, str] | None = None
        self.cloud_voxel = float(self.declare_parameter("map_cloud_voxel_m", 0.2).value)
        self.cloud_max_points = int(self.declare_parameter("map_cloud_max_points", 40000).value)
        cloud_period = float(self.declare_parameter("map_cloud_period_s", 5.0).value)
        if "mapping_cloud" in contract.topics and cloud_period > 0.0:
            self.create_subscription(PointCloud2, "/mapping/points",
                                     lambda msg: setattr(self, "cloud", (msg, utc_now())), SENSOR_STREAM)
            self.create_timer(cloud_period, self.publish_cloud, clock=Clock())
        self.route_revision = 0
        self.last_survey_publish = 0.0
        self.create_subscription(SurveyStatus, "/mission/survey_status", self.on_survey_status, STATE_RELIABLE)
        self.create_subscription(PathMsg, "/navigation/survey_route", self.on_survey_route, STATE_RELIABLE)
        # R9: suspected ground anomalies of the active survey (not retained; each message
        # carries the full current list, sent when it changes, at most once a second).
        self.create_subscription(GroundAnomalyArray, "/perception/ground_anomalies", self.on_ground_anomalies,
                                 STATE_RELIABLE)
        self.pending_anomalies: dict | None = None
        self.last_anomalies: str | None = None  # payload last sent (mission id included)
        self.last_anomaly_time = 0.0  # monotonic time of the last send (at most one a second)
        self.create_timer(1.0, self.flush_ground_anomalies, clock=Clock())
        self.mission: dict | None = None  # id, state, progress, detail, error_code, goal, initial_m
        self.create_timer(0.1, self.process_commands, clock=Clock())
        self.create_timer(2.0, self.republish_mission, clock=Clock())
        # R12: the latest mission's retained state stays fresh (consumers reject retained state
        # older than its stale_after_seconds) and comes back right after a broker reconnect
        # (a restarted broker without persistence has lost every retained message).
        self.refresh_period = float(self.declare_parameter("retained_refresh_s", 10.0).value)
        shortest = min(contract[key].stale_after_seconds for key in REFRESHED)
        if not 0.0 < self.refresh_period < shortest:
            raise ValueError(f"retained_refresh_s must be in (0, {shortest}) s, the shortest stale_after_seconds "
                             f"of {sorted(REFRESHED)}; got {self.refresh_period}")
        self.retained: dict[str, tuple[dict, float]] = {}  # key -> (data, monotonic time last sent)
        self.resync = threading.Event()  # set by the paho thread on (re)connect
        self.last_anomaly_data: dict | None = None
        self.create_timer(1.0, self.refresh_retained, clock=Clock())
        # R11: front-camera detections.
        self.detections_enabled = bool(self.declare_parameter("detections", True).value)
        self.image_size: tuple[int, int] | None = None
        self.detector_versions: tuple[str, str] | None = None
        self.version_request = None
        self.pending_detections: dict | None = None
        self.last_detection_time = 0.0
        if self.detections_enabled:
            self.create_subscription(Detection2DArray, "/perception/detections", self.on_detections, STATE_RELIABLE)
            self.create_subscription(CameraInfo, "/sensors/camera/front/camera_info", self.on_camera_info,
                                     SENSOR_STREAM)
            self.detector_parameters = self.create_client(GetParameters, f"{DETECTOR_NODE}/get_parameters")
            self.create_timer(0.1, self.flush_detections, clock=Clock())
            # Re-read: a restarted detector may run another model card.
            self.create_timer(5.0, self.refresh_detector_versions, clock=Clock())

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
        if key in REFRESHED and self.mission is not None and data.get("mission_id") == self.mission["id"]:
            self.retained[key] = (data, time.monotonic())  # a rejected command's status is not kept
        if not self.connected:
            return False
        self.client.publish(topic.path, json.dumps(message), qos=topic.qos, retain=topic.retain)
        return True

    def publish_cloud(self):
        latest, self.cloud = self.cloud, None  # each map once; nothing new, nothing sent
        if latest is None or not self.connected:
            return
        msg, received = latest
        xyz = point_cloud2.read_points_numpy(msg, field_names=("x", "y", "z"), skip_nans=True)
        self.send("mapping_cloud", map_cloud.cloud_data(xyz, received, self.cloud_voxel, self.cloud_max_points))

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
        data = telemetry.status_data(
            self.vehicle, self.fresh("vehicle"), self.fresh("pose"), battery_pct, self.runtime_mode
        )
        if self.mission_active() and data["operating_state"] in ("idle", "manual"):
            data["operating_state"] = "autonomous"  # a Gateway mission owns the Nav2 goal
        return data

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

    # ---------- command slice (ROS thread) ----------

    def read_survey_policy(self) -> str | None:
        """policy_version of the installed survey policy (rover_survey), if any."""
        try:
            share = Path(get_package_share_directory("rover_survey"))
            return str(yaml.safe_load((share / "config" / "survey_simulation.yaml").read_text())["policy_version"])
        except Exception:  # noqa: BLE001 - no survey package: survey commands fail explicitly
            return None

    def mission_active(self) -> bool:
        return self.mission is not None and self.mission["state"] in ("created", "accepted", "running")

    def publish_mission(self):
        m = self.mission
        self.send("mission_status", commands.mission_data(m["id"], m["state"], m["progress"], m["detail"], m["error_code"]))

    def set_mission(self, state: str, detail: str, error_code: str | None = None, progress: float | None = None):
        self.mission.update(state=state, detail=detail, error_code=error_code)
        if progress is not None:
            self.mission["progress"] = progress
        self.publish_mission()
        self.get_logger().info(f"mission {self.mission['id']}: {state} ({detail})")

    def fail(self, mission_id: str | None, error_code: str, detail: str):
        self.get_logger().warn(f"command rejected: {detail} ({error_code})")
        if mission_id:
            self.send("mission_status", commands.mission_data(mission_id, "failed", 0.0, detail, error_code))

    def republish_mission(self):
        if self.mission_active():  # retained, stale after 30 s
            self.publish_mission()

    def refresh_retained(self):
        """Re-send the latest mission's retained state before consumers would call it stale,
        and all of it at once after a (re)connect. During a survey the current anomaly list
        (not retained by contract) also goes out again every refresh period and right after a
        (re)connect, so a Ground Station that connects mid-survey sees it without waiting for
        the list to change.

        Only state of the current Gateway mission is refreshed: a newer mission's state
        replaces the older one, and after a rejected command's status the retained topic
        returns to the current mission's state within one refresh period."""
        resync = self.resync.is_set() and self.connected
        if resync:
            self.resync.clear()
        mission_id = self.mission["id"] if self.mission is not None else None
        now = time.monotonic()
        for key, (data, sent) in list(self.retained.items()):
            if data.get("mission_id") == mission_id and (resync or now - sent >= self.refresh_period):
                self.send(key, data)
        if not self.mission_active() or self.last_anomaly_data is None:
            return
        with self.lock:
            if self.last_anomaly_data.get("mission_id") != mission_id:
                return
            if not (resync or now - self.last_anomaly_time >= self.refresh_period):
                return
            self.last_anomalies = None
            self.pending_anomalies = self.pending_anomalies or self.last_anomaly_data
        self.flush_ground_anomalies()  # now, not on the next flush tick (rate limit still holds)

    def process_commands(self):
        while True:
            try:
                item = self.inbox.get_nowait()
            except queue.Empty:
                return
            if isinstance(item, Rejection):
                self.fail(item.mission_id, item.error_code, item.detail)
                continue
            handler = {
                "command_navigate": self.cmd_navigate,
                "command_stop": self.cmd_stop,
                "command_return_home": self.cmd_return_home,
                "command_survey_area": self.cmd_survey_area,
            }[item.key]
            handler(item)

    def cmd_navigate(self, command: Command):
        data = command.data
        if data["coordinate_system"] != "local_map":
            self.fail(command.mission_id, commands.ERR_WGS84_UNSUPPORTED,
                      "WGS84 targets need an accepted georeference; send a local_map target")
            return
        t = data["target"]
        self.start_goal(command.mission_id, t["x_m"], t["y_m"], t["yaw_rad"], "Navigating to local-map target")

    def cmd_return_home(self, command: Command):
        if self.home is None:
            self.fail(command.mission_id, commands.ERR_HOME_NOT_CONFIGURED,
                      "No home configured (Gateway parameter home_xy)")
            return
        self.start_goal(command.mission_id, self.home[0], self.home[1], 0.0,
                        f"Returning home: {command.data['reason']}")

    def cmd_survey_area(self, command: Command):
        data = command.data
        if not self.survey.server_is_ready():
            self.fail(command.mission_id, commands.ERR_SURVEY_UNAVAILABLE,
                      "SurveyArea server is not running (sim.launch.py navigation:=true)")
            return
        if self.survey_policy is not None and data["policy_version"] != self.survey_policy:
            self.fail(command.mission_id, commands.ERR_POLICY_MISMATCH,
                      f"policy {data['policy_version']} requested, rover runs {self.survey_policy}")
            return
        self.replace_active_mission()
        goal = SurveyArea.Goal()
        goal.header.frame_id = data["frame_id"]
        goal.mission_id = command.mission_id
        goal.boundary.points = [Point32(x=float(p["x_m"]), y=float(p["y_m"])) for p in data["boundary"]]
        self.mission = {"id": command.mission_id, "kind": "survey", "state": "created", "progress": 0.0,
                        "detail": "Survey requested", "error_code": None, "goal": None, "initial_m": None,
                        "policy": data["policy_version"], "survey": None,
                        "requested_m2": commands.polygon_area_m2(data["boundary"])}
        self.route_revision = 0
        mission = self.mission
        future = self.survey.send_goal_async(goal)
        future.add_done_callback(lambda f: self.on_survey_goal_response(mission, f))

    def on_survey_goal_response(self, mission: dict, future):
        handle = future.result()
        if mission is not self.mission or mission["state"] != "created":
            if handle is not None and handle.accepted:
                handle.cancel_goal_async()
            return
        if handle is None or not handle.accepted:
            self.set_mission("failed", "Survey polygon rejected (invalid, self-intersecting, wrong frame or "
                                       "outside area limits)", commands.ERR_SURVEY_REJECTED)
            return
        mission["goal"] = handle
        self.set_mission("accepted", "Survey accepted")
        self.set_mission("running", "Surveying reachable lanes")
        handle.get_result_async().add_done_callback(lambda f: self.on_survey_result(mission, f))

    def on_survey_status(self, msg: SurveyStatus):
        m = self.mission
        if m is None or m.get("kind") != "survey" or msg.mission_id != m["id"]:
            return
        if not self.mission_active():
            if m["state"] == "cancelled":
                m["survey"] = msg  # the survey node's final numbers after an operator stop
            return
        m["survey"], m["progress"] = msg, round(float(msg.progress_percent), 1)
        now = time.monotonic()
        if now - self.last_survey_publish >= 2.0:  # retained; stale after 30 s
            self.last_survey_publish = now
            self.send("mission_survey_status", commands.survey_status_data(msg, "running", m["policy"]))

    def on_survey_route(self, msg):
        m = self.mission
        if m is None or m.get("kind") != "survey" or not self.mission_active():
            return
        self.route_revision += 1
        data = commands.survey_route_data(m["id"], self.route_revision, msg)
        if data is not None:
            self.send("navigation_survey_route", data)

    def on_ground_anomalies(self, msg: GroundAnomalyArray):
        m = self.mission
        if m is None or m.get("kind") != "survey" or not self.mission_active():
            return  # mission_id is required: anomalies outside a survey are not sent
        data = commands.ground_anomalies_data(m["id"], msg)
        if data is not None:
            with self.lock:
                self.pending_anomalies = data  # the newest list wins; flushed once a second

    def flush_ground_anomalies(self):
        now = time.monotonic()
        with self.lock:
            if now - self.last_anomaly_time < MIN_ANOMALY_PERIOD_S:
                return  # the pending list waits for the next tick
            data, self.pending_anomalies = self.pending_anomalies, None
        if data is None:
            return
        key = json.dumps(data, sort_keys=True)
        if key == self.last_anomalies:
            return
        if self.send("perception_ground_anomalies", data):
            self.last_anomalies, self.last_anomaly_data, self.last_anomaly_time = key, data, now
        else:
            with self.lock:  # not connected yet: keep it unless a newer list arrived
                self.pending_anomalies = self.pending_anomalies or data

    def on_camera_info(self, msg: CameraInfo):
        self.image_size = (int(msg.width), int(msg.height))

    def refresh_detector_versions(self):
        """Ask the detector for its version labels; forget them while it is gone."""
        if not self.detector_parameters.service_is_ready():
            self.detector_versions = None
            return
        if self.version_request is not None and not self.version_request.done():
            return
        self.version_request = self.detector_parameters.call_async(GetParameters.Request(names=VERSION_PARAMETERS))
        self.version_request.add_done_callback(self.on_detector_versions)

    def on_detector_versions(self, future):
        response = future.result()
        values = [v.string_value for v in response.values] if response is not None else []
        versions = tuple(values) if len(values) == 2 and all(values) else None
        if versions != self.detector_versions:
            self.get_logger().info(f"detector version labels: {versions}")
        self.detector_versions = versions

    def on_detections(self, msg: Detection2DArray):
        if self.detector_versions is None and self.detector_parameters.service_is_ready() and \
                self.version_request is None:
            self.refresh_detector_versions()  # first message: do not wait for the 5 s tick
        if self.image_size is None or self.detector_versions is None:
            self.get_logger().warn("detections not sent: no camera_info image size or no detector version labels yet",
                                   throttle_duration_sec=10.0)
            return
        data = detections_data(msg, *self.image_size, *self.detector_versions)
        if data is None:
            self.get_logger().warn(f"detections in frame '{msg.header.frame_id}' not sent (contract frame only)",
                                   throttle_duration_sec=10.0)
            return
        with self.lock:
            self.pending_detections = data  # the newest list wins

    def flush_detections(self):
        now = time.monotonic()
        with self.lock:
            if self.pending_detections is None or now - self.last_detection_time < MIN_DETECTION_PERIOD_S:
                return
            data, self.pending_detections = self.pending_detections, None
        if self.send("perception_detections", data):  # QoS 0, not retained: an unsent list is not kept
            self.last_detection_time = now

    def on_survey_result(self, mission: dict, future):
        if mission is not self.mission:
            return
        if not self.mission_active():
            if mission["state"] == "cancelled":
                self.cancel_survey_status(mission)  # final areas from the survey node replace the provisional
            return
        wrapped = future.result()
        status, result = wrapped.status, wrapped.result
        last = mission["survey"]
        if status == GoalStatus.STATUS_SUCCEEDED:
            state, detail = "completed", (last.detail if last is not None else "Survey finished")
        elif status == GoalStatus.STATUS_CANCELED:
            state, detail = "cancelled", "Survey cancelled"
        else:
            code = result.completion_code if result is not None else ""
            state, detail = "failed", (last.detail if last is not None and last.detail
                                       else f"Survey failed ({code})" if code else "Survey failed")
        # R12: a survey refused or failed with its own code (e.g. BATTERY_LOW at the battery
        # warning level) names it in error_code; otherwise the generic SURVEY_FAILED.
        error_code = (result.completion_code or commands.ERR_SURVEY_FAILED) if result is not None else \
            commands.ERR_SURVEY_FAILED
        if last is None and state != "completed":
            provisional = commands.provisional_survey_status_data(
                mission["id"], mission.get("requested_m2", 0.0), state, mission["policy"])
            if state == "failed" and result is not None and result.completion_code:
                provisional["completion_code"] = result.completion_code
            self.send("mission_survey_status", provisional)
        if last is not None:
            final = commands.survey_status_data(last, state, mission["policy"])
            if state == "completed":
                final["phase"] = last.phase if last.phase in ("completed", "partial") else "completed"
                final["completion_code"] = result.completion_code or final["completion_code"]
            elif state == "cancelled":
                final["phase"] = "cancelled"
            else:
                final["phase"] = "failed"
                final["completion_code"] = (result.completion_code if result is not None else "") or \
                    final["completion_code"]
            self.send("mission_survey_status", final)
        progress = 100.0 if state == "completed" and result.completed else mission["progress"]
        self.set_mission(state, detail, None if state != "failed" else error_code, progress)

    def cancel_survey_status(self, mission: dict):
        """A stopped or replaced survey: its retained survey status must not stay `running`
        (R12; the refresh would otherwise keep a running status fresh)."""
        if mission.get("kind") != "survey":
            return
        if mission.get("survey") is not None:
            final = commands.survey_status_data(mission["survey"], "cancelled", mission["policy"])
            final["phase"] = "cancelled"
        else:  # stopped before the survey node's first status (EXP_GCS_003 z2/z3)
            final = commands.provisional_survey_status_data(
                mission["id"], mission.get("requested_m2", 0.0), "cancelled", mission["policy"])
        self.send("mission_survey_status", final)

    def replace_active_mission(self):
        """A new mission replaces the active one; its goal is cancelled (navigate or survey)."""
        if not self.mission_active():
            return
        old = self.mission
        self.cancel_survey_status(old)
        self.set_mission("cancelled", "Replaced by a new mission", commands.ERR_PREEMPTED)
        if old.get("goal") is not None:
            old["goal"].cancel_goal_async()

    def cmd_stop(self, command: Command):
        # Cancel every NavigateToPose goal (also ones sent from RViz): zero id + zero stamp.
        if self.cancel_all.service_is_ready():
            self.cancel_all.call_async(CancelGoal.Request())
        else:
            self.get_logger().warn("stop: Nav2 cancel service not available")
        if self.cancel_surveys.service_is_ready():
            self.cancel_surveys.call_async(CancelGoal.Request())  # every SurveyArea goal
        if self.mission_active():
            self.cancel_survey_status(self.mission)
            self.set_mission("cancelled", f"Stopped: {command.data['reason']}")
        else:
            self.get_logger().info("stop received with no active Gateway mission; Nav2 goals cancelled")

    def start_goal(self, mission_id: str, x: float, y: float, yaw: float, detail: str):
        if not self.navigate.server_is_ready():
            self.fail(mission_id, commands.ERR_NAV2_UNAVAILABLE,
                      "Nav2 navigate_to_pose is not running (sim.launch.py navigation:=true)")
            return
        if self.mission_active() and self.mission.get("kind") == "survey":
            self.replace_active_mission()  # a survey is not preempted by Nav2 itself
        elif self.mission_active():
            # Nav2 preempts the running goal; its late result is ignored below.
            self.set_mission("cancelled", "Replaced by a new mission", commands.ERR_PREEMPTED)
        self.mission = {"id": mission_id, "kind": "navigate", "state": "created", "progress": 0.0, "detail": detail,
                        "error_code": None, "goal": None, "initial_m": None, "target": (float(x), float(y)),
                        "standoff": None, "nav": None, "via": None, "last_via": None, "vias": 0, "seq": 0,
                        "sent_at": 0.0}
        mission = self.mission
        standoff = self.standoff_for(mission["target"])
        if standoff is not None:
            # EXP_NAV_031: face the goal from the stand-off point; the goal is checked again on arrival.
            mission["standoff"] = standoff
            yaw = math.atan2(y - standoff[1], x - standoff[0])
            self.get_logger().info(f"mission {mission_id}: goal ({x:.2f}, {y:.2f}) is impassable on the traversability "
                                   f"map; driving to the stand-off point ({standoff[0]:.2f}, {standoff[1]:.2f})")
            x, y = standoff
        self.send_nav_goal(mission, x, y, yaw)

    def send_nav_goal(self, mission: dict, x: float, y: float, yaw: float, via: bool = False):
        """Send (x, y, yaw) to Nav2: the mission's goal (or stand-off point), or with via a corridor waypoint before it.
        Each send gets a new sequence number; answers for an earlier send (a goal Nav2 preempted) are ignored."""
        if not via:
            mission["nav"] = (float(x), float(y), float(yaw))
        mission["seq"] = seq = mission.get("seq", 0) + 1
        mission["sent_at"] = time.monotonic()
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = "map"  # zero stamp: latest transform
        goal.pose.pose.position.x, goal.pose.pose.position.y = float(x), float(y)
        goal.pose.pose.orientation.z, goal.pose.pose.orientation.w = math.sin(yaw / 2.0), math.cos(yaw / 2.0)
        future = self.navigate.send_goal_async(goal, feedback_callback=lambda fb: self.on_feedback(mission, seq, fb))
        future.add_done_callback(lambda f: self.on_goal_response(mission, seq, f))

    def check_corridor(self):
        """EXP_NAV_035 option d: on the way to the mission's goal, a narrow corridor ahead on Nav2's plan is driven
        between waypoints with turning room (commands.narrow_corridor_waypoints); one waypoint at a time, the
        plan is read again after each."""
        m = self.mission
        if m is None or m.get("kind") != "navigate" or m["state"] != "running" or m.get("nav") is None:
            return
        if m["via"] is not None or m["vias"] >= self.corridor_max or self.plan is None or self.traversability is None:
            return
        path, received = self.plan
        if received < m["sent_at"] or path.header.frame_id != "map" or len(path.poses) < 2:
            return  # no plan yet for the goal now in Nav2
        end = path.poses[-1].pose.position
        if math.hypot(end.x - m["nav"][0], end.y - m["nav"][1]) > 0.5:
            return  # a plan for another goal (e.g. Nav2's approach to an impassable one): left alone
        grid = self.traversability
        points = [(p.pose.position.x, p.pose.position.y) for p in path.poses]
        try:
            waypoints = commands.narrow_corridor_waypoints(
                self.grid_origin(grid), grid.info.resolution, grid.info.width, grid.info.height, grid.data, points,
                self.corridor_turn_m, self.corridor_room_m, self.corridor_min_m, self.corridor_lead_m)
        except Exception as exc:  # noqa: BLE001 - never block a mission on the corridor check
            self.get_logger().warn(f"corridor check failed ({exc}); goal kept", throttle_duration_sec=10.0)
            return
        with self.lock:
            rover = None
            if self.fresh("pose") and self.pose.header.frame_id == "map":
                p = self.pose.pose.pose.position
                rover = (p.x, p.y)
        for x, y, yaw, along in waypoints:
            if along > self.corridor_lookahead_m:
                return
            if rover is not None and math.hypot(x - rover[0], y - rover[1]) < 0.75:
                continue  # already there
            if m["last_via"] is not None and math.hypot(x - m["last_via"][0], y - m["last_via"][1]) < 0.75:
                continue  # reached it already
            m["via"] = (x, y, yaw)
            m["vias"] += 1
            self.get_logger().info(f"mission {m['id']}: narrow corridor ahead on the plan; waypoint ({x:.2f}, {y:.2f}) "
                                   f"facing {math.degrees(yaw):.0f} deg first")
            self.send_nav_goal(m, x, y, yaw, via=True)
            return

    def grid_origin(self, grid) -> tuple[float, float, float]:
        o = grid.info.origin
        yaw = math.atan2(2.0 * (o.orientation.w * o.orientation.z + o.orientation.x * o.orientation.y),
                         1.0 - 2.0 * (o.orientation.y ** 2 + o.orientation.z ** 2))
        return o.position.x, o.position.y, yaw

    def standoff_for(self, target: tuple[float, float]) -> tuple[float, float] | None:
        """EXP_NAV_031: the stand-off point for a goal whose traversability cell is lethal, else None."""
        grid = self.traversability
        if grid is None or self.standoff_m <= 0.0:
            return None
        rover = None
        with self.lock:
            if self.fresh("pose") and self.pose.header.frame_id == "map":
                p = self.pose.pose.pose.position
                rover = (p.x, p.y)
        try:
            return commands.impassable_goal_standoff(self.grid_origin(grid), grid.info.resolution, grid.info.width,
                                                     grid.info.height, grid.data, target, rover, self.standoff_m,
                                                     self.standoff_search_m, self.standoff_free_m)
        except Exception as exc:  # noqa: BLE001 - never block a mission on the stand-off search
            self.get_logger().warn(f"stand-off search failed ({exc}); sending the goal as given")
            return None

    def on_goal_response(self, mission: dict, seq: int, future):
        handle = future.result()
        # "running": the goal re-sent after the stand-off point (EXP_NAV_031) or a corridor waypoint
        if mission is not self.mission or mission["state"] not in ("created", "running") or seq != mission["seq"]:
            if handle is not None and handle.accepted:
                handle.cancel_goal_async()  # stopped or replaced before Nav2 answered
            return
        if handle is None or not handle.accepted:
            self.set_mission("failed", "Nav2 rejected the goal", commands.ERR_NAV2_REJECTED)
            return
        mission["goal"] = handle
        if mission["state"] == "created":
            self.set_mission("accepted", mission["detail"])
            self.set_mission("running", mission["detail"])
        handle.get_result_async().add_done_callback(lambda f: self.on_result(mission, seq, f))

    def on_feedback(self, mission: dict, seq: int, feedback_msg):
        if mission is not self.mission or not self.mission_active() or seq != mission["seq"]:
            return
        remaining = float(feedback_msg.feedback.distance_remaining)
        if remaining > 0.0 and mission["via"] is not None and mission["nav"] is not None:
            # to the corridor waypoint, then (straight-line) on to the goal
            remaining += math.hypot(mission["nav"][0] - mission["via"][0], mission["nav"][1] - mission["via"][1])
        if remaining > 0.0:
            mission["initial_m"] = max(mission["initial_m"] or 0.0, remaining)
        mission["progress"] = commands.progress_percent(mission["initial_m"], remaining)

    def on_result(self, mission: dict, seq: int, future):
        if mission is not self.mission or not self.mission_active():
            return  # already stopped/replaced: that state was published then
        if seq != mission["seq"]:
            return  # a goal Nav2 preempted for a corridor waypoint (or the goal after it)
        status = future.result().status
        if mission["via"] is not None:
            # A corridor waypoint: reached or not, the mission's own goal comes next; the plan is checked again from
            # here. A waypoint Nav2 could not reach ends the corridor help for this mission (old behaviour).
            mission["last_via"], mission["via"] = mission["via"], None
            if status != GoalStatus.STATUS_SUCCEEDED:
                mission["vias"] = self.corridor_max
                self.get_logger().warn(f"mission {mission['id']}: corridor waypoint not reached "
                                       f"(Nav2 status {status}); going on to the goal")
            self.send_nav_goal(mission, *mission["nav"])
            return
        if status == GoalStatus.STATUS_SUCCEEDED and mission.get("standoff") is not None:
            # EXP_NAV_031: at the stand-off point. If the goal is passable when seen from here, go on to it once;
            # otherwise the mission ends as before (GOAL_NOT_TRAVERSABLE), with room to turn for the next one.
            target, standoff = mission["target"], mission["standoff"]
            mission["standoff"] = None
            value = self.goal_value(target)
            if value is not None and 0 <= value < commands.GRID_LETHAL:
                self.get_logger().info(f"mission {mission['id']}: goal passable from the stand-off point; going on")
                self.send_nav_goal(mission, target[0], target[1],
                                   math.atan2(target[1] - standoff[1], target[0] - standoff[0]))
                return
            code, detail = self.abort_reason(target)
            if code == commands.ERR_GOAL_NOT_TRAVERSABLE:
                detail = detail.replace("the rover drove as close as it could",
                                        "the rover stopped at a stand-off point with room to turn")
            self.set_mission("failed", detail, code)
        elif status == GoalStatus.STATUS_SUCCEEDED:
            self.set_mission("completed", "Target reached", progress=100.0)
        elif status == GoalStatus.STATUS_CANCELED:
            self.set_mission("cancelled", "Nav2 goal cancelled")
        else:
            code, detail = self.abort_reason(mission["target"])
            self.get_logger().warn(f"mission {mission['id']}: Nav2 status {status}, {code}: {detail}")
            self.set_mission("failed", detail, code)

    def goal_value(self, target: tuple[float, float]) -> int | None:
        grid = self.traversability
        if grid is None:
            return None
        return commands.grid_value(self.grid_origin(grid), grid.info.resolution, grid.info.width, grid.info.height,
                                   grid.data, target[0], target[1])

    def abort_reason(self, target: tuple[float, float]) -> tuple[str, str]:
        """ADR 2026-12-03: why Nav2 gave up, from the traversability grid at the goal and the rover pose."""
        grid = self.traversability
        value = self.goal_value(target)
        distance = None
        with self.lock:
            if self.fresh("pose") and self.pose.header.frame_id == "map":
                p = self.pose.pose.pose.position
                distance = math.hypot(p.x - target[0], p.y - target[1])
        return commands.nav_abort_reason(grid is not None, value, distance)

    # ---------- MQTT callbacks (paho network thread) ----------

    def on_message(self, _client, _userdata, msg):
        item = self.intake.parse(msg.topic, msg.payload, bool(msg.retain))
        if item is not None:
            self.inbox.put(item)

    def on_connect(self, client, _userdata, _flags, rc, *_):
        if rc != 0:
            self.get_logger().error(f"MQTT connect failed: rc={rc}")
            return
        self.connected = True
        self.last_status = None  # republish retained state right away
        self.resync.set()  # and the mission's (refresh_retained, ROS thread)
        for path in self.intake.paths():
            client.subscribe(path, qos=1)
        self.get_logger().info(
            f"MQTT connected; telemetry and commands for rover '{self.rover_id}' "
            f"(home {'not configured' if self.home is None else self.home})"
        )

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
    client.on_message = node.on_message
    node.get_logger().info(
        f"MQTT contract {contract.contract_version}, broker {host}:{port}, rover '{rover_id}', mode {runtime_mode}"
    )
    # R12: paho doubles the reconnect wait up to 120 s by default, so after a long broker outage
    # the Gateway could stay away for up to two minutes once the broker is back; cap it.
    client.reconnect_delay_set(min_delay=1, max_delay=RECONNECT_MAX_DELAY_S)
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
