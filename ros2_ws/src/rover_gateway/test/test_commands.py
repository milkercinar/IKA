"""Gateway command slice: MQTT command intake rules and the Nav2 bridge.

Intake tests need no ROS graph. Bridge tests run the real Gateway node against
an in-process fake NavigateToPose server and a recording MQTT stub (no broker,
no Nav2, no Gazebo); mission_status payloads are schema-checked.
"""

import json
import math
from pathlib import Path
import threading
import time
import uuid

from action_msgs.srv import CancelGoal
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid, Path as PathMsg
from geometry_msgs.msg import PoseStamped
from rover_interfaces.action import SurveyArea
from rover_interfaces.msg import GroundAnomaly, GroundAnomalyArray, SurveyStatus
import pytest
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.parameter import Parameter

from rover_gateway import commands
from rover_gateway.contract import envelope
from rover_gateway.telemetry_node import REFRESHED, TelemetryGateway

from test_telemetry import ROVER_ID, SourceTreeContract  # noqa: E402  (same test directory)


@pytest.fixture(scope="module")
def contract():
    return SourceTreeContract()


def command(contract, key, data, rover_id=ROVER_ID):
    message = envelope(rover_id, data)
    return contract[key].path, json.dumps(message).encode(), message


def navigate_data(mission_id="m1", x=1.0, y=2.0, yaw=0.0):
    return {"mission_id": mission_id, "coordinate_system": "local_map", "frame_id": "map",
            "target": {"x_m": x, "y_m": y, "yaw_rad": yaw}}


# ---------- intake (no ROS graph) ----------

def test_valid_navigate_is_accepted_once(contract):
    intake = commands.CommandIntake(contract, ROVER_ID)
    path, payload, _ = command(contract, "command_navigate", navigate_data())
    parsed = intake.parse(path, payload, retained=False)
    assert isinstance(parsed, commands.Command) and parsed.key == "command_navigate" and parsed.mission_id == "m1"
    assert intake.parse(path, payload, retained=False) is None  # duplicate message_id


def test_retained_unknown_and_non_json_are_ignored(contract):
    intake = commands.CommandIntake(contract, ROVER_ID)
    path, payload, _ = command(contract, "command_navigate", navigate_data())
    assert intake.parse(path, payload, retained=True) is None
    assert intake.parse(f"rover/{ROVER_ID}/telemetry/pose", payload, retained=False) is None
    assert intake.parse(path, b"not json", retained=False) is None


def test_invalid_and_foreign_commands_are_rejected_with_mission_id(contract):
    intake = commands.CommandIntake(contract, ROVER_ID)
    bad = navigate_data()
    bad["frame_id"] = "odom"
    path, payload, _ = command(contract, "command_navigate", bad)
    rejection = intake.parse(path, payload, retained=False)
    assert isinstance(rejection, commands.Rejection) and rejection.error_code == commands.ERR_INVALID_COMMAND
    assert rejection.mission_id == "m1"
    path, payload, _ = command(contract, "command_navigate", navigate_data(), rover_id="other-rover")
    # The path is ours but the envelope names another rover.
    rejection = intake.parse(path, payload, retained=False)
    assert rejection.error_code == commands.ERR_ROVER_ID_MISMATCH


EXAMPLES = Path(__file__).resolve().parents[4] / "interfaces" / "examples"
COMMAND_EXAMPLES = {
    "mission_navigate.json": "command_navigate",
    "mission_navigate_wgs84.json": "command_navigate",
    "command_stop.json": "command_stop",
    "command_return_home.json": "command_return_home",
    "command_survey_area.json": "command_survey_area",
}


def test_every_command_example_passes_intake_once_and_never_retained(contract):
    """R9 acceptance 1 and 3: the canonical command examples go through the Gateway's own
    intake; the same message_id never runs twice and a retained command is ignored."""
    for example, key in COMMAND_EXAMPLES.items():
        message = json.loads((EXAMPLES / example).read_text())
        message["rover_id"] = ROVER_ID  # examples use a placeholder rover id
        intake = commands.CommandIntake(contract, ROVER_ID)
        path = contract[key].path
        payload = json.dumps(message).encode()
        assert intake.parse(path, payload, retained=True) is None, example
        parsed = intake.parse(path, payload, retained=False)
        assert isinstance(parsed, commands.Command) and parsed.key == key, (example, parsed)
        assert parsed.mission_id == message["data"]["mission_id"]
        assert intake.parse(path, payload, retained=False) is None, f"{example} ran twice"


def test_negative_command_cases_are_rejected_with_the_mission_id(contract):
    """The mandatory negative cases of interfaces/tests/validate_examples.py, through the intake."""
    mixed = json.loads((EXAMPLES / "mission_navigate.json").read_text())
    mixed["data"]["target"]["latitude_deg"] = 41.0
    wgs_survey = json.loads((EXAMPLES / "command_survey_area.json").read_text())
    wgs_survey["data"]["coordinate_system"] = "wgs84"
    for message, key in ((mixed, "command_navigate"), (wgs_survey, "command_survey_area")):
        message["rover_id"] = ROVER_ID
        intake = commands.CommandIntake(contract, ROVER_ID)
        rejection = intake.parse(contract[key].path, json.dumps(message).encode(), retained=False)
        assert isinstance(rejection, commands.Rejection), key
        assert rejection.error_code == commands.ERR_INVALID_COMMAND
        assert rejection.mission_id == message["data"]["mission_id"]


def test_rover_produced_examples_validate_with_the_gateway_loader(contract):
    for key, example in (("mission_status", "mission_status.json"), ("mission_survey_status", "mission_survey_status.json"),
                         ("navigation_survey_route", "navigation_survey_route.json"),
                         ("perception_ground_anomalies", "perception_ground_anomalies.json")):
        assert contract.errors(contract[key], json.loads((EXAMPLES / example).read_text())) == [], example


