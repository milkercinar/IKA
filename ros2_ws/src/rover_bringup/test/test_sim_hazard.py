"""MVP R14 headless suspected-hazard keep-out test (EXP_HAZARD_001).

sim.launch.py navigation:=true. SurveyArea scans a polygon around the inert
virtual target inert_01. The Rover Core anomaly baseline (stand-in for the AI
node B4) clusters valid indications into /perception/ground_anomalies,
rover_hazard turns each into a grow-only suspected-hazard zone on
/mapping/hazard_zones and a Nav2 KeepoutFilter mask, and the survey cancels its
goal, backs out over scanned ground, replans around the zone and carries on
without operator approval (AREA_SURVEY_AND_HAZARD_ROUTING rule 5). Thresholds
are fixed here before the run. This test may read the synthetic target ground
truth (test code); production nodes never do. Simulation evidence only: no
detection-performance, safety or clearance claim.
"""

import importlib.util
import math
import os
from pathlib import Path
import re
import time
import unittest
import uuid

from action_msgs.msg import GoalStatus
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Point32
import launch
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing
import launch_testing.actions
from nav_msgs.msg import OccupancyGrid, Odometry
import pytest
import rclpy
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rover_interfaces.action import SurveyArea
from rover_interfaces.msg import GroundAnomalyArray, HazardZone, HazardZoneArray, SurveyGrid, SurveyStatus
from rover_survey import map_archive
from std_srvs.srv import Trigger
import yaml

_SHUTDOWN_SPEC = importlib.util.spec_from_file_location(
    "shutdown_checks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shutdown_checks.py"))
shutdown_checks = importlib.util.module_from_spec(_SHUTDOWN_SPEC)
_SHUTDOWN_SPEC.loader.exec_module(shutdown_checks)

PARTITION = f"ika_test_{uuid.uuid4().hex[:8]}"
os.environ["GZ_PARTITION"] = PARTITION
os.environ["IGN_PARTITION"] = PARTITION
os.environ["ROVER_ID"] = "ika-test-rover"

RELIABLE = QoSProfile(depth=50, reliability=ReliabilityPolicy.RELIABLE)
MAP_LATCHED = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
# Inside the terrain keep-clear start zone and inert_01 circle; the hand-placed
# box at x >= 5 stays outside.
POLYGON = [(1.0, 0.0), (4.5, 0.0), (4.5, 2.8), (1.0, 2.8)]
TARGET_ID = "inert_01"
MAX_ANOMALY_ERROR_M = 0.35        # anomaly position vs. target ground truth
REACTION_WALL_S = 60.0            # after the first zone: ~20 s sim at headless RTF ~0.35
LETHAL = 100                      # /global_costmap/costmap OccupancyGrid: lethal (254) is published as 100
MIN_VALID_OF_REACHABLE = 0.98
MAX_BODY_UNSCANNED_M2 = 0.5
SURVEY_WALL_TIMEOUT_S = 2400.0
ZONE_BLOCKED_REASON = "reachable only through a suspected-hazard keep-out zone, not entered"

# Humble Nav2 action servers abort in their SIGINT cleanup when a behavior is still
# publishing (EXP_SURVEY_003 attempt 11: rcl_action feedback; R14 regression zr2:
# rcl publisher). Only these exact signatures after SIGINT are tolerated.
TEARDOWN_ABORTS = ("feedback publisher is invalid", "failed to publish message: failed to publish data")


def target_xy():
    path = os.path.join(get_package_share_directory("rover_simulation"), "config", "synthetic_ground_targets.yaml")
    with open(path, encoding="utf-8") as f:
        targets = yaml.safe_load(f)["targets"]
    t = next(t for t in targets if t["id"] == TARGET_ID)
    return float(t["x"]), float(t["y"])


def footprint():
    path = os.path.join(get_package_share_directory("rover_description"), "config", "sandbox_dimensions.yaml")
    with open(path, encoding="utf-8") as f:
        return [tuple(map(float, p)) for p in yaml.safe_load(f)["base_envelope"]["navigation_footprint_xy_m"]]


def point_in_polygon(x, y, poly):
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


@pytest.mark.launch_test
def generate_test_description():
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("rover_bringup"), "launch", "sim.launch.py")
        ),
        launch_arguments={"headless": "true", "navigation": "true"}.items(),
    )
    return launch.LaunchDescription([sim, launch_testing.actions.ReadyToTest()])


