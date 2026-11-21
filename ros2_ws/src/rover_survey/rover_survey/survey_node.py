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
otherwise the cells it touches can only become degraded_scan. Each lane is
split at lethal traversability cells just before it is driven (the far side of
an obstacle is driven from the other lane end). Lane goals on lethal cells,
that Nav2 cannot reach, or that time out / stop making progress (simulation
time, policy `navigation`) leave their cells unreachable and the survey
continues; the result is completed (all reachable cells visited) or partial.
Not implemented yet (R13 slice 2 rest / R14): pivot/reverse sweep policy at
lane ends, hazard keep-out/replanning, map save/restore.
"""

from __future__ import annotations

from collections import Counter, deque
import math
from pathlib import Path as FsPath
import threading
import time

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid, Odometry, Path
import numpy as np
import rclpy
from rclpy.action import ActionClient, ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from rover_interfaces.action import SurveyArea
from rover_interfaces.msg import GroundDetectorReading, SurveyGrid, SurveyStatus
from std_srvs.srv import Trigger
from tf2_ros import Buffer, TransformListener
import yaml

from rover_survey import coverage
from rover_survey.coverage import Body, EvidenceGrid, Policy, Sample

SENSOR_STREAM = QoSProfile(depth=5, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.BEST_EFFORT,
                           durability=DurabilityPolicy.VOLATILE)
STATE_RELIABLE = QoSProfile(depth=10, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                            durability=DurabilityPolicy.VOLATILE)
MAP_LATCHED = QoSProfile(depth=1, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
                         durability=DurabilityPolicy.TRANSIENT_LOCAL)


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
        self.unreachable_radius = float(raw["completion"]["unreachable_radius_m"])
        self.map_odom_max_age = float(raw["sample_validity"]["map_odom_max_age_s"])
        nav = raw["navigation"]
        self.goal_timeout_base = float(nav["goal_timeout_base_s"])
        self.goal_timeout_per_m = float(nav["goal_timeout_per_m_s"])
        self.stuck_window = float(nav["stuck_window_s"])
        self.stuck_progress = float(nav["stuck_progress_m"])
        if not dimensions_file:
            raise RuntimeError("dimensions_file (sandbox_dimensions.yaml) is required for the footprint")
        dims = yaml.safe_load(FsPath(dimensions_file).read_text(encoding="utf-8"))
        self.base_height = float(dims["tracked_base"]["base_link_height_above_ground_m"])
        self.body = Body.from_footprint(dims["base_envelope"]["navigation_footprint_xy_m"])
        offset = float(dims["sensor_mounts"]["ground_detector_link"]["xyz"][0])
        if abs(offset - self.policy.detector_offset_m) > 0.05:
            raise RuntimeError(f"policy detector offset {self.policy.detector_offset_m} != mount {offset}")

        self.group = ReentrantCallbackGroup()
        self.lock = threading.Lock()
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.traversability: OccupancyGrid | None = None
        self.speed = 0.0
        self.grid: EvidenceGrid | None = None
        self.mission_id = ""
        self.phase = "created"
        self.detail = ""
        self.completion_code = ""
        self.samples = {"valid": 0, "invalid": 0, "indication": 0}
        self.invalid_reasons: dict[str, int] = {}

        self.create_subscription(GroundDetectorReading, "/sensors/ground_detector/reading", self.on_reading,
                                 SENSOR_STREAM, callback_group=self.group)
        self.create_subscription(OccupancyGrid, "/mapping/traversability", self.on_traversability, MAP_LATCHED,
                                 callback_group=self.group)
        self.create_subscription(Odometry, "/localization/odometry", self.on_odometry, STATE_RELIABLE,
                                 callback_group=self.group)
        self.grid_pub = self.create_publisher(SurveyGrid, "/mapping/survey_state", MAP_LATCHED)
        self.status_pub = self.create_publisher(SurveyStatus, "/mission/survey_status", STATE_RELIABLE)
        self.route_pub = self.create_publisher(Path, "/navigation/survey_route", STATE_RELIABLE)
        self.navigate = ActionClient(self, NavigateToPose, "navigate_to_pose", callback_group=self.group)
        self.nav2_active = self.create_client(Trigger, "/lifecycle_manager_navigation/is_active", callback_group=self.group)
        self.server = ActionServer(
            self, SurveyArea, "survey_area", self.execute, callback_group=self.group,
            goal_callback=self.on_goal, cancel_callback=lambda _h: CancelResponse.ACCEPT,
        )
        self.create_timer(1.0, self.publish_state, callback_group=self.group)
        # Readings wait until TF has caught up with their stamp (the EKF odom TF
        # is published a little after the reading), then use the pose at that stamp.
        self.pending: deque = deque(maxlen=200)
        self.create_timer(0.1, self.process_readings, callback_group=self.group)
        self.get_logger().info(f"survey_area ready, policy {self.policy.version}, "
                               f"swath {self.policy.swath_m} m, lanes {self.policy.lane_spacing_m:.2f} m apart")

    # ---------- inputs ----------

    def on_traversability(self, msg: OccupancyGrid):
        if msg.header.frame_id == "map":
            self.traversability = msg

    def on_odometry(self, msg: Odometry):
        self.speed = math.hypot(msg.twist.twist.linear.x, msg.twist.twist.linear.y)

    def detector_height(self, stamp: Time):
        """(pose_ok, x, y, height above the track contact plane) of the detector in map.

        odom -> ground_detector_link / base_link at the reading stamp (EKF, current),
        composed with the newest map -> odom (lio_map_bridge publishes it after GLIM
        has processed a scan, i.e. later than the reading; it changes slowly). A
        map -> odom older than map_odom_max_age_s makes the pose invalid.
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
        if self.grid is None:
            return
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
        if grid is None:
            return
        pose_ok, x, y, height = self.detector_height(stamp)
        sample = Sample(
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
        if not pose_ok:
            with self.lock:  # no place to put the evidence
                self.invalid_reasons[reason] = self.invalid_reasons.get(reason, 0) + 1
            return
        with self.lock:
            if self.grid is not grid:
                return
            grid.add_sample(x, y, valid, indication)
            self.samples["valid" if valid else "invalid"] += 1
            if indication:
                self.samples["indication"] += 1
            if not valid:
                self.invalid_reasons[reason] = self.invalid_reasons.get(reason, 0) + 1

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

    def publish_route(self, lanes):
        path = Path()
        path.header.stamp = self.get_clock().now().to_msg()
        path.header.frame_id = "map"
        for start, end in lanes:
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

    def lethal(self, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
        grid = self.traversability
        if grid is None:
            return np.zeros(xs.shape, dtype=bool)
        info = grid.info
        ix = np.floor((xs - info.origin.position.x) / info.resolution).astype(int)
        iy = np.floor((ys - info.origin.position.y) / info.resolution).astype(int)
        ok = (ix >= 0) & (iy >= 0) & (ix < info.width) & (iy < info.height)
        data = np.asarray(grid.data, dtype=np.int16).reshape(info.height, info.width)
        out = np.zeros(xs.shape, dtype=bool)
        out[ok] = data[iy[ok], ix[ok]] >= 100
        return out

    def rover_xy(self):
        try:
            tf = self.tf_buffer.lookup_transform("map", "base_link", Time())
            return tf.transform.translation.x, tf.transform.translation.y
        except Exception:  # noqa: BLE001
            return None

    def nav2_is_active(self, wait_s: float = 5.0) -> bool:
        """Nav2 lifecycle nodes active (an inactive bt_navigator rejects every goal)."""
        if not self.nav2_active.wait_for_service(timeout_sec=wait_s):
            return False
        future = self.nav2_active.call_async(Trigger.Request())
        deadline = time.monotonic() + wait_s
        while not future.done() and time.monotonic() < deadline:
            time.sleep(0.05)
        return future.done() and future.result() is not None and future.result().success

    def sim_now(self) -> float:
        return self.get_clock().now().nanoseconds * 1e-9

    def drive_to(self, handle, pose) -> str:
        """NavigateToPose and wait.

        'succeeded' | 'failed' | 'stuck' | 'timeout' | 'rejected' | 'cancelled'.
        stuck/timeout (policy `navigation`, simulation time) cancel the Nav2 goal
        so a lane cannot keep the survey in Nav2 recovery indefinitely.
        """
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = "map"
        goal.pose.pose.position.x, goal.pose.pose.position.y = pose[0], pose[1]
        goal.pose.pose.orientation.z, goal.pose.pose.orientation.w = math.sin(pose[2] / 2), math.cos(pose[2] / 2)
        remaining = {"path": None}

        def on_feedback(msg):
            remaining["path"] = float(msg.feedback.distance_remaining)

        sent = self.navigate.send_goal_async(goal, feedback_callback=on_feedback)
        while not sent.done():
            time.sleep(0.05)
        nav = sent.result()
        if nav is None or not nav.accepted:
            return "rejected"  # Nav2 refused the goal: not evidence that the area is unreachable
        result = nav.get_result_async()
        here = self.rover_xy()
        straight = math.hypot(pose[0] - here[0], pose[1] - here[1]) if here else 0.0
        start = self.sim_now()
        deadline = start + self.goal_timeout_base + self.goal_timeout_per_m * straight
        best = {"straight": math.inf, "path": math.inf}
        last_progress = start
        while not result.done():
            if handle.is_cancel_requested or not rclpy.ok():
                nav.cancel_goal_async()
                return "cancelled"
            now = self.sim_now()
            here = self.rover_xy()
            distances = {"straight": math.hypot(pose[0] - here[0], pose[1] - here[1]) if here else None,
                         "path": remaining["path"]}
            for key, value in distances.items():
                if value is not None and value < best[key] - self.stuck_progress:
                    best[key], last_progress = value, now
            outcome = "timeout" if now > deadline else "stuck" if now - last_progress > self.stuck_window else None
            if outcome:
                self.get_logger().warn(
                    f"survey {self.mission_id}: lane goal ({pose[0]:.2f}, {pose[1]:.2f}) {outcome} after "
                    f"{now - start:.0f} s; giving it up")
                nav.cancel_goal_async()
                wait_until = time.monotonic() + 5.0
                while not result.done() and time.monotonic() < wait_until:
                    time.sleep(0.05)
                return outcome
            time.sleep(0.1)
        return "succeeded" if result.result().status == 4 else "failed"

    def segments_for(self, lane):
        return coverage.lane_segments(lane, self.policy, self.body, self.lethal)

    def finish(self, handle, phase: str, code: str, detail: str, succeeded: bool):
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
            f"survey {self.mission_id}: {phase} ({code}); samples {self.samples}, invalid {self.invalid_reasons}"
        )
        return result

    def execute(self, handle):
        goal = handle.request
        poly = [(p.x, p.y) for p in goal.boundary.points]
        with self.lock:
            self.grid = EvidenceGrid(poly, self.policy)
            self.mission_id, self.phase, self.completion_code = goal.mission_id, "surveying", ""
            self.detail = "Surveying reachable lanes"
            self.samples = {"valid": 0, "invalid": 0, "indication": 0}
            self.invalid_reasons = {}
        if not self.navigate.wait_for_server(timeout_sec=5.0) or not self.nav2_is_active():
            return self.finish(handle, "failed", "NAV2_UNAVAILABLE", "Nav2 is not active", False)
        start = self.rover_xy() or (poly[0][0], poly[0][1])
        lanes = coverage.plan_lanes(poly, self.policy, start)
        if not lanes:
            self.publish_route(lanes)
            return self.finish(handle, "failed", coverage.ERR_INVALID_POLYGON, "No lane fits the polygon", False)
        # Obstacle-aware route from the map known now; each lane is split again
        # with the newest map right before it is driven (route revision if changed).
        plan = [self.segments_for(lane) for lane in lanes]
        self.publish_route([seg for segs in plan for seg in segs])
        outcomes = Counter()
        self.get_logger().info(f"survey {goal.mission_id}: {len(lanes)} lanes, "
                               f"{sum(len(s) for s in plan)} obstacle-free lane pieces")
        for lane_index, lane in enumerate(lanes):
            if handle.is_cancel_requested:
                return self.finish(handle, "cancelled", "CANCELLED", "Survey cancelled", False)
            with self.lock:
                self.grid.set_unreachable_from(self.lethal)
            segments = self.segments_for(lane)
            if np.round(np.array(segments, dtype=float), 2).tolist() != np.round(
                    np.array(plan[lane_index], dtype=float), 2).tolist():
                plan[lane_index] = segments
                self.publish_route([seg for segs in plan for seg in segs])
            if not segments:
                outcomes["lane_blocked"] += 1
            for pose in (p for seg in segments for p in seg):
                if handle.is_cancel_requested:
                    return self.finish(handle, "cancelled", "CANCELLED", "Survey cancelled", False)
                if self.lethal(np.array([pose[0]]), np.array([pose[1]]))[0]:
                    outcome = "lethal"
                else:
                    outcome = self.drive_to(handle, pose)
                outcomes[outcome] += 1
                self.get_logger().info(f"survey {goal.mission_id}: lane {lane_index + 1}/{len(lanes)} goal "
                                       f"({pose[0]:.2f}, {pose[1]:.2f}, {math.degrees(pose[2]):.0f} deg) {outcome}")
                if outcome == "cancelled":
                    return self.finish(handle, "cancelled", "CANCELLED", "Survey cancelled", False)
                if outcome == "rejected":
                    return self.finish(handle, "failed", "NAV2_REJECTED", "Nav2 rejected a lane goal", False)
                if outcome != "succeeded":
                    with self.lock:
                        self.grid.mark_unreachable_around(pose[0], pose[1], self.unreachable_radius)
                self.publish_feedback(handle, f"lane {lane_index + 1}/{len(lanes)} goal {outcome}")
        time.sleep(1.0)  # last samples
        with self.lock:
            self.grid.set_unreachable_from(self.lethal)
            a = self.grid.areas()
        goals = ", ".join(f"{k} {v}" for k, v in sorted(outcomes.items()))
        unknown_share = a["unknown"] / a["reachable"] if a["reachable"] > 0 else 1.0
        if a["unreachable"] == 0 and unknown_share <= self.max_unknown_fraction:
            return self.finish(handle, "completed", coverage.CODE_ALL_REACHABLE,
                               f"Reachable cells visited under policy; goals: {goals} "
                               "(not a safety certification)", True)
        return self.finish(handle, "partial", coverage.CODE_PARTIAL,
                           f"Lanes done; unknown {a['unknown']:.1f} m2, unreachable {a['unreachable']:.1f} m2; "
                           f"goals: {goals} (not a safety certification)", True)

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