def test_home_parsing_and_progress(contract):
    assert commands.parse_home("") is None and commands.parse_home(" 1.5, -2 ") == (1.5, -2.0)
    assert commands.progress_percent(None, 3.0) == 0.0
    assert commands.progress_percent(4.0, 1.0) == 75.0
    assert commands.progress_percent(4.0, 9.0) == 0.0
    data = commands.mission_data("m1", "running", 42.0, "x")
    assert contract.errors(contract["mission_status"], envelope(ROVER_ID, data)) == []


# ---------- bridge with a fake Nav2 server ----------

class RecordingClient:
    def __init__(self):
        self.published = []

    def publish(self, topic, payload, qos=0, retain=False):
        self.published.append((topic, json.loads(payload), retain))

    def subscribe(self, *_args, **_kwargs):
        pass


class FakeNav2:
    """NavigateToPose server: x == 99 runs until cancelled, x == 98 aborts, else succeeds.

    Like Nav2's bt_navigator, a newer goal ends a running one (aborted)."""

    def __init__(self, node):
        self.goals = []
        self.cancel_requests = 0
        self.closed = False
        group = ReentrantCallbackGroup()
        self.server = ActionServer(
            node, NavigateToPose, "navigate_to_pose", self.execute, callback_group=group,
            goal_callback=lambda _goal: GoalResponse.ACCEPT,
            cancel_callback=self.on_cancel,
        )

    def on_cancel(self, _handle):
        self.cancel_requests += 1
        return CancelResponse.ACCEPT

    def execute(self, handle):
        self.goals.append(handle.request.pose)
        index = len(self.goals)
        feedback = NavigateToPose.Feedback()
        x = handle.request.pose.pose.position.x
        for remaining in (4.0, 2.0, 1.0):
            feedback.distance_remaining = remaining
            handle.publish_feedback(feedback)
            time.sleep(0.15)
        if x == 99.0:
            while not handle.is_cancel_requested and len(self.goals) == index and not self.closed:
                time.sleep(0.05)
            if handle.is_cancel_requested:
                handle.canceled()
            else:
                handle.abort()  # preempted by a newer goal, or test teardown
        elif x == 98.0:
            handle.abort()
        else:
            handle.succeed()
        return NavigateToPose.Result()


class FakeSurvey:
    """SurveyArea server: publishes /mission/survey_status and a route like rover_survey.

    First boundary vertex x == 99 runs until cancelled; x == 97 also runs until cancelled but
    never publishes a status (a stop before the first status); x == 98 is rejected; else completes."""

    def __init__(self, node):
        self.node = node
        self.closed = False
        self.cancels = 0
        self.status_pub = node.create_publisher(SurveyStatus, "/mission/survey_status", 10)
        self.route_pub = node.create_publisher(PathMsg, "/navigation/survey_route", 10)
        self.anomaly_pub = node.create_publisher(GroundAnomalyArray, "/perception/ground_anomalies", 10)

        def on_goal(goal):
            return GoalResponse.REJECT if goal.boundary.points[0].x == 98.0 else GoalResponse.ACCEPT

        def on_cancel(_h):
            self.cancels += 1
            return CancelResponse.ACCEPT
        self.server = ActionServer(node, SurveyArea, "survey_area", self.execute, callback_group=ReentrantCallbackGroup(),
                                   goal_callback=on_goal, cancel_callback=on_cancel)

    def status(self, mission_id, phase, progress, code=""):
        s = SurveyStatus()
        s.header.frame_id = "map"
        s.mission_id, s.phase, s.progress_percent, s.completion_code = mission_id, phase, progress, code
        s.requested_area_m2, s.reachable_area_m2, s.valid_scanned_area_m2 = 12.0, 11.0, 11.0 * progress / 100
        s.unknown_area_m2, s.unreachable_area_m2 = 11.0 - s.valid_scanned_area_m2, 1.0
        s.detail = "Reachable cells visited under policy (not a safety certification)" if phase == "partial" else "Surveying"
        self.status_pub.publish(s)

    def execute(self, handle):
        goal = handle.request
        if goal.boundary.points[0].x == 96.0:  # refused by the survey node itself (battery warning level)
            handle.abort()
            result = SurveyArea.Result()
            result.completed, result.completion_code = False, "BATTERY_LOW"
            return result
        if goal.boundary.points[0].x == 97.0:
            while not handle.is_cancel_requested and not self.closed:
                time.sleep(0.05)
            handle.canceled() if handle.is_cancel_requested else handle.abort()
            return SurveyArea.Result()
        path = PathMsg()
        path.header.frame_id = "map"
        for p in goal.boundary.points:
            pose = PoseStamped()
            pose.pose.position.x, pose.pose.position.y = p.x, p.y
            path.poses.append(pose)
        self.route_pub.publish(path)
        for progress in (10.0, 50.0):
            if handle.is_cancel_requested or self.closed:
                break
            self.status(goal.mission_id, "surveying", progress)
            if progress == 50.0:
                self.anomaly_pub.publish(anomaly_array("odom"))  # wrong frame: never sent
                self.anomaly_pub.publish(anomaly_array("map"))
            time.sleep(1.1)
        if goal.boundary.points[0].x == 99.0:
            while not handle.is_cancel_requested and not self.closed:
                self.status(goal.mission_id, "surveying", 50.0)
                time.sleep(0.2)
            handle.canceled() if handle.is_cancel_requested else handle.abort()
            return SurveyArea.Result()
        self.status(goal.mission_id, "partial", 90.0, "PARTIAL_UNSCANNED_OR_UNREACHABLE")
        time.sleep(0.3)
        handle.succeed()
        result = SurveyArea.Result()
        result.completed, result.completion_code = False, "PARTIAL_UNSCANNED_OR_UNREACHABLE"
        return result


def anomaly_array(frame="map"):
    msg = GroundAnomalyArray()
    msg.header.frame_id = frame
    for anomaly_id, n, detector in (("anomaly-001", 6, "ground_detector_0"), ("anomaly-002", 0, "ground_detector_0"),
                                    ("anomaly-003", 4, "")):
        a = GroundAnomaly()
        a.header.frame_id = frame
        a.anomaly_id, a.observation_count, a.detector_id = anomaly_id, n, detector
        a.position.x, a.position.y = 3.1, 1.44
        a.position_uncertainty_m, a.confidence = 0.2, 0.71
        a.evidence_source = "rover_core_deterministic_baseline_until_ai_b4"
        msg.anomalies.append(a)
    return msg


