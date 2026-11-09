"""Gateway command slice: MQTT command intake rules and the Nav2 bridge.

Intake tests need no ROS graph. Bridge tests run the real Gateway node against
an in-process fake NavigateToPose server and a recording MQTT stub (no broker,
no Nav2, no Gazebo); mission_status payloads are schema-checked.
"""

import json
from pathlib import Path
import threading
import time
import uuid

from action_msgs.srv import CancelGoal
from nav2_msgs.action import NavigateToPose
import pytest
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.parameter import Parameter

from rover_gateway import commands
from rover_gateway.contract import envelope
from rover_gateway.telemetry_node import TelemetryGateway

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


@pytest.fixture
def bridge(contract):
    rclpy.init()
    gateway = TelemetryGateway(contract, ROVER_ID, "gazebo", RecordingClient())
    gateway.connected = True
    server_node = rclpy.create_node("fake_nav2")
    fake = FakeNav2(server_node)
    # Nav2's cancel-all is the action's own cancel service; ActionServer provides it.
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(gateway)
    executor.add_node(server_node)
    thread = threading.Thread(target=executor.spin, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not gateway.navigate.server_is_ready() and time.monotonic() < deadline:
        time.sleep(0.05)
    yield gateway, fake
    fake.closed = True
    time.sleep(0.2)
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


def test_unsupported_commands_fail_explicitly(bridge, contract):
    gateway, _ = bridge
    send(gateway, contract, "command_return_home",
         {"mission_id": "home", "home_reference": "configured_home", "reason": "operator_request"})
    wgs = {"mission_id": "wgs", "coordinate_system": "wgs84", "target": {"latitude_deg": 41.0, "longitude_deg": 29.0}}
    send(gateway, contract, "command_navigate", wgs)
    survey = json.loads((Path(__file__).resolve().parents[4] / "interfaces" / "examples"
                         / "command_survey_area.json").read_text())["data"]
    survey["mission_id"] = "survey"
    send(gateway, contract, "command_survey_area", survey)
    expected = {"home": commands.ERR_HOME_NOT_CONFIGURED, "wgs": commands.ERR_WGS84_UNSUPPORTED,
                "survey": commands.ERR_SURVEY_UNAVAILABLE}
    for mission_id, code in expected.items():
        assert wait_for(lambda m=mission_id: missions(gateway, contract, m)), mission_id
        last = missions(gateway, contract, mission_id)[-1]
        assert (last["state"], last["error_code"]) == ("failed", code)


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
