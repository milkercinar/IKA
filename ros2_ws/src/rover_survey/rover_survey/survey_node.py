"""SurveyArea orchestrator (MVP R13 slice 1, simulation).

Action server `survey_area` (rover_interfaces/action/SurveyArea; the name
follows the Nav2 convention of the registered action type, like
navigate_to_pose). It validates the local-map polygon, plans boustrophedon
lanes from the recorded policy, drives them with Nav2 NavigateToPose (the
normal safe command chain) and turns detector samples into evidence:

  /sensors/ground_detector/reading + TF map->ground_detector_link
      -> /mapping/survey_state  (SurveyGrid, evidence, not a clearance certificate)
      -> /mission/survey_status (SurveyStatus: phase, progress, areas, code)
      -> /navigation/survey_route (Path: planned lanes, candidate route only)

A sample makes cells scanned_no_indication only if detector health, signal
quality, reading age, map pose, speed and detector height all pass the policy;
otherwise the cells it touches can only become degraded_scan.

Driving (R13 slices 2a/2b): each lane is split at lethal traversability cells
just before it is driven (the far side of an obstacle from the other lane end);
past the last turn-free pose a straight probe (Nav2 FollowPath) reaches the
obstacle and the rover backs out (backup) only over ground it just scanned.
After the lanes, a hole pass (BA*-style) revisits reachable unknown cells with
probes from turn-free approach poses. Survey goals use a precise Nav2 goal
checker and a recovery tree without in-place spins. A goal that times out or
stops making progress (simulation time) is given up.

Result: completed when every reachable cell was visited under the policy
(obstacle cells and cells no footprint-clear pose can put under the detector
are reported as unreachable), partial when cells stay unknown above the policy
share or a probe failed (route-unreachable). Not implemented yet: pivot-sweep
accounting (R13 acceptance 3), hazard keep-out/replanning (R14), map
save/restore.
"""

from __future__ import annotations

from collections import Counter, deque
import math
import os
from pathlib import Path as FsPath
import threading
import time

from ament_index_python.packages import get_package_share_directory
from builtin_interfaces.msg import Duration
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from nav2_msgs.action import BackUp, FollowPath, NavigateToPose, Spin
from nav2_msgs.msg import CostmapFilterInfo
from nav_msgs.msg import OccupancyGrid, Odometry, Path
from sensor_msgs.msg import BatteryState
import numpy as np
import rclpy
from rclpy.action import ActionClient, ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from rover_interfaces.action import SurveyArea
from rover_interfaces.msg import (GroundAnomaly, GroundAnomalyArray, GroundDetectorReading, HazardZone,
                                  HazardZoneArray, SurveyGrid, SurveyStatus)
from std_srvs.srv import Trigger
from tf2_ros import Buffer, TransformListener
import yaml

from rover_survey import coverage
from rover_survey.anomaly import EVIDENCE_SOURCE, AnomalyClusterer, AnomalyPolicy
from rover_survey.coverage import Body, EvidenceGrid, Policy, Sample

SENSOR_STREAM = QoSProfile(depth=5, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.BEST_EFFORT,
                           durability=DurabilityPolicy.VOLATILE)
STATE_RELIABLE = QoSProfile(depth=10, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                            durability=DurabilityPolicy.VOLATILE)
MAP_LATCHED = QoSProfile(depth=1, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                         durability=DurabilityPolicy.TRANSIENT_LOCAL)


TRANSIT_MASK_TOPIC = "/rover_survey/transit_cost_mask"
TRANSIT_INFO_TOPIC = "/rover_survey/costmap_filter_info"
DETECTOR_SILENT = "no detector readings"
ERR_BATTERY_LOW = "BATTERY_LOW"  # R12: survey refused at the battery warning level
BREADCRUMB_STEP_M = 0.25  # spacing of the recorded own path (battery retreat)
PROBE_TRACE_STEP_M = 0.05  # spacing of a probe's recorded own track (retrace back-out)
RETRACE_CONTROLLER = "RetreatPath"  # nav2_simulation.yaml: RPP that reverses along a given path
RETRACE_MIN_GAIN_M = 0.2  # a retrace back-out must reach this much further than the straight plan
# EXP_SURVEY_014: a straight probe is ended once it has gained less than PROBE_STALL_M
# along its line within PROBE_STALL_S (simulation time). Stopped at an obstacle (the map
# gate in rover_vehicle zeroes forward motion only) the follower keeps turning the hull,
# and an in-place turn counts as Nav2 progress, so the probe waited ~15 s while the hull
# turned 22.8 deg about its nose; beside its own strip no back-out stayed on scanned
# ground or its own track (EXP_SURVEY_012 run 4, 'reverse_refused'). A heading limit
# instead (EXP_SURVEY_013, 5 deg) ended three of four probes at their tip. The slowest
# regulated speed is 0.1 m/s (0.2 halved), 0.15 m per window. Placeholders, not tuned.
PROBE_STALL_S = 1.5
PROBE_STALL_M = 0.05
# Outcomes that end the current drive and the survey's lane/probe loops (stop_code handles them).
STOP_OUTCOMES = ("cancelled", "detector_failed", "battery_critical")


def rounded(legs) -> list:
    """Route legs compared at centimetre level (a tiny map update is not a new route)."""
    return np.round(np.array(legs, dtype=float), 2).tolist()