def test_ground_anomalies_conversion_keeps_only_observed_suspected_indications(contract):
    data = commands.ground_anomalies_data("sv-a", anomaly_array("map"))
    assert [a["anomaly_id"] for a in data["anomalies"]] == ["anomaly-001"]  # no observations / no detector id: left out
    a = data["anomalies"][0]
    assert a["classification"] == "suspected_hazard" and a["observation_count"] == 6 and 0 <= a["confidence"] < 1
    assert contract.errors(contract["perception_ground_anomalies"], envelope(ROVER_ID, data)) == []
    assert commands.ground_anomalies_data("sv-a", anomaly_array("odom")) is None
    empty = GroundAnomalyArray()
    empty.header.frame_id = "map"
    assert commands.ground_anomalies_data("sv-a", empty) is None


@pytest.fixture
def bridge(contract):
    rclpy.init()
    gateway = TelemetryGateway(contract, ROVER_ID, "gazebo", RecordingClient())
    gateway.connected = True
    server_node = rclpy.create_node("fake_nav2")
    fake = FakeNav2(server_node)
    survey = FakeSurvey(server_node)
    fake.survey = survey
    # Nav2's cancel-all is the action's own cancel service; ActionServer provides it.
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(gateway)
    executor.add_node(server_node)
    thread = threading.Thread(target=executor.spin, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not (gateway.navigate.server_is_ready() and gateway.survey.server_is_ready()) and time.monotonic() < deadline:
        time.sleep(0.05)
    yield gateway, fake
    fake.closed = True
    fake.survey.closed = True
    time.sleep(1.5)  # let fake execute loops finish before the nodes are destroyed
    executor.shutdown()
    gateway.destroy_node()
    server_node.destroy_node()
    rclpy.shutdown()


def send(gateway, contract, key, data):
    path, payload, _ = command(contract, key, data)

    class Msg:
        topic, retain = path, False

    Msg.payload = payload
    gateway.on_message(None, None, Msg)


def missions(gateway, contract, mission_id=None):
    out = []
    for topic, message, retain in gateway.client.published:
        if topic == contract["mission_status"].path:
            assert retain is True
            assert contract.errors(contract["mission_status"], message) == []
            if mission_id is None or message["data"]["mission_id"] == mission_id:
                out.append(message["data"])
    return out


def wait_for(predicate, timeout=10.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.05)
    return predicate()


def test_navigate_runs_to_completion(bridge, contract):
    gateway, fake = bridge
    send(gateway, contract, "command_navigate", navigate_data("nav-ok", x=1.0, y=2.0, yaw=1.0))
    assert wait_for(lambda: any(m["state"] == "completed" for m in missions(gateway, contract, "nav-ok")))
    states = [m["state"] for m in missions(gateway, contract, "nav-ok")]
    assert states[:2] == ["accepted", "running"] and states[-1] == "completed"
    assert missions(gateway, contract, "nav-ok")[-1]["progress_percent"] == 100.0
    goal = fake.goals[-1]
    assert goal.header.frame_id == "map" and (goal.pose.position.x, goal.pose.position.y) == (1.0, 2.0)
    assert goal.pose.orientation.z == pytest.approx(0.4794, abs=1e-3)


def test_stop_cancels_the_nav2_goal(bridge, contract):
    gateway, fake = bridge
    send(gateway, contract, "command_navigate", navigate_data("nav-hold", x=99.0))
    assert wait_for(lambda: any(m["state"] == "running" for m in missions(gateway, contract, "nav-hold")))
    assert gateway.mission_active()
    send(gateway, contract, "command_stop", {"mission_id": "nav-hold", "reason": "operator_request"})
    assert wait_for(lambda: any(m["state"] == "cancelled" for m in missions(gateway, contract, "nav-hold")))
    assert wait_for(lambda: fake.cancel_requests >= 1), "Nav2 goal was not cancelled"
    assert missions(gateway, contract, "nav-hold")[-1]["detail"] == "Stopped: operator_request"


def test_new_navigate_preempts_the_running_mission(bridge, contract):
    gateway, _ = bridge
    send(gateway, contract, "command_navigate", navigate_data("first", x=99.0))
    assert wait_for(lambda: any(m["state"] == "running" for m in missions(gateway, contract, "first")))
    send(gateway, contract, "command_navigate", navigate_data("second", x=3.0))
    assert wait_for(lambda: any(m["state"] == "completed" for m in missions(gateway, contract, "second")))
    first = missions(gateway, contract, "first")[-1]
    assert (first["state"], first["error_code"]) == ("cancelled", commands.ERR_PREEMPTED)


def test_nav2_abort_is_a_failed_mission(bridge, contract):
    gateway, _ = bridge
    send(gateway, contract, "command_navigate", navigate_data("nav-bad", x=98.0))
    assert wait_for(lambda: any(m["state"] == "failed" for m in missions(gateway, contract, "nav-bad")))
    assert missions(gateway, contract, "nav-bad")[-1]["error_code"] == commands.ERR_NAV2_ABORTED


def test_nav2_abort_names_the_reason_from_the_traversability_grid(bridge, contract):
    """ADR 2026-12-03: an abort at a lethal goal cell is GOAL_NOT_TRAVERSABLE, with a readable detail."""
    gateway, _ = bridge
    grid = OccupancyGrid()
    grid.info.resolution, grid.info.width, grid.info.height = 1.0, 20, 20
    grid.info.origin.position.x, grid.info.origin.position.y = 90.0, -5.0
    grid.info.origin.orientation.w = 1.0
    data = [0] * 400
    data[7 * 20 + 8] = 100  # the cell holding (98, 2)
    grid.data = data
    gateway.traversability = grid
    send(gateway, contract, "command_navigate", navigate_data("nav-steep", x=98.0, y=2.0))
    assert wait_for(lambda: any(m["state"] == "failed" for m in missions(gateway, contract, "nav-steep")))
    last = missions(gateway, contract, "nav-steep")[-1]
    assert last["error_code"] == commands.ERR_GOAL_NOT_TRAVERSABLE
    assert "impassable" in last["detail"]


def test_grid_value_and_abort_reasons():
    data = list(range(12))  # 4 x 3, row-major
    assert commands.grid_value((0.0, 0.0, 0.0), 0.5, 4, 3, data, 0.1, 0.1) == 0
    assert commands.grid_value((0.0, 0.0, 0.0), 0.5, 4, 3, data, 1.9, 1.4) == 11
    assert commands.grid_value((0.0, 0.0, 0.0), 0.5, 4, 3, data, 2.1, 0.1) is None
    assert commands.grid_value((0.0, 0.0, 0.0), 0.5, 4, 3, data, -0.1, 0.1) is None
    # rotated grid: +90 deg, the grid x axis points along map +y
    assert commands.grid_value((0.0, 0.0, math.pi / 2), 0.5, 4, 3, data, -0.1, 1.9) == 3
    assert commands.nav_abort_reason(False, None, 2.0)[0] == commands.ERR_NAV2_ABORTED
    assert commands.nav_abort_reason(True, None, None)[0] == commands.ERR_GOAL_OUTSIDE_MAP
    code, detail = commands.nav_abort_reason(True, 100, 1.64)
    assert code == commands.ERR_GOAL_NOT_TRAVERSABLE and detail.endswith("Stopped 1.6 m from the goal.")
    code, detail = commands.nav_abort_reason(True, 40, None)
    assert code == commands.ERR_GOAL_NOT_REACHED and "not observed" not in detail
    assert "not observed" in commands.nav_abort_reason(True, -1, 3.0)[1]


def test_unsupported_commands_fail_explicitly(bridge, contract):
    gateway, _ = bridge
    send(gateway, contract, "command_return_home",
         {"mission_id": "home", "home_reference": "configured_home", "reason": "operator_request"})
    wgs = {"mission_id": "wgs", "coordinate_system": "wgs84", "target": {"latitude_deg": 41.0, "longitude_deg": 29.0}}
    send(gateway, contract, "command_navigate", wgs)
    survey = survey_data("survey-old-policy")
    survey["policy_version"] = "survey-policy-v9"
    send(gateway, contract, "command_survey_area", survey)
    expected = {"home": commands.ERR_HOME_NOT_CONFIGURED, "wgs": commands.ERR_WGS84_UNSUPPORTED,
                "survey-old-policy": commands.ERR_POLICY_MISMATCH}
    for mission_id, code in expected.items():
        assert wait_for(lambda m=mission_id: missions(gateway, contract, m)), mission_id
        last = missions(gateway, contract, mission_id)[-1]
        assert (last["state"], last["error_code"]) == ("failed", code)


def survey_data(mission_id, first_x=0.0):
    data = json.loads((Path(__file__).resolve().parents[4] / "interfaces" / "examples"
                       / "command_survey_area.json").read_text())["data"]
    data["mission_id"] = mission_id
    data["boundary"][0]["x_m"] = first_x
    return data


def surveys(gateway, contract, mission_id):
    out = []
    for topic, message, retain in gateway.client.published:
        if topic == contract["mission_survey_status"].path:
            assert retain is True and contract.errors(contract["mission_survey_status"], message) == []
            if message["data"]["mission_id"] == mission_id:
                out.append(message["data"])
    return out


def test_survey_runs_through_the_action(bridge, contract):
    gateway, _ = bridge
    send(gateway, contract, "command_survey_area", survey_data("sv-1"))
    assert wait_for(lambda: any(m["state"] == "completed" for m in missions(gateway, contract, "sv-1")), 15)
    states = [m["state"] for m in missions(gateway, contract, "sv-1")]
    assert states[:2] == ["accepted", "running"]
    status = surveys(gateway, contract, "sv-1")
    assert status and status[0]["state"] == "running" and status[0]["policy_version"] == "survey-policy-v0.1"
    final = status[-1]
    assert (final["state"], final["phase"], final["completion_code"]) == (
        "completed", "partial", "PARTIAL_UNSCANNED_OR_UNREACHABLE")
    assert "safe" not in final["detail"].replace("not a safety certification", "")
    routes = [m for t, m, _ in gateway.client.published if t == contract["navigation_survey_route"].path]
    assert routes and contract.errors(contract["navigation_survey_route"], routes[0]) == []
    assert routes[0]["data"]["classification"] == "candidate_hazard_avoiding_route_not_safety_certification"
    # R9: the survey's suspected anomalies, schema-valid, not retained, sent once (unchanged list).
    sent = [(m, r) for t, m, r in gateway.client.published if t == contract["perception_ground_anomalies"].path]
    assert len(sent) == 1, sent
    message, retained = sent[0]
    assert retained is False and contract.errors(contract["perception_ground_anomalies"], message) == []
    assert message["data"]["mission_id"] == "sv-1"
    assert [a["anomaly_id"] for a in message["data"]["anomalies"]] == ["anomaly-001"]


def test_stop_cancels_a_running_survey(bridge, contract):
    gateway, fake = bridge
    send(gateway, contract, "command_survey_area", survey_data("sv-hold", first_x=99.0))
    assert wait_for(lambda: any(m["state"] == "running" for m in missions(gateway, contract, "sv-hold")))
    send(gateway, contract, "command_stop", {"mission_id": "sv-hold", "reason": "operator_request"})
    assert wait_for(lambda: missions(gateway, contract, "sv-hold")[-1]["state"] == "cancelled")
    assert wait_for(lambda: fake.survey.cancels >= 1), "SurveyArea goal was not cancelled"
    # R12: the retained survey status ends cancelled too, never left `running`.
    assert wait_for(lambda: surveys(gateway, contract, "sv-hold")[-1]["phase"] == "cancelled")
    final = surveys(gateway, contract, "sv-hold")[-1]
    assert final["state"] == "cancelled" and final["progress_percent"] < 100.0


def test_a_survey_stopped_before_its_first_status_still_ends_cancelled(bridge, contract):
    """R12 (EXP_GCS_003): without any survey node status the Gateway sent no survey status,
    so a Ground Station kept showing the previous survey as current."""
    gateway, fake = bridge
    data = survey_data("sv-early", first_x=97.0)
    send(gateway, contract, "command_survey_area", data)
    assert wait_for(lambda: any(m["state"] == "running" for m in missions(gateway, contract, "sv-early")))
    assert surveys(gateway, contract, "sv-early") == []
    send(gateway, contract, "command_stop", {"mission_id": "sv-early", "reason": "operator_request"})
    assert wait_for(lambda: missions(gateway, contract, "sv-early")[-1]["state"] == "cancelled")
    assert wait_for(lambda: surveys(gateway, contract, "sv-early"))
    final = surveys(gateway, contract, "sv-early")[-1]
    assert (final["state"], final["phase"], final["progress_percent"]) == ("cancelled", "cancelled", 0.0)
    areas = final["areas_m2"]
    assert areas["valid_scanned"] == 0.0 and areas["unknown"] == areas["requested"] > 0.0
    assert areas["requested"] == round(commands.polygon_area_m2(data["boundary"]), 2)
    assert "safe" not in final["detail"] and "clear" not in final["detail"]
    assert wait_for(lambda: fake.survey.cancels >= 1)


def test_a_survey_refused_for_low_battery_names_the_code(bridge, contract):
    """R12 (EXP_SURVEY_008): the survey node refuses a new survey at the battery warning level."""
    gateway, _ = bridge
    send(gateway, contract, "command_survey_area", survey_data("sv-battery", first_x=96.0))
    assert wait_for(lambda: missions(gateway, contract, "sv-battery")
                    and missions(gateway, contract, "sv-battery")[-1]["state"] == "failed")
    last = missions(gateway, contract, "sv-battery")[-1]
    assert last["error_code"] == "BATTERY_LOW" and "BATTERY_LOW" in last["detail"]
    assert wait_for(lambda: surveys(gateway, contract, "sv-battery"))
    final = surveys(gateway, contract, "sv-battery")[-1]
    assert (final["phase"], final["completion_code"], final["areas_m2"]["valid_scanned"]) == (
        "failed", "BATTERY_LOW", 0.0)


def test_polygon_area_and_provisional_status_are_schema_valid(contract):
    square = [{"x_m": 0.0, "y_m": 0.0}, {"x_m": 4.0, "y_m": 0.0}, {"x_m": 4.0, "y_m": 3.0}, {"x_m": 0.0, "y_m": 3.0}]
    assert commands.polygon_area_m2(square) == 12.0
    assert commands.polygon_area_m2(list(reversed(square))) == 12.0
    for state in ("cancelled", "failed"):
        data = commands.provisional_survey_status_data("sv-x", 12.0, state, "survey-policy-v0.1")
        assert contract.errors(contract["mission_survey_status"], envelope(ROVER_ID, data)) == []


def test_rejected_survey_polygon_fails(bridge, contract):
    gateway, _ = bridge
    send(gateway, contract, "command_survey_area", survey_data("sv-bad", first_x=98.0))
    assert wait_for(lambda: missions(gateway, contract, "sv-bad"))
    last = missions(gateway, contract, "sv-bad")[-1]
    assert (last["state"], last["error_code"]) == ("failed", commands.ERR_SURVEY_REJECTED)


def test_return_home_uses_only_the_configured_home(contract):
    rclpy.init()
    try:
        gateway = TelemetryGateway(contract, ROVER_ID, "gazebo", RecordingClient())
        assert gateway.home is None
        gateway.destroy_node()
        node = TelemetryGateway(contract, ROVER_ID, "gazebo", RecordingClient(),
                                parameter_overrides=[Parameter("home_xy", value="2.5,-1")])
        assert node.home == (2.5, -1.0)
        node.destroy_node()
    finally:
        rclpy.shutdown()


def test_without_nav2_navigate_fails_as_unavailable(contract):
    # Own DDS domain: the fake server of earlier tests may linger in discovery.
    rclpy.init(domain_id=(int(time.time()) % 50) + 150)
    try:
        gateway = TelemetryGateway(contract, ROVER_ID, "gazebo", RecordingClient())
        gateway.connected = True
        mission_id = f"m-{uuid.uuid4().hex[:6]}"
        send(gateway, contract, "command_navigate", navigate_data(mission_id))
        gateway.process_commands()
        last = missions(gateway, contract, mission_id)[-1]
        assert (last["state"], last["error_code"]) == ("failed", commands.ERR_NAV2_UNAVAILABLE)
        gateway.destroy_node()
    finally:
        rclpy.shutdown()


# ---------- R12: retained state stays fresh and comes back after a reconnect ----------

def sent_since(gateway, contract, mark, key):
    path = contract[key].path
    return [(m, r) for t, m, r in gateway.client.published[mark:] if t == path]


def test_contract_carries_the_stale_limits(contract):
    assert [contract[key].stale_after_seconds for key in REFRESHED] == [30.0, 30.0, 30.0]
    assert contract["perception_ground_anomalies"].stale_after_seconds is None


def test_latest_mission_state_is_refreshed_before_consumers_call_it_stale(bridge, contract):
    gateway, _ = bridge
    gateway.refresh_period = 1.0  # 10 s in service; stale_after_seconds is 30 s
    send(gateway, contract, "command_survey_area", survey_data("sv-fresh"))
    assert wait_for(lambda: any(m["state"] == "completed" for m in missions(gateway, contract, "sv-fresh")), 15)
    time.sleep(0.5)
    mark = len(gateway.client.published)
    time.sleep(2.5)
    for key in REFRESHED:  # a finished mission's result stays readable for a late Ground Station
        sent = sent_since(gateway, contract, mark, key)
        assert sent, f"{key} not refreshed"
        assert all(r is True and contract.errors(contract[key], m) == [] for m, r in sent)
        assert {m["data"]["mission_id"] for m, _ in sent} == {"sv-fresh"}
    assert sent_since(gateway, contract, mark, "mission_status")[-1][0]["data"]["state"] == "completed"
    assert sent_since(gateway, contract, mark, "mission_survey_status")[-1][0]["data"]["phase"] == "partial"
    assert sent_since(gateway, contract, mark, "perception_ground_anomalies") == []  # never retained or refreshed

    # A rejected command's status goes out once; the retained topic returns to the current mission.
    gateway.fail("other-mission", commands.ERR_INVALID_COMMAND, "test rejection")
    mark = len(gateway.client.published)
    time.sleep(2.5)
    assert {m["data"]["mission_id"] for m, _ in sent_since(gateway, contract, mark, "mission_status")} == {"sv-fresh"}

    # A newer mission replaces the older one: the old survey state is no longer refreshed.
    send(gateway, contract, "command_navigate", navigate_data("nav-after", x=1.0, y=2.0))
    assert wait_for(lambda: any(m["state"] == "completed" for m in missions(gateway, contract, "nav-after")), 15)
    mark = len(gateway.client.published)
    time.sleep(2.5)
    assert {m["data"]["mission_id"] for m, _ in sent_since(gateway, contract, mark, "mission_status")} == {"nav-after"}
    assert sent_since(gateway, contract, mark, "mission_survey_status") == []
    assert sent_since(gateway, contract, mark, "navigation_survey_route") == []


def test_reconnect_restores_retained_state_and_the_current_anomaly_list(bridge, contract):
    gateway, fake = bridge
    send(gateway, contract, "command_survey_area", survey_data("sv-reconnect", first_x=99.0))  # runs until stopped
    assert wait_for(lambda: sent_since(gateway, contract, 0, "perception_ground_anomalies"), 15)
    assert wait_for(lambda: sent_since(gateway, contract, 0, "navigation_survey_route"), 5)
    gateway.on_disconnect(None, None, 1)  # broker lost
    time.sleep(1.5)
    mark = len(gateway.client.published)
    time.sleep(1.5)
    assert gateway.client.published[mark:] == []  # nothing goes out while disconnected
    # The broker came back without its retained messages: a Ground Station connecting now
    # must see the mission, survey status and route again, and the current anomaly list.
    gateway.on_connect(gateway.client, None, {}, 0)
    keys = (*REFRESHED, "perception_ground_anomalies")
    assert wait_for(lambda: all(sent_since(gateway, contract, mark, key) for key in keys), 3.0), [
        key for key in keys if not sent_since(gateway, contract, mark, key)]
    for key in keys:
        for message, retained in sent_since(gateway, contract, mark, key):
            assert retained is contract[key].retain and contract.errors(contract[key], message) == []
            assert message["data"]["mission_id"] == "sv-reconnect"
    assert sent_since(gateway, contract, mark, "mission_status")[0][0]["data"]["state"] == "running"
    anomalies = sent_since(gateway, contract, mark, "perception_ground_anomalies")
    assert len(anomalies) == 1 and [a["anomaly_id"] for a in anomalies[0][0]["data"]["anomalies"]] == ["anomaly-001"]
    send(gateway, contract, "command_stop", {"mission_id": "sv-reconnect", "reason": "operator_request"})
    assert wait_for(lambda: missions(gateway, contract, "sv-reconnect")[-1]["state"] == "cancelled")
    assert wait_for(lambda: fake.survey.cancels >= 1)


def test_refresh_period_must_be_shorter_than_the_stale_limit(contract):
    rclpy.init()
    try:
        with pytest.raises(ValueError, match="retained_refresh_s"):
            TelemetryGateway(contract, ROVER_ID, "gazebo", RecordingClient(),
                             parameter_overrides=[Parameter("retained_refresh_s", value=30.0)])
    finally:
        rclpy.shutdown()


def test_anomaly_list_is_resent_during_a_survey_for_late_ground_stations(bridge, contract):
    gateway, fake = bridge
    gateway.refresh_period = 1.0
    send(gateway, contract, "command_survey_area", survey_data("sv-repeat", first_x=99.0))  # runs until stopped
    assert wait_for(lambda: sent_since(gateway, contract, 0, "perception_ground_anomalies"), 15)
    # unchanged list, sent again every refresh period (1 s); 10 s bounds a loaded machine
    assert wait_for(lambda: len(sent_since(gateway, contract, 0, "perception_ground_anomalies")) >= 3, 10)
    sent = sent_since(gateway, contract, 0, "perception_ground_anomalies")
    assert all(r is False and m["data"] == sent[0][0]["data"] for m, r in sent)
    send(gateway, contract, "command_stop", {"mission_id": "sv-repeat", "reason": "operator_request"})
    assert wait_for(lambda: missions(gateway, contract, "sv-repeat")[-1]["state"] == "cancelled")
    mark = len(gateway.client.published)
    time.sleep(2.5)
    assert sent_since(gateway, contract, mark, "perception_ground_anomalies") == []  # only during the survey
    assert wait_for(lambda: fake.survey.cancels >= 1)


def test_a_survey_replaced_by_a_new_mission_ends_its_survey_status_cancelled(bridge, contract):
    gateway, fake = bridge
    send(gateway, contract, "command_survey_area", survey_data("sv-old", first_x=99.0))  # runs until stopped
    assert wait_for(lambda: surveys(gateway, contract, "sv-old"), 15)
    send(gateway, contract, "command_navigate", navigate_data("nav-new", x=1.0, y=2.0))
    assert wait_for(lambda: missions(gateway, contract, "sv-old")[-1]["state"] == "cancelled")
    assert surveys(gateway, contract, "sv-old")[-1]["phase"] == "cancelled"
    assert missions(gateway, contract, "sv-old")[-1]["error_code"] == commands.ERR_PREEMPTED
    assert wait_for(lambda: fake.survey.cancels >= 1)


# EXP_NAV_031 (2026-12-09): stand-off point for an impassable operator goal.
def _pit_grid(res=0.2, n=60, pit=((5.0, 7.0), (5.0, 7.0))):
    """n x n grid at res from (0, 0); a lethal square (the pit and its margin), the rest free."""
    data = [0] * (n * n)
    (x0, x1), (y0, y1) = pit
    for r in range(n):
        for c in range(n):
            x, y = (c + 0.5) * res, (r + 0.5) * res
            if x0 <= x <= x1 and y0 <= y <= y1:
                data[r * n + c] = 100
    return (0.0, 0.0, 0.0), res, n, n, data


def test_standoff_keeps_turning_room_and_is_nearest_to_the_goal():
    origin, res, w, h, data = _pit_grid()
    s = commands.impassable_goal_standoff(origin, res, w, h, data, (6.0, 6.0), (10.0, 6.0), 1.3, 5.0, 0.6)
    assert s is not None
    # 1.3 m (cell centres) from the lethal square, i.e. 2.3 m from its centre along an axis: the nearest such cells
    edge = max(abs(s[0] - 6.0), abs(s[1] - 6.0))
    assert 2.25 <= edge <= 2.55
    assert math.hypot(s[0] - 6.0, s[1] - 6.0) <= 2.6
    assert s[0] > 7.0                                   # the rover's (east) side of the pit


def test_standoff_prefers_the_side_the_rover_comes_from():
    origin, res, w, h, data = _pit_grid()
    for rover, side in (((1.0, 6.0), lambda s: s[0] < 5.0), ((6.0, 11.0), lambda s: s[1] > 7.0),
                        ((6.0, 1.0), lambda s: s[1] < 5.0)):
        s = commands.impassable_goal_standoff(origin, res, w, h, data, (6.0, 6.0), rover, 1.3, 5.0, 0.6)
        assert s is not None and side(s), (rover, s)
        assert math.hypot(s[0] - 6.0, s[1] - 6.0) <= 2.6


def test_standoff_none_when_goal_passable_rotated_off_or_nothing_fits():
    origin, res, w, h, data = _pit_grid()
    assert commands.impassable_goal_standoff(origin, res, w, h, data, (2.0, 2.0), None, 1.3, 5.0, 0.6) is None
    assert commands.impassable_goal_standoff((0.0, 0.0, 0.3), res, w, h, data, (6.0, 6.0), None, 1.3, 5.0, 0.6) is None
    assert commands.impassable_goal_standoff(origin, res, w, h, data, (6.0, 6.0), None, 0.0, 5.0, 0.6) is None
    assert commands.impassable_goal_standoff(origin, res, w, h, data, (6.0, 6.0), None, 1.3, 1.5, 0.6) is None


def test_standoff_stays_in_the_rovers_free_region():
    """A trench across the whole grid: the stand-off point is on the rover's (east) side although the west side
    is nearer the goal."""
    origin, res, n, _, data = _pit_grid(pit=((5.0, 7.0), (-1.0, 99.0)))
    s = commands.impassable_goal_standoff(origin, res, n, n, data, (5.2, 6.0), (10.0, 6.0), 1.3, 5.0, 0.6)
    assert s is not None and s[0] > 7.0
    s = commands.impassable_goal_standoff(origin, res, n, n, data, (5.2, 6.0), None, 1.3, 5.0, 0.6)
    assert s is not None and s[0] < 5.0  # without a rover pose: simply the nearest


def test_lethal_goal_drives_to_a_standoff_then_reports_not_traversable(bridge, contract):
    gateway, nav2 = bridge
    origin, res, w, h, data = _pit_grid()
    grid = OccupancyGrid()
    grid.info.resolution, grid.info.width, grid.info.height = res, w, h
    grid.info.origin.orientation.w = 1.0
    grid.data = data
    gateway.traversability = grid
    send(gateway, contract, "command_navigate", navigate_data("nav-pit", x=6.0, y=6.0))
    assert wait_for(lambda: any(m["state"] == "failed" for m in missions(gateway, contract, "nav-pit")))
    last = missions(gateway, contract, "nav-pit")[-1]
    assert last["error_code"] == commands.ERR_GOAL_NOT_TRAVERSABLE
    assert "stand-off" in last["detail"]
    sent = nav2.goals[-1].pose.position
    assert math.hypot(sent.x - 6.0, sent.y - 6.0) > 2.0  # the stand-off point, not the pit centre


def test_goal_passable_from_the_standoff_is_driven_to(bridge, contract):
    gateway, nav2 = bridge
    origin, res, w, h, data = _pit_grid()
    grid = OccupancyGrid()
    grid.info.resolution, grid.info.width, grid.info.height = res, w, h
    grid.info.origin.orientation.w = 1.0
    grid.data = data
    gateway.traversability = grid
    before = len(nav2.goals)
    send(gateway, contract, "command_navigate", navigate_data("nav-near", x=6.0, y=6.0))
    assert wait_for(lambda: len(nav2.goals) > before)
    seen_near = OccupancyGrid()
    seen_near.info = grid.info
    seen_near.data = [0] * (w * h)  # seen from near range: no pit after all
    gateway.traversability = seen_near
    assert wait_for(lambda: any(m["state"] == "completed" for m in missions(gateway, contract, "nav-near")))
    final = nav2.goals[-1].pose.position
    assert (final.x, final.y) == (6.0, 6.0)


# EXP_NAV_035 option d (2026-12-09): no turn inside a narrow corridor (the ramp between its lethal side bands).
def _corridor_grid(free_width_m=1.6, x_range=(4.0, 8.0), res=0.2, n=80, centre_y=6.0, band_m=0.8):
    """n x n grid at res from (0, 0): two lethal bands band_m wide along x_range, free_width_m apart around
    centre_y (cell centres); the rest free."""
    data = [0] * (n * n)
    half = free_width_m / 2.0
    for r in range(n):
        for c in range(n):
            x, y = (c + 0.5) * res, (r + 0.5) * res
            if x_range[0] <= x <= x_range[1] and half < abs(y - centre_y) <= half + band_m:
                data[r * n + c] = 100
    return (0.0, 0.0, 0.0), res, n, n, data


def _line(x0, x1, y=6.0, step=0.1):
    n = int(round(abs(x1 - x0) / step))
    return [(x0 + (x1 - x0) * k / n, y) for k in range(n + 1)]


def _room(data, n, res, x, y):
    """Distance (cell centres) from (x, y) to the nearest lethal cell."""
    return min(math.hypot((c + 0.5) * res - x, (r + 0.5) * res - y)
               for r in range(n) for c in range(n) if data[r * n + c] >= 100)


def test_corridor_waypoints_before_and_after_a_narrow_lane_facing_along_it():
    origin, res, n, _, data = _corridor_grid()
    out = commands.narrow_corridor_waypoints(origin, res, n, n, data, _line(1.0, 12.0), 1.0, 1.3, 1.5, 1.0)
    assert len(out) == 2
    (xa, ya, yawa, sa), (xb, yb, yawb, sb) = out
    assert xa < 4.0 - 0.9 and xb > 8.0 + 0.9 and abs(ya - 6.0) < 1e-6 and abs(yb - 6.0) < 1e-6
    assert abs(yawa) < 0.05 and abs(yawb) < 0.05 and sa < sb
    assert _room(data, n, res, xa, ya) >= 1.3 and _room(data, n, res, xb, yb) >= 1.3
    # the other way round: same points, reversed order and heading
    back = commands.narrow_corridor_waypoints(origin, res, n, n, data, _line(12.0, 1.0), 1.0, 1.3, 1.5, 1.0)
    assert [round(w[0], 1) for w in back] == [round(xb, 1), round(xa, 1)]
    assert all(abs(abs(w[2]) - math.pi) < 0.05 for w in back)


def test_corridor_wide_enough_to_turn_or_short_gets_no_waypoint():
    origin, res, n, _, data = _corridor_grid(free_width_m=2.4)
    assert commands.narrow_corridor_waypoints(origin, res, n, n, data, _line(1.0, 12.0), 1.0, 1.3, 1.5, 1.0) == []
    origin, res, n, _, data = _corridor_grid(x_range=(6.0, 7.0))  # a 1 m gap between two obstacles
    assert commands.narrow_corridor_waypoints(origin, res, n, n, data, _line(1.0, 12.0), 1.0, 1.3, 1.5, 1.0) == []
    origin, res, n, _, data = _corridor_grid()
    assert commands.narrow_corridor_waypoints(origin, res, n, n, data, _line(1.0, 12.0), 1.0, 1.3, 0.0, 1.0) == []
    assert commands.narrow_corridor_waypoints((0.0, 0.0, 0.2), res, n, n, data, _line(1.0, 12.0),
                                              1.0, 1.3, 1.5, 1.0) == []


def test_corridor_entry_left_out_inside_the_lane_and_exit_left_out_before_the_goal():
    origin, res, n, _, data = _corridor_grid()
    inside = commands.narrow_corridor_waypoints(origin, res, n, n, data, _line(5.0, 12.0), 1.0, 1.3, 1.5, 1.0)
    assert len(inside) == 1 and inside[0][0] > 8.9  # started in the lane: only the way out
    to_goal = commands.narrow_corridor_waypoints(origin, res, n, n, data, _line(1.0, 7.5), 1.0, 1.3, 1.5, 1.0)
    assert len(to_goal) == 1 and to_goal[0][0] < 3.1  # goal in the lane: only the way in
    # a turning room that cannot be found within max_shift: no waypoint on that side (the old behaviour there)
    tight = commands.narrow_corridor_waypoints(origin, res, n, n, data, _line(1.0, 12.0), 1.0, 9.0, 1.5, 1.0)
    assert tight == []


def test_corridor_waypoint_is_driven_before_the_goal(bridge, contract):
    """The plan to the goal runs through a narrow lane: Nav2 gets the point before the lane, then the goal; from
    there the plan is read again and the point after the lane comes next, then the goal."""
    gateway, nav2 = bridge
    origin, res, n, _, data = _corridor_grid()
    grid = OccupancyGrid()
    grid.info.resolution, grid.info.width, grid.info.height = res, n, n
    grid.info.origin.orientation.w = 1.0
    grid.data = data
    gateway.traversability = grid

    def plan_from(x0):
        path = PathMsg()
        path.header.frame_id = "map"
        for x, y in _line(x0, 99.0, step=0.5):
            pose = PoseStamped()
            pose.pose.position.x, pose.pose.position.y = x, y
            path.poses.append(pose)
        gateway.plan = (path, time.monotonic() + 0.01)

    send(gateway, contract, "command_navigate", navigate_data("nav-lane", x=99.0, y=6.0))  # runs until replaced
    assert wait_for(lambda: len(nav2.goals) >= 1)
    plan_from(1.0)
    assert wait_for(lambda: any(g.pose.position.x < 4.0 for g in nav2.goals))
    entry = next(g.pose.position for g in nav2.goals if g.pose.position.x < 4.0)
    assert abs(entry.y - 6.0) < 1e-6
    assert wait_for(lambda: nav2.goals[-1].pose.position.x == 99.0 and len(nav2.goals) >= 3)  # on to the goal
    plan_from(entry.x)
    assert wait_for(lambda: any(8.9 < g.pose.position.x < 99.0 for g in nav2.goals))
    assert wait_for(lambda: nav2.goals[-1].pose.position.x == 99.0 and len(nav2.goals) >= 5)
    xs = [round(g.pose.position.x, 1) for g in nav2.goals]
    assert xs[0] == 99.0 and xs[1] < 4.0 and xs[2] == 99.0 and 8.9 < xs[3] < 99.0 and xs[4] == 99.0, xs
    states = [m["state"] for m in missions(gateway, contract, "nav-lane")]
    assert "failed" not in states and "cancelled" not in states and states[-1] == "running", states