class TestHazardKeepout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = node = rclpy.create_node("r14_hazard_probe")
        cls.truth = None
        cls.statuses, cls.grids, cls.anomalies, cls.zones = [], [], [], []
        cls.costmap = None
        cls.first_zone_wall = None
        cls.covered_after_reaction = 0
        cls.target = target_xy()
        cls.footprint = footprint()
        node.create_subscription(Odometry, "/sim/ground_truth/odometry", cls.on_truth, 10)
        node.create_subscription(SurveyStatus, "/mission/survey_status", cls.statuses.append, RELIABLE)
        node.create_subscription(SurveyGrid, "/mapping/survey_state", cls.grids.append, MAP_LATCHED)
        node.create_subscription(GroundAnomalyArray, "/perception/ground_anomalies", cls.anomalies.append, RELIABLE)
        node.create_subscription(HazardZoneArray, "/mapping/hazard_zones", cls.on_zones, MAP_LATCHED)
        node.create_subscription(OccupancyGrid, "/global_costmap/costmap", lambda m: setattr(cls, "costmap", m),
                                 MAP_LATCHED)
        cls.survey = ActionClient(node, SurveyArea, "survey_area")
        assert cls.spin_until(lambda: cls.truth is not None, 240), "simulation did not start"
        assert cls.survey.wait_for_server(timeout_sec=240), "no survey_area server"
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

    @classmethod
    def on_zones(cls, msg):
        cls.zones.append(msg)
        if msg.zones and cls.first_zone_wall is None:
            cls.first_zone_wall = time.monotonic()

    @classmethod
    def on_truth(cls, msg):
        cls.truth = msg
        if cls.first_zone_wall is None or time.monotonic() < cls.first_zone_wall + REACTION_WALL_S:
            return
        # Independent of the survey node: ground-truth footprint over the target.
        p, q = msg.pose.pose.position, msg.pose.pose.orientation
        yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        dx, dy = cls.target[0] - p.x, cls.target[1] - p.y
        u = math.cos(yaw) * dx + math.sin(yaw) * dy
        v = -math.sin(yaw) * dx + math.cos(yaw) * dy
        if point_in_polygon(u, v, cls.footprint):
            cls.covered_after_reaction += 1

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    @classmethod
    def spin_until(cls, predicate, wall_timeout):
        deadline = time.monotonic() + wall_timeout
        while time.monotonic() < deadline and not predicate():
            rclpy.spin_once(cls.node, timeout_sec=0.05)
        return predicate()

    def latest(self, mission_id):
        mine = [s for s in self.statuses if s.mission_id == mission_id]
        return mine[-1] if mine else None

    def costmap_at(self, x, y):
        m = self.costmap
        ix = int((x - m.info.origin.position.x) / m.info.resolution)
        iy = int((y - m.info.origin.position.y) / m.info.resolution)
        if not (0 <= ix < m.info.width and 0 <= iy < m.info.height):
            return -1
        return m.data[iy * m.info.width + ix]

    def test_suspected_hazard_becomes_a_keepout_and_the_survey_goes_around(self):
        mission = "r14-keepout"
        goal = SurveyArea.Goal()
        goal.header.frame_id = "map"
        goal.mission_id = mission
        goal.boundary.points = [Point32(x=float(x), y=float(y)) for x, y in POLYGON]
        sent = self.survey.send_goal_async(goal)
        self.assertTrue(self.spin_until(sent.done, 30))
        handle = sent.result()
        self.assertTrue(handle.accepted)
        result = handle.get_result_async()
        started = time.monotonic()
        self.started_wall = time.time()
        self.spin_until(result.done, SURVEY_WALL_TIMEOUT_S)
        if not result.done():
            handle.cancel_goal_async()
            self.spin_until(lambda: False, 3.0)
            self.fail("survey did not finish")
        self.spin_until(lambda: False, 3.0)
        wrapped = result.result()
        final = self.latest(mission)
        reachable = max(final.reachable_area_m2, 1e-6)

        anomalies = {}
        for msg in self.anomalies:
            for a in msg.anomalies:
                anomalies[a.anomaly_id] = a
        zones = self.zones[-1].zones if self.zones else []
        tx, ty = self.target
        print(f"EXP_HAZARD_001: {time.monotonic() - started:.0f} s wall; status {wrapped.status} phase "
              f"{final.phase} code {final.completion_code}; reachable {final.reachable_area_m2:.2f} valid "
              f"{final.valid_scanned_area_m2:.2f} unknown {final.unknown_area_m2:.2f} unreachable "
              f"{final.unreachable_area_m2:.2f} m2, suspected {final.suspected_hazard_count}", flush=True)
        for a in anomalies.values():
            print(f"EXP_HAZARD_001 anomaly {a.anomaly_id}: ({a.position.x:.2f}, {a.position.y:.2f}) error "
                  f"{math.hypot(a.position.x - tx, a.position.y - ty):.2f} m, uncertainty "
                  f"{a.position_uncertainty_m:.2f} m, confidence {a.confidence:.2f}, n {a.observation_count}, "
                  f"source {a.evidence_source}", flush=True)
        for z in zones:
            pts = [(p.x, p.y) for p in z.boundary.points]
            r = max(math.hypot(x - sum(p[0] for p in pts) / len(pts), y - sum(p[1] for p in pts) / len(pts))
                    for x, y in pts)
            print(f"EXP_HAZARD_001 zone {z.zone_id}: class {z.classification}, {len(pts)} vertices, "
                  f"circumradius {r:.2f} m, contains target {point_in_polygon(tx, ty, pts)}", flush=True)
        cost = self.costmap_at(tx, ty) if self.costmap is not None else -1
        print(f"EXP_HAZARD_001: global costmap at target {cost}; ground-truth footprint over target after "
              f"reaction: {self.covered_after_reaction} samples; detail '{final.detail}'", flush=True)

        # Anomaly (baseline stand-in): one, near the target, never a confirmed mine.
        self.assertEqual(len(anomalies), 1, list(anomalies))
        a = next(iter(anomalies.values()))
        self.assertLessEqual(math.hypot(a.position.x - tx, a.position.y - ty), MAX_ANOMALY_ERROR_M)
        self.assertGreaterEqual(a.observation_count, 4)
        self.assertLess(a.confidence, 1.0)
        self.assertEqual(a.evidence_source, "rover_core_deterministic_baseline_until_ai_b4")
        # Zone: suspected (not confirmed), contains the target, in the Nav2 costmap.
        self.assertEqual(len(zones), 1)
        self.assertEqual(zones[0].classification, HazardZone.SUSPECTED_HAZARD)
        self.assertTrue(point_in_polygon(tx, ty, [(p.x, p.y) for p in zones[0].boundary.points]))
        self.assertGreaterEqual(cost, LETHAL)
        # Motion: replanned around it; the body stays out once the reaction time passed.
        self.assertIsNotNone(re.search(r"hazard replans: (lane|hole) [1-9]", final.detail), final.detail)
        self.assertEqual(self.covered_after_reaction, 0)
        in_zone = float(re.search(r"body in keep-out after reaction ([0-9.]+) m2", final.detail).group(1))
        self.assertEqual(in_zone, 0.0)
        body = float(re.search(r"body on unscanned ground ([0-9.]+) m2", final.detail).group(1))
        self.assertLessEqual(body, MAX_BODY_UNSCANNED_M2)
        # Outcome: keep-out reported as unreachable, the rest of the polygon covered.
        keepout = float(re.search(r"hazard keep-out ([0-9.]+) m2", final.detail).group(1))
        self.assertGreater(keepout, 0.0)
        self.assertGreaterEqual(final.unreachable_area_m2 + 1e-6, keepout)
        self.assertGreaterEqual(final.suspected_hazard_count, 1)
        self.assertEqual(wrapped.status, GoalStatus.STATUS_SUCCEEDED)
        # Rule 7 (ADR 2026-11-23 R14 Bölge Tepkisi): ground a probe could reach only
        # through the zone is not entered and ends the survey partial with that reason.
        # The ADR revised test_sim_survey before the R14 acceptance but missed this test,
        # which still expected completed; acceptance r14k1-3 ended partial for 0.1 m2
        # next to the zone in 3/3 runs (EXP_HAZARD_001 Deneme 5). Revised to the same
        # rule: partial only for that cause (unknown within the completion share,
        # route-unreachable 0, reason in the detail), otherwise completed.
        zone_blocked = float(re.search(r"only through keep-out ([0-9.]+) m2", final.detail).group(1))
        if zone_blocked > 0:
            self.assertEqual(final.phase, "partial", final.detail)
            self.assertEqual(final.completion_code, "PARTIAL_UNSCANNED_OR_UNREACHABLE")
            self.assertIn(ZONE_BLOCKED_REASON, final.detail)
            self.assertLessEqual(final.unknown_area_m2 + final.degraded_area_m2, 0.02 * reachable + 1e-6)
            self.assertEqual(float(re.search(r"route-unreachable ([0-9.]+) m2", final.detail).group(1)), 0.0)
        else:
            self.assertEqual(final.phase, "completed", final.detail)
        # Scanned share of the reachable ground: valid no-indication cells plus the
        # suspected cells outside the keep-out zones (scanned, with an indication; the
        # grid marks them over the detector footprint, wider than the zone). Counting
        # valid cells alone made a target-free metric of it (run 2: 0.967 with 0.28 m2
        # suspected and unknown 0.00); the threshold is unchanged.
        grid = self.grids[-1]
        self.assertIn(SurveyGrid.SUSPECTED_HAZARD, set(grid.cells))
        res = grid.info.resolution
        zone_pts = [[(p.x, p.y) for p in z.boundary.points] for z in zones]
        suspected_out = 0
        for k, cell in enumerate(grid.cells):
            if cell != SurveyGrid.SUSPECTED_HAZARD:
                continue
            cx = grid.info.origin.position.x + (k % grid.info.width + 0.5) * res
            cy = grid.info.origin.position.y + (k // grid.info.width + 0.5) * res
            if point_in_polygon(cx, cy, POLYGON) and not any(point_in_polygon(cx, cy, z) for z in zone_pts):
                suspected_out += 1
        scanned = final.valid_scanned_area_m2 + suspected_out * res * res
        print(f"EXP_HAZARD_001: suspected outside zones {suspected_out * res * res:.2f} m2, scanned / reachable "
              f"{scanned / reachable:.3f}", flush=True)
        self.assertGreaterEqual(scanned / reachable, MIN_VALID_OF_REACHABLE)
        self.assertNotRegex(final.detail.replace("not a safety certification", ""),
                            r"(?i)\b(safe|clear|cleared|mine-free)\b")
        # R13 per-mission map archive (mission_map_recorder): saved once the survey ended,
        # every layer present and verified, the evidence grid equal to the last published one.
        root = Path(os.path.expanduser("~")) / ".ros" / "ika_mission_maps"
        path = None
        deadline = time.monotonic() + 30.0
        while time.monotonic() < deadline:
            path = map_archive.latest_archive(root, mission)
            if path is not None and path.stat().st_mtime >= self.started_wall:
                break
            path = None
            self.spin_until(lambda: False, 1.0)
        self.assertIsNotNone(path, f"no map archive for {mission} under {root}")
        manifest, grids, points, archived_zones = map_archive.load_archive(path)
        print(f"EXP_HAZARD_001: map archive {path}: layers {sorted(manifest['layers'])}, points "
              f"{0 if points is None else len(points.xyz)}", flush=True)
        self.assertEqual(manifest["missing"], [])
        self.assertEqual((manifest["outcome"]["phase"], manifest["outcome"]["completion_code"]),
                         (final.phase, final.completion_code))  # completed, or partial for rule 7 only
        self.assertEqual(grids["survey_state"].data.reshape(-1).tolist(), list(grid.cells))
        self.assertEqual([z["zone_id"] for z in archived_zones], [z.zone_id for z in zones])
        self.assertGreater(len(points.xyz), 0)


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_processes_exit_cleanly(self, proc_info, proc_output):
        # Teardown tolerances of test_sim_survey, plus bt_navigator (below).
        for info in proc_info:
            if info.process_name.startswith("collision_monitor") and info.returncode == -11:
                continue
            # Humble rcl_action teardown race after SIGINT (same signature in both Nav2
            # action servers; bt_navigator seen in EXP_HAZARD_001 run 2).
            if info.process_name.startswith(("behavior_server", "bt_navigator")) and info.returncode == -6:
                text = "".join(o.text.decode(errors="replace") for o in proc_output
                               if o.process_name == info.process_name)
                if "signal_handler(SIGINT" in text and any(sig in text for sig in TEARDOWN_ABORTS):
                    continue
            if shutdown_checks.known_teardown_abort(info, proc_output):
                continue
            self.assertNotIn(info.returncode, (-6, -11), f"{info.process_name} crashed")