def yaw_of(q) -> float:
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class SurveyNode(Node):
    def __init__(self, **kwargs):
        super().__init__("survey_manager", **kwargs)
        share = FsPath(get_package_share_directory("rover_survey"))
        policy_file = self.declare_parameter("policy_file", str(share / "config" / "survey_simulation.yaml")).value
        dimensions_file = self.declare_parameter("dimensions_file", "").value
        raw = yaml.safe_load(FsPath(policy_file).read_text(encoding="utf-8"))
        self.policy = Policy.from_dict(raw)
        self.max_unknown_fraction = float(raw["completion"]["max_unknown_fraction"])
        holes = raw["holes"]
        self.hole_rounds = int(holes["max_rounds"])
        self.keepout_reaction_s = float(raw["keepout"]["reaction_s"])
        self.extra_hole_rounds = int(raw["keepout"]["extra_hole_rounds"])
        self.zone_replan_growth_m = float(raw["keepout"]["replan_growth_m"])
        transit = raw["transit"]
        self.transit_cost = int(transit["unscanned_cost"])
        self.transit_settle_s = float(transit["settle_s"])
        if not 0 <= self.transit_cost < 100:
            raise RuntimeError("transit.unscanned_cost must stay in [0, 100): unscanned ground stays passable")
        self.probe_speed = float(holes["probe_speed_mps"])
        self.skip_budget_share = float(holes["skip_budget_of_unknown_limit"])
        if self.probe_speed >= self.policy.max_speed_mps:
            raise RuntimeError("holes.probe_speed_mps must stay below sample_validity.max_speed_mps")
        self.survey_tree = str(share / "behavior_trees" / "survey_navigate_to_pose.xml")
        watch_cfg = raw["detector_watch"]
        self.fail_streak = int(watch_cfg["fail_streak"])
        self.recover_streak = int(watch_cfg["recover_streak"])
        self.detector_wait = float(watch_cfg["wait_s"])
        # R12: a detector that stops publishing gives no invalid samples either; silence
        # longer than silence_s (sim) counts as failing (EXP_SURVEY_007).
        self.detector_silence = float(watch_cfg["silence_s"])
        self.last_reading_at = 0.0  # sim seconds of the last reading this survey (or its start)
        self.detector_stopped_survey = False
        # R12 low battery (ADR 2026-11-24, owner decision C + A's warning; simulation placeholders).
        battery_cfg = raw["battery"]
        self.battery_warning = float(battery_cfg["warning_pct"])
        self.battery_critical_pct = float(battery_cfg["critical_pct"])
        if not 0.0 < self.battery_critical_pct < self.battery_warning <= 100.0:
            raise RuntimeError("battery: need 0 < critical_pct < warning_pct <= 100")
        self.battery_pct: float | None = None  # unknown until /vehicle/battery reports a present pack
        self.battery_warned = False
        self.battery_stopped_survey = False
        self.retreating = False  # the battery retreat ignores the detector and battery stops
        self.breadcrumbs: list[tuple[float, float]] = []  # the body's own path this survey
        # Readings become evidence only while a survey runs (start checks passed, not finished).
        # Before (R12 EXP_SURVEY_008 b1) a refused survey recorded 0.08 m2 and a finished survey's
        # grid kept growing from readings during later drives, unlike its result and map archive.
        self.accepting = False
        self.map_odom_max_age = float(raw["sample_validity"]["map_odom_max_age_s"])
        nav = raw["navigation"]
        self.goal_timeout_base = float(nav["goal_timeout_base_s"])
        self.goal_timeout_per_m = float(nav["goal_timeout_per_m_s"])
        self.stuck_window = float(nav["stuck_window_s"])
        self.stuck_progress = float(nav["stuck_progress_m"])
        # Beyond this lateral offset from a probe line (well past the 0.1 m precise goal
        # tolerance) the probe runs from where the rover stands instead.
        self.probe_line_tolerance = 0.25
        # Within the precise goal tolerance the probe runs parallel to its line through
        # the rover: steering the last few centimetres onto the line turned a 0.15 m probe
        # 7.5 deg off it, and the straight back-out then left the scanned strip
        # (EXP_TERRAIN_NAT_022 B, test_sim_survey r13-pillar 'reverse_refused').
        self.probe_parallel_tolerance = 0.10
        if not dimensions_file:
            raise RuntimeError("dimensions_file (sandbox_dimensions.yaml) is required for the footprint")
        dims = yaml.safe_load(FsPath(dimensions_file).read_text(encoding="utf-8"))
        self.base_height = float(dims["tracked_base"]["base_link_height_above_ground_m"])
        self.body = Body.from_footprint(dims["base_envelope"]["navigation_footprint_xy_m"])
        # Room an in-place turn needs at a survey goal (lane ends, probe approaches), checked
        # while driving there: one sampling step inside the planners' disc, so every pose
        # they planned passes it (still above the Nav2 need: padded turn radius + goal
        # tolerance, 0.996 + 0.1 m in simulation).
        self.turn_disc = coverage.disc_local_points(coverage.turn_radius_for(self.policy, self.body) - 0.1)
        offset = float(dims["sensor_mounts"]["ground_detector_link"]["xyz"][0])
        if abs(offset - self.policy.detector_offset_m) > 0.05:
            raise RuntimeError(f"policy detector offset {self.policy.detector_offset_m} != mount {offset}")

        self.group = ReentrantCallbackGroup()
        self.lock = threading.Lock()
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.traversability: OccupancyGrid | None = None
        self.costmap: OccupancyGrid | None = None
        self.costmap_seen: np.ndarray | None = None  # lethal cells ever seen in the costmap (static world)
        self.speed = 0.0
        self.grid: EvidenceGrid | None = None
        self.mission_id = ""
        self.phase = "created"
        self.detail = ""
        self.completion_code = ""
        self.samples = {"valid": 0, "invalid": 0, "indication": 0}
        self.invalid_reasons: dict[str, int] = {}
        self.activity = "idle"  # what the rover is doing (for body-on-unscanned-ground diagnosis)

        self.create_subscription(GroundDetectorReading, "/sensors/ground_detector/reading", self.on_reading,
                                 SENSOR_STREAM, callback_group=self.group)
        self.create_subscription(OccupancyGrid, "/mapping/traversability", self.on_traversability, MAP_LATCHED,
                                 callback_group=self.group)
        # Nav2's own view (traversability + LiDAR obstacle layer): its behaviors refuse
        # to move once the footprint touches one of these lethal cells (EXP_SURVEY_003).
        self.create_subscription(OccupancyGrid, "/global_costmap/costmap", self.on_costmap, MAP_LATCHED,
                                 callback_group=self.group)
        # R14: suspected-hazard keep-out zones (any anomaly producer -> rover_hazard).
        self.zone_polygons: list[list[tuple[float, float]]] = []
        self.zones_acted: list[list[tuple[float, float]]] = []  # polygons the last replan was triggered for
        self.zones_version = 0  # replan trigger: a new zone or one grown by > replan_growth_m
        self.zones_seen = 0  # any change (keep-out time marking)
        self.zones_marked = 0
        self.escaping_forward = False
        # The body's poses while a probe drives forward (account_body), for a back-out
        # along that own track when a straight one is refused (EXP_SURVEY_012).
        self.probe_trace: list | None = None
        self.create_subscription(HazardZoneArray, "/mapping/hazard_zones", self.on_zones, MAP_LATCHED,
                                 callback_group=self.group)
        # R14 stand-in anomaly producer until the AI node (B4) exists; see rover_survey.anomaly.
        self.anomaly_baseline = bool(self.declare_parameter("anomaly_baseline", False).value)
        self.clusterer = AnomalyClusterer(AnomalyPolicy.from_dict(raw["anomaly_baseline"],
                                                                  self.policy.indication_threshold))
        self.anomaly_pub = (self.create_publisher(GroundAnomalyArray, "/perception/ground_anomalies", STATE_RELIABLE)
                            if self.anomaly_baseline else None)
        self.create_subscription(Odometry, "/localization/odometry", self.on_odometry, STATE_RELIABLE,
                                 callback_group=self.group)
        # R12: lio_map_bridge keeps re-stamping the held map -> odom while GLIM is silent, so
        # the age of the map pose is the stamp of the last accepted correction (/localization/pose).
        self.last_localization: float | None = None  # sim seconds
        self.localization_age_max = 0.0  # largest age seen at a reading this survey (diagnosis)
        self.last_invalid_reason = ""
        self.create_subscription(PoseWithCovarianceStamped, "/localization/pose", self.on_localization,
                                 STATE_RELIABLE, callback_group=self.group)
        self.create_subscription(BatteryState, "/vehicle/battery", self.on_battery, STATE_RELIABLE,
                                 callback_group=self.group)
        self.grid_pub = self.create_publisher(SurveyGrid, "/mapping/survey_state", MAP_LATCHED)
        self.status_pub = self.create_publisher(SurveyStatus, "/mission/survey_status", STATE_RELIABLE)
        self.route_pub = self.create_publisher(Path, "/navigation/survey_route", STATE_RELIABLE)
        # Private Nav2 KeepoutFilter input (global costmap only): transits avoid
        # unverified polygon ground (ADR R13 transit cost; topic_contract /rover_survey).
        self.transit_mask_pub = self.create_publisher(OccupancyGrid, TRANSIT_MASK_TOPIC, MAP_LATCHED)
        self.transit_info_pub = self.create_publisher(CostmapFilterInfo, TRANSIT_INFO_TOPIC, MAP_LATCHED)
        self.transit_mask_sent: bytes | None = None
        self.navigate = ActionClient(self, NavigateToPose, "navigate_to_pose", callback_group=self.group)
        self.backup = ActionClient(self, BackUp, "backup", callback_group=self.group)
        self.spin = ActionClient(self, Spin, "spin", callback_group=self.group)
        # Straight probes are followed closed-loop by the Nav2 controller (heading is
        # corrected); open-loop drive_on_heading drifted 0.09 rad over 3.5 m on the tracks and
        # put a corner next to the pillar (EXP_SURVEY_003 attempt 7).
        self.follow_path = ActionClient(self, FollowPath, "follow_path", callback_group=self.group)
        self.nav2_active = self.create_client(Trigger, "/lifecycle_manager_navigation/is_active", callback_group=self.group)
        self.server = ActionServer(
            self, SurveyArea, "survey_area", self.execute, callback_group=self.group,
            goal_callback=self.on_goal, cancel_callback=lambda _h: CancelResponse.ACCEPT,
        )
        self.create_timer(1.0, self.publish_state, callback_group=self.group)
        info = CostmapFilterInfo()
        info.header.frame_id = "map"
        info.header.stamp = self.get_clock().now().to_msg()
        info.type, info.filter_mask_topic, info.base, info.multiplier = 0, TRANSIT_MASK_TOPIC, 0.0, 1.0
        self.transit_info_pub.publish(info)
        self.set_transit_cost(False)
        # Readings wait until TF has caught up with their stamp (the EKF odom TF
        # is published a little after the reading), then use the pose at that stamp.
        self.pending: deque = deque(maxlen=200)
        # Recent detector sample validity: the hole pass only revisits ground while the
        # detector gives valid samples (EXP_SURVEY_004); otherwise it stops with a reason.
        self.recent_valid: deque = deque(maxlen=20)
        self.create_timer(0.1, self.process_readings, callback_group=self.group)
        # R13 acceptance 3: where the body goes onto ground not yet validly scanned.
        self.create_timer(0.2, self.account_body, callback_group=self.group)
        self.get_logger().info(f"survey_area ready, policy {self.policy.version}, "
                               f"swath {self.policy.swath_m} m, lanes {self.policy.lane_spacing_m:.2f} m apart")

    # ---------- inputs ----------

    def on_traversability(self, msg: OccupancyGrid):
        if msg.header.frame_id == "map":
            self.traversability = msg

    def on_costmap(self, msg: OccupancyGrid):
        """Remember every lethal costmap cell: the LiDAR layer drops a small rock again once
        the rover drives away (raytrace clearing), and a probe planned then ran into it
        (EXP_SURVEY_003 attempt 10). The simulated world is static."""
        if msg.header.frame_id != "map":
            return
        lethal = np.asarray(msg.data, dtype=np.int16).reshape(msg.info.height, msg.info.width) >= 100
        old = self.costmap
        same = (old is not None and self.costmap_seen is not None and old.info.width == msg.info.width
                and old.info.height == msg.info.height and old.info.resolution == msg.info.resolution
                and old.info.origin.position.x == msg.info.origin.position.x
                and old.info.origin.position.y == msg.info.origin.position.y)
        if same:
            seen = self.costmap_seen | lethal
        else:
            # The global costmap grows with the map: carry what was seen over to the new
            # grid (a reset forgot a rock the LiDAR layer had cleared again).
            seen = lethal | coverage.regrid_mask(
                None if old is None else self.costmap_seen,
                None if old is None else (old.info.origin.position.x, old.info.origin.position.y,
                                          old.info.resolution),
                (msg.info.origin.position.x, msg.info.origin.position.y, msg.info.resolution), lethal.shape)
        self.costmap_seen = seen
        self.costmap = msg

    def on_zones(self, msg: HazardZoneArray):
        if msg.header.frame_id != "map":
            return
        keep_out = (HazardZone.SUSPECTED_HAZARD, HazardZone.AUTHORITY_CONFIRMED_HAZARD)
        polygons = [[(p.x, p.y) for p in z.boundary.points] for z in msg.zones
                    if z.classification in keep_out and len(z.boundary.points) >= 3]
        if polygons == self.zone_polygons:
            return
        growth = coverage.polygon_growth_m(polygons, self.zones_acted)
        with self.lock:
            self.zone_polygons = polygons
            self.zones_seen += 1
            if growth > self.zone_replan_growth_m:
                # A refinement within the tolerance only updates planning and accounting;
                # Nav2's keep-out mask follows every update on its own.
                self.zones_acted = polygons
                self.zones_version += 1
        if growth > self.zone_replan_growth_m:
            grown = "new" if math.isinf(growth) else f"grown {growth:.2f} m"
            self.get_logger().info(f"survey {self.mission_id}: {len(polygons)} suspected-hazard keep-out zone(s) "
                                   f"({grown}): replanning")

    def publish_anomalies(self, stamp: Time):
        out = GroundAnomalyArray()
        out.header.frame_id, out.header.stamp = "map", stamp.to_msg()
        for a in self.clusterer.anomalies():
            m = GroundAnomaly()
            m.header = out.header
            m.anomaly_id = a.anomaly_id
            m.position.x, m.position.y = a.x, a.y
            m.position_uncertainty_m = float(a.uncertainty_m)
            m.confidence = float(a.confidence)
            m.normalized_signal_peak = float(a.peak)
            m.detector_id = "ground_detector_0"
            m.evidence_source = EVIDENCE_SOURCE
            m.observation_count = a.observations
            out.anomalies.append(m)
        self.anomaly_pub.publish(out)

    def classify_unreachable(self):
        """Lethal terrain -> obstacle, keep-out zones -> keepout (caller holds the lock)."""
        self.grid.set_unreachable_from(self.lethal_terrain)
        self.grid.set_keepout_from(self.in_zones)

    def in_zones(self, xs, ys) -> np.ndarray:
        xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
        out = np.zeros(xs.shape, dtype=bool)
        for polygon in self.zone_polygons:
            out |= coverage.points_in_polygon(xs, ys, polygon)
        return out

    def on_localization(self, msg: PoseWithCovarianceStamped):
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        if self.last_localization is None or stamp > self.last_localization:
            self.last_localization = stamp

    def localization_current(self, stamp: Time) -> bool:
        """The last accepted map correction is at most map_odom_max_age_s older than the reading."""
        if self.last_localization is None:
            return False
        age = stamp.nanoseconds * 1e-9 - self.last_localization
        self.localization_age_max = max(self.localization_age_max, age)
        return age <= self.map_odom_max_age

    def on_odometry(self, msg: Odometry):
        self.speed = math.hypot(msg.twist.twist.linear.x, msg.twist.twist.linear.y)

    def detector_height(self, stamp: Time):
        """(pose_ok, x, y, height above the track contact plane) of the detector in map.

        odom -> ground_detector_link / base_link at the reading stamp (EKF, current),
        composed with the newest map -> odom (it changes slowly). A map -> odom transform
        older than map_odom_max_age_s makes the pose invalid; lio_map_bridge re-stamps
        the held correction, so whether localization is current is checked separately
        (localization_current, R12).
        """
        try:
            det = self.tf_buffer.lookup_transform("odom", "ground_detector_link", stamp)
            base = self.tf_buffer.lookup_transform("odom", "base_link", stamp)
            map_odom = self.tf_buffer.lookup_transform("map", "odom", Time())
        except Exception:  # noqa: BLE001 - any TF failure means no pose
            return False, 0.0, 0.0, None
        age = (stamp - Time.from_msg(map_odom.header.stamp, clock_type=stamp.clock_type)).nanoseconds * 1e-9
        if abs(age) > self.map_odom_max_age:
            return False, 0.0, 0.0, None
        d, b = det.transform.translation, base.transform.translation
        q, o = map_odom.transform.rotation, map_odom.transform.translation
        yaw = yaw_of(q)  # map -> odom is a planar correction (roll/pitch ~0)
        x = o.x + math.cos(yaw) * d.x - math.sin(yaw) * d.y
        y = o.y + math.sin(yaw) * d.x + math.cos(yaw) * d.y
        return True, x, y, d.z - (b.z - self.base_height)

    def on_reading(self, msg: GroundDetectorReading):
        if self.grid is None or not self.accepting:
            return
        self.last_reading_at = self.sim_now()
        stamp = Time.from_msg(msg.header.stamp, clock_type=self.get_clock().clock_type)
        age = (self.get_clock().now() - stamp).nanoseconds * 1e-9  # staleness at arrival
        self.pending.append((msg, stamp, age))

    def process_readings(self):
        now = self.get_clock().now()
        while self.pending:
            msg, stamp, age = self.pending[0]
            ready = self.tf_buffer.can_transform("odom", "base_link", stamp)
            waited = (now - stamp).nanoseconds * 1e-9
            if not ready and waited < self.policy.max_reading_age_s:
                return  # TF not there yet; try again on the next tick
            self.pending.popleft()
            self.add_reading(msg, stamp, age)

    def add_reading(self, msg: GroundDetectorReading, stamp: Time, age: float):
        with self.lock:
            grid = self.grid
        if grid is None or not self.accepting:
            return
        pose_ok, x, y, height = self.detector_height(stamp)
        localization_ok = self.localization_current(stamp)
        sample = Sample(
            localization_ok=localization_ok,
            quality=float(msg.signal_quality),
            health_ok=msg.health == GroundDetectorReading.HEALTH_OK,
            age_s=age,
            speed_mps=self.speed,
            height_m=height,
            pose_ok=pose_ok,
            signal=float(msg.normalized_signal),
        )
        valid, reason = coverage.sample_validity(sample, self.policy)
        indication = valid and sample.signal >= self.policy.indication_threshold
        self.recent_valid.append(valid)
        if not valid:
            self.last_invalid_reason = reason
        if not pose_ok or not localization_ok:
            with self.lock:  # no (trustworthy) place to put the evidence
                self.invalid_reasons[reason] = self.invalid_reasons.get(reason, 0) + 1
            return
        with self.lock:
            if self.grid is not grid:
                return
            grid.add_sample(x, y, valid, indication)
            anomaly = self.clusterer.add(x, y, sample.signal, valid) if self.anomaly_pub is not None else None
            self.samples["valid" if valid else "invalid"] += 1
            if indication:
                self.samples["indication"] += 1
            if not valid:
                self.invalid_reasons[reason] = self.invalid_reasons.get(reason, 0) + 1
        if anomaly is not None:
            self.publish_anomalies(stamp)

    def account_body(self):
        if self.grid is None or self.phase not in ("surveying", "replanning"):
            return
        pose = self.rover_pose()
        if pose is None:
            return
        now = self.sim_now()
        with self.lock:
            if self.grid is None:
                return
            if self.zones_marked != self.zones_seen:
                self.zones_marked = self.zones_seen
                self.grid.mark_zone_time(self.in_zones, now)
            self.grid.track_body(pose, self.body)
            if self.probe_trace is not None:
                last = self.probe_trace[-1] if self.probe_trace else None
                if (last is None or math.dist(last[:2], pose[:2]) >= PROBE_TRACE_STEP_M
                        or abs(math.atan2(math.sin(pose[2] - last[2]), math.cos(pose[2] - last[2]))) >= 0.05):
                    self.probe_trace.append(tuple(pose))
            if not self.breadcrumbs or math.dist(self.breadcrumbs[-1], pose[:2]) >= BREADCRUMB_STEP_M:
                self.breadcrumbs.append((pose[0], pose[1]))
            in_zone = self.grid.body_in_keepout(pose, self.body, now, self.keepout_reaction_s)
            # Backing out of a fresh zone is the reaction itself, not survey motion.
            # A forward escape is survey motion (detector leading) and counts.
            counted = self.phase == "surveying" or self.escaping_forward
            entered = self.grid.body_entered(pose, self.body) if counted else 0
        if in_zone:
            self.get_logger().warn(f"survey {self.mission_id}: body in a keep-out zone ({in_zone} cell(s)) "
                                   f"{self.keepout_reaction_s:.0f} s after it was published, at "
                                   f"({pose[0]:.2f}, {pose[1]:.2f}) during {self.activity}")
        if entered:
            self.get_logger().info(f"survey {self.mission_id}: body entered {entered} unscanned cell(s) at "
                                   f"({pose[0]:.2f}, {pose[1]:.2f}, {math.degrees(pose[2]):.0f} deg) during "
                                   f"{self.activity}")

    # ---------- outputs ----------

    def status_msg(self) -> SurveyStatus:
        msg = SurveyStatus()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "map"
        msg.mission_id, msg.phase, msg.detail = self.mission_id, self.phase, self.detail
        msg.completion_code = self.completion_code
        if self.grid is not None:
            a = self.grid.areas()
            msg.progress_percent = 100.0 if self.phase == "completed" else self.grid.progress()
            msg.requested_area_m2, msg.reachable_area_m2 = a["requested"], a["reachable"]
            msg.valid_scanned_area_m2, msg.degraded_area_m2 = a["valid_scanned"], a["degraded"]
            msg.unknown_area_m2, msg.unreachable_area_m2 = a["unknown"], a["unreachable"]
            msg.suspected_hazard_count = self.grid.suspected_clusters()
        return msg

    def publish_state(self):
        with self.lock:
            if self.grid is None:
                return
            grid = SurveyGrid()
            grid.header.stamp = self.get_clock().now().to_msg()
            grid.header.frame_id = "map"
            grid.info.resolution = float(self.grid.res)
            grid.info.width, grid.info.height = self.grid.width, self.grid.height
            grid.info.origin.position.x, grid.info.origin.position.y = float(self.grid.x0), float(self.grid.y0)
            grid.info.origin.orientation.w = 1.0
            grid.cells = self.grid.cells_for_message()
            grid.policy_version = self.policy.version
            status = self.status_msg()
        self.grid_pub.publish(grid)
        self.status_pub.publish(status)

    def publish_route(self, legs):
        """legs: (start, end) pose pairs, drawn in order (lane pieces, probe tracks)."""
        path = Path()
        path.header.stamp = self.get_clock().now().to_msg()
        path.header.frame_id = "map"
        for start, end in legs:
            for x, y, yaw in (start, end):
                pose = PoseStamped()
                pose.header = path.header
                pose.pose.position.x, pose.pose.position.y = x, y
                pose.pose.orientation.z, pose.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
                path.poses.append(pose)
        self.route_pub.publish(path)

    # ---------- action ----------

    def on_goal(self, goal: SurveyArea.Goal):
        poly = [(p.x, p.y) for p in goal.boundary.points]
        problem = coverage.validate_polygon(poly, goal.header.frame_id, self.policy)
        if problem:
            self.get_logger().warn(f"survey {goal.mission_id} rejected: {problem[1]} ({problem[0]})")
            return GoalResponse.REJECT
        if not goal.mission_id:
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    @staticmethod
    def _lethal_in(grid: OccupancyGrid | None, xs: np.ndarray, ys: np.ndarray, mask: np.ndarray | None = None):
        out = np.zeros(np.shape(xs), dtype=bool)
        if grid is None:
            return out
        info = grid.info
        ix = np.floor((xs - info.origin.position.x) / info.resolution).astype(int)
        iy = np.floor((ys - info.origin.position.y) / info.resolution).astype(int)
        ok = (ix >= 0) & (iy >= 0) & (ix < info.width) & (iy < info.height)
        if mask is None:
            mask = np.asarray(grid.data, dtype=np.int16).reshape(info.height, info.width) >= 100
        out[ok] = mask[iy[ok], ix[ok]]
        return out

    def lethal(self, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
        """Planning obstacles: lethal terrain plus suspected-hazard keep-out zones (R14)."""
        return self.lethal_terrain(xs, ys) | self.in_zones(xs, ys)

    def lethal_terrain(self, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
        """Lethal terrain in the newest maps (terrain_snapshot)."""
        return self.terrain_snapshot()(xs, ys)

    def planning_maps(self):
        """(lethal, terrain) over one snapshot of the maps (caller holds the lock).

        The costmap arrives on another thread. Rule 7 compares a plan with and
        without the zones; a costmap message between the two would let a cell flip
        for a reason other than the zones and be reported 'reachable only through a
        keep-out zone'. One snapshot is also cheaper (one traversability decode)."""
        terrain = self.terrain_snapshot()
        polygons = list(self.zone_polygons)

        def lethal(xs, ys):
            xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
            out = terrain(xs, ys)
            for polygon in polygons:
                out |= coverage.points_in_polygon(xs, ys, polygon)
            return out

        return lethal, terrain

    def terrain_snapshot(self):
        """Lethal-terrain function over the current maps, frozen against later map messages.

        Obstacle/too steep in /mapping/traversability, or lethal in Nav2's global costmap.
        A small round rock is only one or two steep cells in the 2.5D map, but the
        LiDAR obstacle layer sees its whole surface; a probe planned against the
        traversability alone ended with the footprint on it and Nav2's backup
        refused to move (EXP_SURVEY_003 attempt 6). Inflated (inscribed) cells are
        not lethal here: the policy clearance is applied by the planner itself.
        """
        costmap, seen_cells = self.costmap, self.costmap_seen
        trav = self.traversability
        trav_cells = (None if trav is None else
                      np.asarray(trav.data, dtype=np.int16).reshape(trav.info.height, trav.info.width) >= 100)
        polygons = list(self.zone_polygons)
        near_m = self.body.turn_radius_m + 0.1

        def terrain(xs, ys):
            xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
            seen = self._lethal_in(costmap, xs, ys, seen_cells)
            if polygons and seen.any():
                # The global costmap also holds the hazard keep-out mask, inflated by the
                # footprint (rover_hazard; Nav2 does not inflate filters). Those cells are
                # zones, not terrain: the survey plans zones itself (footprint + clearance)
                # and must not count them twice (ADR R14 bölge maskesi şişirmesi).
                hit = np.flatnonzero(seen)
                near = coverage.near_polygons(xs.reshape(-1)[hit], ys.reshape(-1)[hit], polygons, near_m)
                flat = seen.reshape(-1)
                flat[hit[near]] = False
                seen = flat.reshape(seen.shape)
            return self._lethal_in(trav, xs, ys, trav_cells) | seen

        return terrain

    def rover_pose(self):
        try:
            tf = self.tf_buffer.lookup_transform("map", "base_link", Time())
        except Exception:  # noqa: BLE001
            return None
        t = tf.transform.translation
        return t.x, t.y, yaw_of(tf.transform.rotation)

    def rover_xy(self):
        pose = self.rover_pose()
        return None if pose is None else (pose[0], pose[1])

    def nav2_is_active(self, wait_s: float = 5.0) -> bool:
        """Nav2 lifecycle nodes active (an inactive bt_navigator rejects every goal)."""
        if not self.nav2_active.wait_for_service(timeout_sec=wait_s):
            return False
        future = self.nav2_active.call_async(Trigger.Request())
        deadline = time.monotonic() + wait_s
        while not future.done() and time.monotonic() < deadline:
            time.sleep(0.05)
        return future.done() and future.result() is not None and future.result().success

    def detector_silent(self) -> bool:
        """No detector reading for longer than detector_watch.silence_s (sim) during a survey."""
        return self.grid is not None and self.sim_now() - self.last_reading_at > self.detector_silence

    def detector_failing(self) -> bool:
        """The detector is silent, or the last fail_streak readings were all invalid samples."""
        if self.detector_silent():
            return True
        recent = list(self.recent_valid)[-self.fail_streak:]
        return len(recent) == self.fail_streak and not any(recent)

    def detector_recovered(self) -> bool:
        """recover_streak valid readings since the hold began, and the detector is not silent."""
        recent = list(self.recent_valid)[-self.recover_streak:]
        return not self.detector_silent() and len(recent) == self.recover_streak and all(recent)

    def wait_for_detector(self, handle) -> str:
        """Hold still until the detector gives valid samples again:
        'recovered' | 'failed' | 'cancelled' | 'battery_critical' (R12: the hold ends at the critical level)."""
        if self.detector_silent():
            # Readings from before the silence must not count as a recovery.
            self.recent_valid.clear()
        reason = DETECTOR_SILENT if self.detector_silent() else self.last_invalid_reason
        self.get_logger().warn(f"survey {self.mission_id}: no valid samples ({reason}), holding position")
        self.activity = "holding for the detector"
        start = self.sim_now()
        while self.sim_now() - start < self.detector_wait:
            if handle.is_cancel_requested or not rclpy.ok():
                return "cancelled"
            if self.battery_critical():
                return "battery_critical"
            if self.detector_recovered():
                self.get_logger().info(f"survey {self.mission_id}: detector valid again, resuming")
                return "recovered"
            time.sleep(0.2)
        return "failed"

    def invalid_cause(self) -> str:
        """Why the recent samples were not valid, for the survey detail (R12: localization named)."""
        if self.detector_silent():
            return "no detector readings (detector silent)"
        if self.last_invalid_reason == coverage.LOCALIZATION_NOT_CURRENT:
            return "map pose not current (localization lost)"
        return "detector samples not valid"

    def on_battery(self, msg: BatteryState):
        pct = None if math.isnan(msg.percentage) or not msg.present else 100.0 * float(msg.percentage)
        self.battery_pct = pct
        if pct is not None and pct <= self.battery_warning and self.grid is not None and not self.battery_warned:
            self.battery_warned = True
            self.get_logger().warn(f"survey {self.mission_id}: battery {pct:.0f}% at or below the "
                                   f"{self.battery_warning:.0f}% warning level; the survey goes on, new surveys are "
                                   f"refused, at {self.battery_critical_pct:.0f}% it stops and retraces its track")

    def battery_critical(self) -> bool:
        return (not self.retreating and self.battery_pct is not None
                and self.battery_pct <= self.battery_critical_pct)

    def retreat_to_start(self, handle) -> str:
        """Low battery (R12, owner decision C): back to the survey start along the body's own
        path only (FollowPath over the breadcrumbs in reverse), never across ground the body
        has not been on. Returns the text for the survey detail."""
        here = self.rover_pose()
        with self.lock:
            crumbs = list(self.breadcrumbs)
        if here is None or not crumbs:
            return "no own track to retrace, the rover holds where it stood"
        points = [(here[0], here[1])]
        for xy in reversed(crumbs):
            if math.dist(points[-1], xy) >= 0.05:
                points.append(xy)
        length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        if length < 0.3:
            return "already at the survey start"
        path = Path()
        path.header.frame_id = "map"
        path.header.stamp = self.get_clock().now().to_msg()
        for k, (x, y) in enumerate(points):
            a, b = (points[k], points[k + 1]) if k + 1 < len(points) else (points[k - 1], points[k])
            yaw = math.atan2(b[1] - a[1], b[0] - a[0])
            pose = PoseStamped()
            pose.header = path.header
            pose.pose.position.x, pose.pose.position.y = x, y
            pose.pose.orientation.z, pose.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
            path.poses.append(pose)
        goal = FollowPath.Goal()
        goal.path = path
        goal.controller_id = "FollowPath"
        goal.goal_checker_id = "general_goal_checker"
        if not self.follow_path.wait_for_server(timeout_sec=5.0):
            return "retreat not possible (no path follower), the rover holds where it stood"
        self.get_logger().warn(f"survey {self.mission_id}: battery {self.battery_pct:.0f}% at or below "
                               f"{self.battery_critical_pct:.0f}%: retracing {length:.1f} m of own track to the "
                               f"survey start ({crumbs[0][0]:.2f}, {crumbs[0][1]:.2f})")
        self.activity = "battery retreat"
        self.retreating = True
        try:
            sent = self.follow_path.send_goal_async(goal)
            while not sent.done():
                time.sleep(0.05)
            moving = sent.result()
            if moving is None or not moving.accepted:
                return "retreat refused by the path follower, the rover holds where it stood"
            tip = (crumbs[0][0], crumbs[0][1], math.atan2(points[-1][1] - points[-2][1],
                                                          points[-1][0] - points[-2][0]))
            outcome = self.watch(handle, moving, tip, {}, "battery retreat", length=length)
        finally:
            self.retreating = False
        end = self.rover_xy()
        left = math.dist(end, crumbs[0]) if end else float("nan")
        return (f"retraced own track towards the survey start ({length:.1f} m, {outcome}, "
                f"{left:.2f} m from the start)")

    def hold_label(self) -> str:
        """Goal-counter label for a survey stopped by an evidence hold (log only, R12)."""
        if self.detector_silent():
            return "detector_silent"
        if self.last_invalid_reason == coverage.LOCALIZATION_NOT_CURRENT:
            return "localization_lost"
        return "detector_failed"

    def detector_usable(self) -> bool:
        """At least half of the last readings were valid samples."""
        return len(self.recent_valid) >= 5 and sum(self.recent_valid) >= len(self.recent_valid) / 2

    def sim_now(self) -> float:
        return self.get_clock().now().nanoseconds * 1e-9

    def set_transit_cost(self, on: bool) -> None:
        """Publish the transit cost mask (unverified polygon ground costs more) or clear it.

        On for moves to a lane start or a probe approach, off while a lane is driven:
        Nav2 plans each lane piece too, and a cost on the lane's own unscanned band
        would bend the lane towards the scanned band beside it. A changed mask is given
        settle_s (simulation time) to reach the global costmap before the next goal."""
        with self.lock:
            grid = self.grid
            data = grid.transit_cost_mask(self.transit_cost) if (on and grid is not None and self.transit_cost) else None
            if data is None:
                width, height, x0, y0, res = 1, 1, 0.0, 0.0, self.policy.cell_m
                data = np.full((1, 1), -1, dtype=np.int8)
            else:
                width, height, x0, y0, res = grid.width, grid.height, grid.x0, grid.y0, grid.res
        packed = data.tobytes() + np.array([x0, y0, width, height], dtype=float).tobytes()
        if packed == self.transit_mask_sent:
            return
        msg = OccupancyGrid()
        msg.header.frame_id = "map"
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.info.resolution = float(res)
        msg.info.width, msg.info.height = int(width), int(height)
        msg.info.origin.position.x, msg.info.origin.position.y = float(x0), float(y0)
        msg.info.origin.orientation.w = 1.0
        msg.data = [int(v) for v in data.reshape(-1)]
        self.transit_mask_pub.publish(msg)
        first = self.transit_mask_sent is None
        self.transit_mask_sent = packed
        if not first:
            until = self.sim_now() + self.transit_settle_s
            deadline = time.monotonic() + 10.0 * self.transit_settle_s + 5.0
            while self.sim_now() < until and time.monotonic() < deadline:
                time.sleep(0.05)

    def turn_room_free(self, pose) -> bool:
        """No lethal cell or keep-out zone within the in-place turn disc at pose."""
        xs, ys = pose[0] + self.turn_disc[:, 0], pose[1] + self.turn_disc[:, 1]
        with self.lock:
            return not self.lethal(xs, ys).any()

    def drive_to(self, handle, pose, guard_turn: bool = False) -> str:
        """NavigateToPose and wait; re-sent after a detector hold (at most 3 times).

        guard_turn: the goal is a pose the rover turns in place at (lane end, lane
        start, probe approach). If the newest map puts an obstacle into its turn
        room before or while driving there, the goal is given up as 'map_replan': a lane-end
        turn planned before a box was in the map kept Nav2 in 'collision ahead'
        recoveries for 5 minutes (acceptance r14m3 hazard)."""
        for _ in range(3):
            outcome = self._drive_to_once(handle, pose, guard_turn)
            if outcome != "detector_retry":
                return outcome
        return "detector_failed"

    def _drive_to_once(self, handle, pose, guard_turn: bool = False) -> str:
        """NavigateToPose and wait.

        'succeeded' | 'failed' | 'stuck' | 'timeout' | 'rejected' | 'cancelled'.
        stuck/timeout (policy `navigation`, simulation time) cancel the Nav2 goal
        so a lane cannot keep the survey in Nav2 recovery indefinitely.
        """
        if guard_turn and not self.turn_room_free(pose):
            self.get_logger().info(f"survey {self.mission_id}: goal ({pose[0]:.2f}, {pose[1]:.2f}) has no turn room "
                                   "in the newest map; replanning")
            return "map_replan"
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = "map"
        goal.pose.pose.position.x, goal.pose.pose.position.y = pose[0], pose[1]
        goal.pose.pose.orientation.z, goal.pose.pose.orientation.w = math.sin(pose[2] / 2), math.cos(pose[2] / 2)
        goal.behavior_tree = self.survey_tree  # precise goal checker, no spin recovery
        self.activity = f"Nav2 to ({pose[0]:.2f}, {pose[1]:.2f})"
        remaining = {"path": None}

        def on_feedback(msg):
            remaining["path"] = float(msg.feedback.distance_remaining)

        sent = self.navigate.send_goal_async(goal, feedback_callback=on_feedback)
        while not sent.done():
            time.sleep(0.05)
        nav = sent.result()
        if nav is None or not nav.accepted:
            return "rejected"  # Nav2 refused the goal: not evidence that the area is unreachable
        guard = (lambda: self.turn_room_free(pose)) if guard_turn else None
        return self.watch(handle, nav, pose, remaining, "goal", guard)

    def watch(self, handle, moving, pose, remaining: dict, label: str, guard=None, length=None,
              stall_limit=None) -> str:
        """Wait for an accepted Nav2 goal heading to pose; give it up on timeout or no progress.

        'succeeded' | 'failed' | 'stuck' | 'timeout' | 'cancelled' | 'map_replan'
        (guard() turned False: checked once a second) | 'stalled' (stall_limit, a
        coverage.LineStall: too little gain along its line, in simulation time; checked every
        0.1 s). Progress is the
        straight-line distance, the Nav2 path distance (if reported) and, near the
        goal, the heading error; all in simulation time.
        """
        next_guard = time.monotonic() + 1.0
        result = moving.get_result_async()
        here = self.rover_xy()
        straight = math.hypot(pose[0] - here[0], pose[1] - here[1]) if here else 0.0
        start = self.sim_now()
        # length: a followed path longer than the straight line (battery retreat).
        deadline = start + self.goal_timeout_base + self.goal_timeout_per_m * max(straight, length or 0.0)
        best = {"straight": math.inf, "path": math.inf, "yaw": math.inf}
        last_progress = start
        zones_at_start = self.zones_version
        while not result.done():
            if self.zones_version != zones_at_start:
                # A new suspected-hazard zone: stop this goal and replan around it
                # without operator approval (AREA_SURVEY_AND_HAZARD_ROUTING rule 5).
                moving.cancel_goal_async()
                wait_until = time.monotonic() + 5.0
                while not result.done() and time.monotonic() < wait_until:
                    time.sleep(0.05)
                return "hazard_replan"
            if handle.is_cancel_requested or not rclpy.ok():
                moving.cancel_goal_async()
                return "cancelled"
            if guard is not None and time.monotonic() >= next_guard:
                next_guard = time.monotonic() + 1.0
                if not guard():
                    self.get_logger().info(f"survey {self.mission_id}: {label} ({pose[0]:.2f}, {pose[1]:.2f}) "
                                           "lost its turn room in the newest map; replanning")
                    moving.cancel_goal_async()
                    wait_until = time.monotonic() + 5.0
                    while not result.done() and time.monotonic() < wait_until:
                        time.sleep(0.05)
                    return "map_replan"
            if self.battery_critical():
                # R12: stop at the critical level; the survey retraces its track (stop_code).
                moving.cancel_goal_async()
                wait_until = time.monotonic() + 5.0
                while not result.done() and time.monotonic() < wait_until:
                    time.sleep(0.05)
                return "battery_critical"
            if not self.retreating and self.detector_failing():
                # No driving on while the detector gives no valid samples: the body
                # would follow onto ground with no evidence (EXP_SURVEY_004).
                moving.cancel_goal_async()
                wait_until = time.monotonic() + 5.0
                while not result.done() and time.monotonic() < wait_until:
                    time.sleep(0.05)
                held = self.wait_for_detector(handle)
                return {"recovered": "detector_retry", "failed": "detector_failed"}.get(held, held)
            now = self.sim_now()
            here = self.rover_pose()
            if stall_limit is not None and here is not None and stall_limit.update(here, now):
                lyaw = stall_limit.line[2]
                off = math.degrees(math.atan2(math.sin(here[2] - lyaw), math.cos(here[2] - lyaw)))
                self.get_logger().info(
                    f"survey {self.mission_id}: {label} ({pose[0]:.2f}, {pose[1]:.2f}) stalled at "
                    f"({here[0]:.2f}, {here[1]:.2f}), {stall_limit.along(here):.2f} m along its line, "
                    f"heading {off:.1f} deg off it, after {now - start:.0f} s; ended before the hull "
                    "turns off its own strip")
                moving.cancel_goal_async()
                wait_until = time.monotonic() + 5.0
                while not result.done() and time.monotonic() < wait_until:
                    time.sleep(0.05)
                return "stalled"
            straight = math.hypot(pose[0] - here[0], pose[1] - here[1]) if here else None
            # Near the goal the last centimetres and the turn to the goal heading
            # are progress too (precise survey goals), at a smaller scale.
            yaw_error = (abs(math.atan2(math.sin(pose[2] - here[2]), math.cos(pose[2] - here[2])))
                         if here is not None and straight is not None and straight < self.stuck_progress else None)
            measures = {"straight": straight, "path": remaining.get("path"), "yaw": yaw_error}
            for key, value in measures.items():
                if value is None:
                    continue
                needed = 0.1 if key == "yaw" else min(self.stuck_progress, max(0.03, 0.5 * best[key]))
                if value < best[key] - needed:
                    best[key], last_progress = value, now
            outcome = "timeout" if now > deadline else "stuck" if now - last_progress > self.stuck_window else None
            if outcome:
                self.get_logger().warn(
                    f"survey {self.mission_id}: {label} ({pose[0]:.2f}, {pose[1]:.2f}) {outcome} after "
                    f"{now - start:.0f} s; giving it up")
                moving.cancel_goal_async()
                wait_until = time.monotonic() + 5.0
                while not result.done() and time.monotonic() < wait_until:
                    time.sleep(0.05)
                return outcome
            time.sleep(0.1)
        return "succeeded" if result.result().status == 4 else "failed"

    def resume_lane(self, handle, lane, piece, label: str):
        """After a lane end lost its turn room: the re-planned pieces from the one the rover
        is on (list), backing up first if it is already past that piece's end; or an
        outcome string when it cannot go on ('off_lane', 'reverse_refused', a move outcome).

        Backing up runs straight along the lane over ground the detector scanned just
        before the body reached it (AREA_SURVEY_AND_HAZARD_ROUTING rule 3)."""
        here = self.rover_pose()
        if here is None:
            return "failed"
        with self.lock:
            self.classify_unreachable()
        pieces = self.segments_for(lane)
        found = coverage.resume_on_lane(pieces, piece.end[2], here)
        if found is None:
            self.get_logger().info(f"survey {self.mission_id}: {label} re-planned, the rover is on none of its "
                                   "pieces; the rest is left to the hole pass")
            return "off_lane"
        index, past = found
        new = pieces[index]
        self.get_logger().info(f"survey {self.mission_id}: {label} goes on to ({new.end[0]:.2f}, {new.end[1]:.2f})"
                               + (f", backing {past:.2f} m along the lane first" if past > 0.05 else ""))
        if past > 0.05:
            def reverse_ok(pose, target):
                return self.grid.reverse_allowed(pose, target, self.body)

            with self.lock:
                _, allowed = coverage.back_out_plan(here, new.end[2], past, reverse_ok, lambda pose, yaw: False)
            if allowed < past - 0.1:
                self.get_logger().warn(f"survey {self.mission_id}: backing {past:.2f} m to the new lane end refused "
                                       f"({allowed:.2f} m on scanned ground or the body's own track)")
                return "reverse_refused"
            backed = self.back_out(handle, allowed)
            if backed != "succeeded":
                return backed
        return pieces[index:]

    def segments_for(self, lane):
        """Pieces of a (plain, extended) lane pair with the current map."""
        plain, extended = lane
        return coverage.choose_lane(
            plain, extended, lambda one: coverage.lane_segments(one, self.policy, self.body, self.lethal))[1]

    def wait_action(self, handle, client, goal) -> str:
        """Send a behavior goal and wait: 'succeeded' | 'failed' | 'cancelled'."""
        if not client.wait_for_server(timeout_sec=5.0):
            return "failed"
        sent = client.send_goal_async(goal)
        while not sent.done():
            time.sleep(0.05)
        moving = sent.result()
        if moving is None or not moving.accepted:
            return "failed"
        result = moving.get_result_async()
        while not result.done():
            if handle.is_cancel_requested or not rclpy.ok():
                moving.cancel_goal_async()
                return "cancelled"
            time.sleep(0.05)
        return "succeeded" if result.result().status == 4 else "failed"

    def align(self, handle, yaw: float) -> str:
        """Turn in place to yaw with the decelerating spin behavior (only at turn-free poses)."""
        here = self.rover_pose()
        if here is None:
            return "failed"
        delta = math.atan2(math.sin(yaw - here[2]), math.cos(yaw - here[2]))
        if abs(delta) < 0.03:
            return "succeeded"
        self.activity = "align spin"
        goal = Spin.Goal()
        goal.target_yaw = float(delta)
        goal.time_allowance = Duration(sec=int(abs(delta) / 0.3 * 3.0 + 15.0))
        return self.wait_action(handle, self.spin, goal)

    def escape_zones(self, handle) -> str:
        """If the footprint plus clearance touches a keep-out zone, take the shortest straight
        way off it (coverage.zone_escape): back out over validly scanned ground or the
        body's own track, or drive
        forward with the detector leading while it gives valid samples.

        'outside_margin' | 'backed_out' | 'drove_out' | 'held' | a failed move's outcome."""
        here = self.rover_pose()
        if here is None or not self.zone_polygons:
            return "outside_margin"
        pts = coverage.footprint_shape_points(self.body, self.policy.obstacle_clearance_m)
        if not self.in_zones(*coverage.to_world(here, pts)).any():
            return "outside_margin"

        def reverse_ok(target):
            # Approach ground outside the polygon too: the rover transits it anyway, and
            # holding there left Nav2's recoveries to back it out blindly after 90 s in
            # the zone (EXP_SURVEY_003 R14 acceptance r14k1, a zone found while pivoting).
            with self.lock:
                return self.grid.reverse_allowed(here, target, self.body, approach_ground=True)

        no_forward = lambda xs, ys: np.ones(np.shape(xs), dtype=bool)  # noqa: E731
        move = coverage.zone_escape(here, self.policy, self.body, self.in_zones,
                                    self.lethal_terrain if self.detector_usable() else no_forward, reverse_ok)
        previous = self.phase
        self.phase = "replanning"
        try:
            if move is None:
                self.get_logger().warn(f"survey {self.mission_id}: inside a keep-out margin, no scanned or "
                                       "retraced way back and no obstacle-free way ahead; holding for Nav2")
                return "held"
            way, d = move
            self.get_logger().info(f"survey {self.mission_id}: {'backing' if way == 'back' else 'driving'} "
                                   f"{d:.1f} m out of a keep-out margin")
            if way == "back":
                outcome = self.back_out(handle, float(d))
                return "backed_out" if outcome == "succeeded" else outcome
            self.escaping_forward = True
            try:
                outcome = self.follow_straight(handle, here, float(d))
            finally:
                self.escaping_forward = False
            return "drove_out" if outcome == "succeeded" else outcome
        finally:
            self.phase = previous

    def back_out(self, handle, distance: float) -> str:
        """backup behavior for distance at the probe speed: 'succeeded' | 'failed' | 'cancelled'."""
        if distance <= 0.01:
            return "succeeded"
        self.activity = "back-out"
        goal = BackUp.Goal()
        goal.target.x = float(distance)
        goal.speed = float(self.probe_speed)
        goal.time_allowance = Duration(sec=int(distance / self.probe_speed * 3.0 + 15.0))
        return self.wait_action(handle, self.backup, goal)

    def retrace_probe(self, handle, trace, here, back: float, straight: float, line_yaw: float):
        """A straight back-out falls short: back out along the probe's own recorded track instead
        (EXP_SURVEY_012). A probe that ends off its line (EXP_SURVEY_010 run 6: 26.7 deg at
        r13-pillar, the turn back onto the line swept unscanned ground too) backs straight
        out of its own strip; reversing along the track keeps the body on ground it just
        covered. Only the prefix whose footprints newly cover scanned ground or own track
        (coverage.retrace_allowed) is driven, by the reversing path follower; rover_vehicle's
        reverse gate and the Collision Monitor stay in force. Taken when it backs out at
        least RETRACE_MIN_GAIN_M further than the straight plan (straight: its length, with
        the turn back onto the line if that was planned). None: not taken (the caller backs
        out straight or refuses as before); else the probe outcome."""
        if len(trace) < 2:
            return None
        points = list(trace)
        if math.dist(points[-1][:2], here[:2]) > 0.02:
            points.append(tuple(here))
        poses = coverage.retrace_poses(points, back)
        with self.lock:
            allowed = self.grid.retrace_allowed(here, poses, self.body)
        if allowed <= 0.05 or (straight > 0.05 and allowed < min(straight + RETRACE_MIN_GAIN_M, back - 0.05)):
            self.get_logger().info(f"survey {self.mission_id}: back-out along the probe's own track "
                                   f"{allowed:.2f} m, straight {straight:.2f} m of {back:.2f} m; not retraced")
            return None
        keep = [poses[0]]
        for pose in poses[1:]:
            if coverage.path_length(keep + [pose]) > allowed + 1e-6:
                break
            keep.append(pose)
        length = coverage.path_length(keep)
        off = math.degrees(math.atan2(math.sin(here[2] - line_yaw), math.cos(here[2] - line_yaw)))
        self.get_logger().info(f"survey {self.mission_id}: retracing {length:.2f} m of the probe's own track "
                               f"backwards (straight back-out {straight:.2f} of {back:.2f} m; heading {off:.1f} deg "
                               "off the probe line)")
        outcome = self.follow_reverse(handle, keep, length)
        if outcome == "cancelled" or outcome in STOP_OUTCOMES:
            return outcome
        if outcome != "succeeded":
            self.get_logger().warn(f"survey {self.mission_id}: retrace back-out {outcome}")
            return "partial"
        return "back_out_retraced" if length >= back - 0.05 else "back_out_shortened"

    def follow_reverse(self, handle, poses, length: float) -> str:
        """Reverse along poses (map, newest track pose first) with the reversing follower."""
        path = Path()
        path.header.frame_id = "map"
        path.header.stamp = self.get_clock().now().to_msg()
        for x, y, yaw in poses:
            pose = PoseStamped()
            pose.header = path.header
            pose.pose.position.x, pose.pose.position.y = float(x), float(y)
            pose.pose.orientation.z, pose.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
            path.poses.append(pose)
        self.activity = "back-out retrace"
        goal = FollowPath.Goal()
        goal.path = path
        goal.controller_id = RETRACE_CONTROLLER
        goal.goal_checker_id = "precise_goal_checker"  # general (0.3 m) would end the back-out short
        if not self.follow_path.wait_for_server(timeout_sec=5.0):
            return "failed"
        sent = self.follow_path.send_goal_async(goal)
        while not sent.done():
            time.sleep(0.05)
        moving = sent.result()
        if moving is None or not moving.accepted:
            return "failed"
        return self.watch(handle, moving, poses[-1], {}, "retrace back-out", length=length)

    def follow_straight(self, handle, start, distance: float, stall=None) -> str:
        """Nav2 controller (FollowPath, precise goal checker) along a straight line from start.

        stall (seconds, metres): end it ('stalled') once it gains less than metres along the
        line within seconds (EXP_SURVEY_014, probes only)."""
        if distance <= 0.01:
            return "succeeded"
        path = Path()
        path.header.frame_id = "map"
        path.header.stamp = self.get_clock().now().to_msg()
        x, y, yaw = start
        steps = max(int(math.ceil(distance / 0.05)), 1)
        for k in range(steps + 1):
            pose = PoseStamped()
            pose.header = path.header
            pose.pose.position.x = x + math.cos(yaw) * distance * k / steps
            pose.pose.position.y = y + math.sin(yaw) * distance * k / steps
            pose.pose.orientation.z, pose.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
            path.poses.append(pose)
        self.activity = "straight probe"
        goal = FollowPath.Goal()
        goal.path = path
        goal.controller_id = "FollowPath"
        goal.goal_checker_id = "precise_goal_checker"
        if not self.follow_path.wait_for_server(timeout_sec=5.0):
            return "failed"
        sent = self.follow_path.send_goal_async(goal)
        while not sent.done():
            time.sleep(0.05)
        moving = sent.result()
        if moving is None or not moving.accepted:
            return "failed"
        tip = (x + math.cos(yaw) * distance, y + math.sin(yaw) * distance, yaw)
        # A FollowPath goal that stops moving is given up like any survey goal
        # (EXP_SURVEY_003 attempt 11: it waited 800 s on a stalled rover).
        limit = coverage.LineStall(start, stall[0], stall[1]) if stall is not None else None
        return self.watch(handle, moving, tip, {}, "probe", stall_limit=limit)

    def run_probe(self, handle, line, ahead_m: float, back_m: float) -> str:
        """Align to the planned line (x, y, yaw), straight ahead to ahead_m from (x, y)
        along it, then back out back_m.

        The probe follows the planned line, not the line through wherever the Nav2
        goal ended: a probe planned along an obstacle's edge was shortened from 3.5 to
        2.2 m in every round because the rover stood 0.1 m beside it (acceptance r14m3
        box-small). The back-out runs only if the ground it enters holds valid
        no-indication evidence right now (AREA_SURVEY_AND_HAZARD_ROUTING rule 3);
        otherwise the rover stays and the outcome is 'reverse_refused'.
        """
        aligned = self.align(handle, line[2])
        if aligned != "succeeded":
            return aligned if aligned == "cancelled" else "align_failed"
        here = self.rover_pose()
        if here is None:
            return "failed"
        start, along, lateral = coverage.onto_line(line, here)
        if abs(lateral) > self.probe_line_tolerance:
            # Further off than a precise Nav2 goal ends: drive from where it stands.
            self.get_logger().warn(f"survey {self.mission_id}: {abs(lateral):.2f} m beside the probe line, "
                                   "probing along its heading from here")
            start, along = here, 0.0
        elif abs(lateral) <= self.probe_parallel_tolerance:
            # Same heading, through the rover; not where it would run shorter (a probe
            # along an obstacle's edge: acceptance r14m3 box-small, see above).
            parallel = (here[0], here[1], line[2])
            rest = ahead_m - along
            if (coverage.clear_run(parallel, rest, self.policy, self.body, self.lethal)
                    >= coverage.clear_run(start, rest, self.policy, self.body, self.lethal) - 0.05):
                start = parallel
        ahead_m -= along
        # Newest map: shorten the probe where the footprint + clearance would touch
        # an obstacle that was not in the LiDAR layer when it was planned.
        free_m = coverage.clear_run(start, ahead_m, self.policy, self.body, self.lethal)
        if free_m < ahead_m - 0.05:
            self.get_logger().info(f"survey {self.mission_id}: probe shortened {ahead_m:.2f} -> {free_m:.2f} m "
                                   "(obstacle now in the map)")
            back_m = max(back_m - (ahead_m - free_m), 0.0)
            ahead_m = free_m
        if ahead_m < 0.2:
            # Within twice the precise goal tolerance FollowPath would end at once.
            return "too_short"
        here0 = self.rover_pose()
        with self.lock:
            self.probe_trace = [tuple(here0)] if here0 is not None else []
        try:
            forward = self.follow_straight(handle, start, ahead_m, (PROBE_STALL_S, PROBE_STALL_M))
        finally:
            with self.lock:
                trace, self.probe_trace = self.probe_trace or [], None
        if forward in STOP_OUTCOMES:
            if forward == "detector_failed":
                self.detector_stopped_survey = True
            return forward
        time.sleep(0.6)  # the last detector readings of the probe reach the grid
        here = self.rover_pose()
        if here is None:
            return "failed"
        travelled = (here[0] - start[0]) * math.cos(start[2]) + (here[1] - start[1]) * math.sin(start[2])
        back = max(min(back_m - (ahead_m - travelled), travelled), 0.0)
        if back <= 0.05:
            return "succeeded" if forward == "succeeded" else "partial"  # nothing to back out
        # Backup runs straight along the current heading; after a closed-loop probe
        # that heading can differ a little from the probe line, so the full back-out
        # may leave the scanned strip. Turn back onto the line first when that turn
        # only sweeps allowed ground and lets it back out further (coverage.back_out_plan);
        # otherwise back out as far as it stays on scanned ground.
        def reverse_ok(pose, target):
            return self.grid.reverse_allowed(pose, target, self.body)

        def spin_ok(pose, yaw):
            return self.grid.spin_allowed(pose, yaw, self.body)

        with self.lock:
            align_yaw, allowed = coverage.back_out_plan(here, start[2], back, reverse_ok, spin_ok)
        if allowed < back - 1e-6:
            # EXP_SURVEY_012: neither straight nor after the turn back onto the line does the
            # back-out reach its length; along the probe's own track it may.
            retraced = self.retrace_probe(handle, trace, here, back, allowed, start[2])
            if retraced is not None:
                if forward == "succeeded" or retraced in STOP_OUTCOMES or retraced == "cancelled":
                    return retraced
                return "partial"
        if align_yaw is not None:
            turn = math.degrees(math.atan2(math.sin(align_yaw - here[2]), math.cos(align_yaw - here[2])))
            self.get_logger().info(f"survey {self.mission_id}: turning {turn:.0f} deg back onto the probe line "
                                   f"before backing out ({allowed:.2f} m instead of a shorter back-out)")
            turned = self.align(handle, align_yaw)
            if turned == "cancelled":
                return turned
            here = self.rover_pose()
            if here is None:
                return "failed"
            with self.lock:
                _, allowed = coverage.back_out_plan(here, start[2], back, reverse_ok, lambda pose, yaw: False)
        if allowed <= 0.05:
            # Diagnosis only (EXP_RELEASE_006: refused twice since sim-v0.4, cause not in the log):
            # why the shortest back-out step is refused, and how far the heading is off the line.
            c, s = math.cos(here[2]), math.sin(here[2])
            with self.lock:
                why = self.grid.reverse_refusal(here, (here[0] - 0.1 * c, here[1] - 0.1 * s, here[2]), self.body)
                turn_ok = self.grid.spin_allowed(here, start[2], self.body)
            off = math.degrees(math.atan2(math.sin(here[2] - start[2]), math.cos(here[2] - start[2])))
            self.get_logger().warn(f"survey {self.mission_id}: back-out {back:.2f} m refused, ground behind "
                                   "is neither validly scanned nor the body's own track "
                                   f"(at ({here[0]:.2f}, {here[1]:.2f}), heading {off:.1f} deg off the probe line; "
                                   f"0.1 m step: {why}; turn back onto the line "
                                   f"{'allowed' if turn_ok else 'refused'})")
            return "reverse_refused"
        if allowed < back - 1e-6:
            self.get_logger().info(f"survey {self.mission_id}: back-out shortened {back:.2f} -> {allowed:.2f} m "
                                   "(kept on scanned ground or the body's own track)")
        backward = self.back_out(handle, allowed)
        if backward == "cancelled":
            return backward
        if forward == backward == "succeeded":
            return "succeeded" if allowed >= back - 1e-6 else "back_out_shortened"
        return "partial"

    def debug_dump(self, name: str):
        """Test/diagnosis only: SURVEY_DEBUG_DIR set -> evidence layers and the lethal map near the polygon."""
        directory = os.environ.get("SURVEY_DEBUG_DIR", "")
        if not directory:
            return
        with self.lock:
            g = self.grid
            lethal = self.lethal(g.cx, g.cy)
            np.savez_compressed(
                os.path.join(directory, f"{name}.npz"), state=g.state, inside=g.inside, obstacle=g.obstacle,
                inaccessible=g.inaccessible, zone_blocked=g.zone_blocked, route=g.route_unreachable,
                motion=g.motion_scanned,
                hazard=g.motion_hazard, lethal=lethal, cx=g.cx, cy=g.cy, poly=np.array(g.poly),
                rover=np.array(self.rover_pose() or (np.nan, np.nan, np.nan)))

    def legs_of(self, pieces) -> list:
        legs = []
        for piece in pieces:
            legs.append((piece.start, piece.end))
            if piece.probe_m > 0:
                x, y, yaw = piece.end
                legs.append((piece.end, (x + math.cos(yaw) * piece.probe_m, y + math.sin(yaw) * piece.probe_m, yaw)))
        return legs

    @staticmethod
    def probe_leg(probe) -> tuple:
        x, y, yaw = probe.approach
        total = probe.run_in_m + probe.length_m
        return probe.approach, (x + math.cos(yaw) * total, y + math.sin(yaw) * total, yaw)

    def finish(self, handle, phase: str, code: str, detail: str, succeeded: bool):
        self.accepting = False  # the result and the published grid stay this survey's evidence
        self.set_transit_cost(False)  # navigation after the survey plans without it
        with self.lock:
            self.phase, self.completion_code, self.detail = phase, code, detail
            status = self.status_msg()
        self.publish_state()
        result = SurveyArea.Result()
        result.completed = phase == "completed"
        result.completion_code = code
        result.requested_area_m2 = status.requested_area_m2
        result.valid_scanned_area_m2 = status.valid_scanned_area_m2
        result.unreachable_area_m2 = status.unreachable_area_m2
        result.suspected_hazard_count = status.suspected_hazard_count
        if phase == "cancelled":
            handle.canceled()
        elif succeeded:
            handle.succeed()
        else:
            handle.abort()
        self.get_logger().info(
            f"survey {self.mission_id}: {phase} ({code}); samples {self.samples}, invalid {self.invalid_reasons}, "
            f"largest localization age {self.localization_age_max:.2f} s"
        )
        return result

    def execute(self, handle):
        goal = handle.request
        poly = [(p.x, p.y) for p in goal.boundary.points]
        with self.lock:
            self.grid = EvidenceGrid(poly, self.policy)
            self.zones_marked = -1  # zones known before this survey are timed from its start
            self.mission_id, self.phase, self.completion_code = goal.mission_id, "surveying", ""
            self.detail = "Surveying reachable lanes"
            self.samples = {"valid": 0, "invalid": 0, "indication": 0}
            self.invalid_reasons = {}
            self.localization_age_max = 0.0
            self.last_invalid_reason = ""
            self.detector_stopped_survey = False
            self.battery_stopped_survey = False
            self.battery_warned = False
            here = self.rover_pose()
            self.breadcrumbs = [(here[0], here[1])] if here else []
            self.recent_valid.clear()
            self.last_reading_at = self.sim_now()
        if not self.navigate.wait_for_server(timeout_sec=5.0) or not self.nav2_is_active():
            return self.finish(handle, "failed", "NAV2_UNAVAILABLE", "Nav2 is not active", False)
        if self.battery_pct is not None and self.battery_pct <= self.battery_warning:
            # R12 (owner decision): no new survey at the warning level; navigate/return home stay possible.
            self.publish_route([])
            return self.finish(handle, "failed", ERR_BATTERY_LOW,
                               f"Battery {self.battery_pct:.0f}% at or below the {self.battery_warning:.0f}% "
                               "warning level: new survey refused; no ground surveyed", False)
        self.pending.clear()  # readings from before the survey started are not its evidence
        self.last_reading_at = self.sim_now()
        self.accepting = True
        start = self.rover_xy() or (poly[0][0], poly[0][1])
        # Lane ends run past the boundary until an in-place turn there sweeps no polygon
        # ground (R13 acceptance 3, ADR R13 dilim 2d); an end whose extension meets an
        # obstacle keeps its plain end (coverage.choose_lane).
        plain = coverage.plan_lanes(poly, self.policy, start)
        lanes = list(zip(plain, coverage.plan_lanes(poly, self.policy, start,
                                                    turn_clearance_m=self.body.turn_radius_m + 0.1)))
        if not lanes:
            self.publish_route([])
            return self.finish(handle, "failed", coverage.ERR_INVALID_POLYGON, "No lane fits the polygon", False)
        # Obstacle-aware route from the map known now; each lane is split again
        # with the newest map right before it is driven (route revision if changed).
        plan = [self.segments_for(lane) for lane in lanes]
        self.publish_route(self.legs_of(p for pieces in plan for p in pieces))
        goals, probes_done, replans = Counter(), Counter(), Counter()
        self.get_logger().info(f"survey {goal.mission_id}: {len(lanes)} lanes, "
                               f"{sum(len(s) for s in plan)} obstacle-free lane pieces")

        def conclude(reason: str = ""):
            time.sleep(1.0)  # last samples
            with self.lock:
                self.classify_unreachable()
                a = self.grid.areas()
            phase, code = coverage.completion(a, self.max_unknown_fraction)
            if self.detector_stopped_survey or self.battery_stopped_survey:
                phase, code = "partial", coverage.CODE_PARTIAL
            summary = (f"hazard keep-out {a['keepout']:.1f} m2, suspected clusters {self.grid.suspected_clusters()}, "
                       f"obstacle {a['obstacle']:.1f} m2, beyond detector reach {a['inaccessible']:.1f} m2, "
                       f"route-unreachable {a['route_unreachable']:.1f} m2, "
                       f"only through keep-out {a['zone_blocked']:.2f} m2, unknown {a['unknown']:.1f} m2, "
                       f"body on unscanned ground {a['body_unscanned']:.2f} m2, "
                       f"body in keep-out after reaction {a['body_keepout']:.2f} m2; "
                       f"goals: {', '.join(f'{k} {v}' for k, v in sorted(goals.items()))}; "
                       f"probes: {', '.join(f'{k} {v}' for k, v in sorted(probes_done.items())) or 'none'}; "
                       f"hazard replans: {', '.join(f'{k} {v}' for k, v in sorted(replans.items())) or 'none'}")
            if a["zone_blocked"] > 0:  # rule 7: the zone is not crossed, the rest is surveyed
                reason += (f"{a['zone_blocked']:.2f} m2 reachable only through a suspected-hazard keep-out zone, "
                           "not entered; ")
            if phase == "completed":
                return self.finish(handle, phase, code, f"Reachable cells visited under policy; {summary} "
                                   "(not a safety certification)", True)
            return self.finish(handle, phase, code, f"Survey ended; {reason}{summary} (not a safety certification)",
                               True)

        def stop_code(outcome):
            if outcome == "cancelled":
                return self.finish(handle, "cancelled", "CANCELLED", "Survey cancelled", False)
            if outcome == "rejected":
                return self.finish(handle, "failed", "NAV2_REJECTED", "Nav2 rejected a survey goal", False)
            if outcome == "detector_failed":
                return conclude(f"{self.invalid_cause()} for {self.detector_wait:.0f} s, survey stopped where "
                                "it stood; ")
            if outcome == "battery_critical":
                self.battery_stopped_survey = True
                level = self.battery_pct if self.battery_pct is not None else float("nan")
                retreat = self.retreat_to_start(handle)
                return conclude(f"battery critical ({level:.0f}% at or below {self.battery_critical_pct:.0f}%), "
                                f"survey stopped; {retreat}; ")
            return None

        def go(pose, label, transit: bool = False) -> str:
            # A zone refined in steps under replan_growth_m each (the detector still over
            # it) can grow over the parked rover without a replan; Nav2 then could not
            # plan out of the keep-out and the body was still in it after the reaction
            # time (EXP_TERRAIN_NAT_020 / diag020, r13-box-large, 0.15 m clearance).
            # Leave any zone margin before each goal; a no-op outside the margins.
            if self.escape_zones(handle) == "cancelled":
                return "cancelled"
            if self.lethal(np.array([pose[0]]), np.array([pose[1]]))[0]:
                outcome = "lethal"
            else:
                self.set_transit_cost(transit)
                outcome = self.drive_to(handle, pose, guard_turn=True)
            goals[self.hold_label() if outcome == "detector_failed" else outcome] += 1
            self.get_logger().info(f"survey {goal.mission_id}: {label} goal "
                                   f"({pose[0]:.2f}, {pose[1]:.2f}, {math.degrees(pose[2]):.0f} deg) {outcome}")
            if outcome == "detector_failed":
                self.detector_stopped_survey = True
            return outcome

        # ---- lanes ----
        lane_queue = [(k, lane, False) for k, lane in enumerate(lanes)]  # (index, lane, retried)
        while lane_queue:
            lane_index, lane, retried = lane_queue.pop(0)
            if handle.is_cancel_requested:
                return stop_code("cancelled")
            with self.lock:
                self.classify_unreachable()
            pieces = self.segments_for(lane)
            label = f"lane {lane_index + 1}/{len(lanes)}"
            if rounded(self.legs_of(pieces)) != rounded(self.legs_of(plan[lane_index])):
                plan[lane_index] = pieces
                self.publish_route(self.legs_of(p for ps in plan for p in ps))
                self.get_logger().info(
                    f"survey {goal.mission_id}: {label} revised with the newest map: "
                    + (", ".join(f"({p.start[0]:.2f}, {p.start[1]:.2f}) -> ({p.end[0]:.2f}, {p.end[1]:.2f})"
                                 for p in pieces) or "no piece fits"))
            if not pieces:
                goals["lane_blocked"] += 1
                self.debug_dump(f"{goal.mission_id}_lane{lane_index + 1}_blocked")
            queue, piece_index, resumes, on_piece = list(pieces), -1, 0, False
            while piece_index + 1 < len(queue):
                piece_index += 1
                piece = queue[piece_index]
                if on_piece:
                    outcome, on_piece = "succeeded", False  # already on this piece's track (resumed)
                else:
                    outcome = go(piece.start, label, transit=True)
                    stopped = stop_code(outcome)
                    if stopped:
                        return stopped
                if outcome == "map_replan":
                    # The way to the piece start: not driven yet; split again and drive now
                    # (once), otherwise the rest of the lane is left to the hole pass.
                    if piece_index == 0 and not retried:
                        lane_queue.insert(0, (lane_index, lane, True))
                    break
                lane_started = piece_index > 0 or outcome != "hazard_replan"
                if outcome != "hazard_replan":
                    outcome = go(piece.end, label)
                    stopped = stop_code(outcome)
                    if stopped:
                        return stopped
                if outcome == "map_replan" and resumes < 3:
                    # The lane end lost its turn room in the newest map while the lane
                    # was driven: split the lane again and go on from where the rover is
                    # (forward to the new piece end, or back along the track just scanned).
                    resumes += 1
                    resumed = self.resume_lane(handle, lane, piece, label)
                    if resumed in STOP_OUTCOMES:
                        return stop_code(resumed)
                    if isinstance(resumed, list):
                        queue = queue[:piece_index + 1] + resumed
                        on_piece = True
                        continue
                if outcome == "map_replan":
                    break  # the rest of the lane is left to the hole pass
                if outcome == "hazard_replan":
                    replans["lane"] += 1
                    self.escape_zones(handle)
                    if not lane_started and not retried:
                        # Found on the way to the lane, before any of it was driven: the
                        # lane is split again around the zone and driven now (once).
                        lane_queue.insert(0, (lane_index, lane, True))
                    # Otherwise the rest of this lane is left to the hole pass, which
                    # plans around the zone like every later lane.
                    break
                if piece.probe_m > 0 and outcome == "succeeded":
                    here = self.rover_pose()
                    with self.lock:
                        ready = here is not None and self.grid.scanned_behind(here, self.body)
                    probe = (self.run_probe(handle, piece.end, piece.probe_m, piece.probe_m) if ready
                             else "skipped_unscanned")
                    probes_done[f"lane_{probe}"] += 1
                    if probe in STOP_OUTCOMES:
                        return stop_code(probe)
                self.publish_feedback(handle, f"{label} piece {outcome}")

        # ---- hole pass: return to reachable unknown cells ----
        detector_stopped = False
        rounds, round_index = self.hole_rounds, -1
        while round_index + 1 < rounds:
            round_index += 1
            last = round_index == rounds - 1
            time.sleep(1.0)  # last samples of the previous drive
            if not self.detector_usable():
                # Too few or mostly invalid readings: hold for the detector first, as on
                # any goal. With no lane piece driven (all blocked) the buffer held fewer
                # than 5 readings here and a pillar survey stopped after 5 s (r14p1).
                held = self.wait_for_detector(handle)
                if held in ("cancelled", "battery_critical"):
                    return stop_code(held)
                if held != "recovered":
                    # Revisiting ground with a degraded detector only makes more degraded
                    # evidence; stop and report it (the survey ends partial).
                    self.get_logger().warn(f"survey {goal.mission_id}: {self.invalid_cause()}, hole pass stopped")
                    detector_stopped = True
                    break
            with self.lock:
                # "Beyond detector reach" is re-judged every round: ground around a hole
                # scanned by the previous round's probes can make it reachable now.
                # So is "reachable only through a keep-out zone" (zones grow, ground scanned).
                self.grid.inaccessible[:] = False
                self.grid.zone_blocked[:] = False
                self.classify_unreachable()
                reachable_cells = self.grid.areas()["reachable"] / self.policy.cell_m ** 2
                budget = int(self.skip_budget_share * self.max_unknown_fraction * reachable_cells)
                lethal, terrain = self.planning_maps()
                probes, inaccessible, zone_blocked = coverage.plan_probes(
                    self.grid, self.policy, self.body, lethal, self.rover_xy() or start,
                    skip_budget_cells=budget, terrain_fn=terrain)
                self.grid.inaccessible |= inaccessible
                self.grid.zone_blocked |= zone_blocked
            self.get_logger().info(f"survey {goal.mission_id}: hole pass {round_index + 1}: {len(probes)} probes, "
                                   f"{int(inaccessible.sum())} cells beyond detector reach, "
                                   f"{int(zone_blocked.sum())} reachable only through a keep-out zone")
            self.debug_dump(f"{goal.mission_id}_pass{round_index + 1}")
            if not probes:
                break
            self.publish_route([self.probe_leg(probe) for probe in probes])
            zones_at_plan = self.zones_version
            for k, probe in enumerate(probes):
                if handle.is_cancel_requested:
                    return stop_code("cancelled")
                if self.zones_version != zones_at_plan:
                    replans["hole"] += 1
                    self.escape_zones(handle)
                    # This round's remaining probes were planned without the new zone:
                    # replan them in another round (at most extra_hole_rounds more).
                    # The cut round is replaced (it was counted against max_rounds before,
                    # so two zone updates left one round for 14 probes: acceptance r14k1).
                    rounds = min(rounds + 1, self.hole_rounds + self.extra_hole_rounds)
                    break
                label = f"hole pass {round_index + 1} probe {k + 1}/{len(probes)}"
                outcome = go(probe.approach, label, transit=True)
                stopped = stop_code(outcome)
                if stopped:
                    return stopped
                if outcome == "hazard_replan":
                    continue  # handled at the top of the next iteration
                if outcome == "succeeded":
                    result = self.run_probe(handle, probe.approach, probe.run_in_m + probe.length_m,
                                            probe.length_m)
                    if result in STOP_OUTCOMES:
                        return stop_code(result)
                elif outcome == "map_replan":
                    # The approach lost its turn room in the newest map: not evidence the
                    # cells are unreachable; the next round plans them with that map.
                    result = "map_replan"
                    if last:
                        rounds = min(rounds + 1, self.hole_rounds + self.extra_hole_rounds)
                else:
                    result = "not_reached"
                probes_done[f"hole_{result}"] += 1
                if last and result == "not_reached" and self.zones_version == zones_at_plan:
                    with self.lock:  # tried in the last round and could not get there
                        pending = self.grid.pending()
                        for iy, ix in probe.targets:
                            if pending[iy, ix]:
                                self.grid.route_unreachable[iy, ix] = True
                self.publish_feedback(handle, f"{label} {result}")

        reason = f"{self.invalid_cause()}, hole pass stopped; " if detector_stopped else ""
        return conclude(reason)

    def publish_feedback(self, handle, detail: str):
        feedback = SurveyArea.Feedback()
        with self.lock:
            status = self.status_msg()
        feedback.progress_percent = status.progress_percent
        feedback.valid_scanned_area_m2 = status.valid_scanned_area_m2
        feedback.degraded_area_m2 = status.degraded_area_m2
        feedback.unknown_area_m2 = status.unknown_area_m2
        feedback.unreachable_area_m2 = status.unreachable_area_m2
        feedback.suspected_hazard_count = status.suspected_hazard_count
        feedback.phase = "surveying"
        feedback.detail = detail
        handle.publish_feedback(feedback)


def main():
    rclpy.init()
    node = SurveyNode()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
