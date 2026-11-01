"""No-broker survey tests: geometry, three scenarios, stop and determinism."""

import json
import math
import uuid
from types import SimpleNamespace

import pytest

from rover_mock_gateway.contract import Contract, envelope, find_repo_root
from rover_mock_gateway.fake_rover import FakeRover
from rover_mock_gateway.survey import is_simple, point_in_polygon, polygon_area

ROVER_ID = "ika-test"
FIELD = [(0, 0), (12, 0), (12, 8), (0, 8)]   # 96 m² test field
FORBIDDEN_WORDS = ("safe", "clear", "mine_free", "mine-free")


class RecordingClient:
    def __init__(self):
        self.sent = []

    def publish(self, path, payload, qos, retain):
        self.sent.append((path, json.loads(payload), qos, retain))


def make_rover(scenario, seed=42):
    contract = Contract(find_repo_root(), ROVER_ID)
    rover = FakeRover(contract, ROVER_ID, "fake", (0.0, 0.0), 100.0, scenario, seed)
    rover.client = RecordingClient()
    return rover


def send_survey(rover, corners=FIELD, name="survey-1"):
    data = {"mission_id": "survey-test01", "coordinate_system": "local_map",
            "frame_id": "map", "policy_version": "survey-policy-v0.1",
            "boundary": [{"x_m": float(x), "y_m": float(y)} for x, y in corners]}
    message = envelope(ROVER_ID, data)
    message["message_id"] = str(uuid.uuid5(uuid.NAMESPACE_DNS, name))
    rover.on_message(None, None, SimpleNamespace(
        topic=rover.contract["command_survey_area"].path,
        payload=json.dumps(message).encode(), retain=False))


def run_to_end(rover, max_steps=20000):
    for _ in range(max_steps):
        if not rover.active():
            return
        rover.step(0.1)
    pytest.fail("survey did not finish")


def sent(rover, key):
    path = rover.contract[key].path
    return [msg["data"] for topic, msg, _, _ in rover.client.sent if topic == path]


# ---------- geometry ----------

def test_polygon_area_and_inside():
    assert polygon_area(FIELD) == 96.0
    assert point_in_polygon(6, 4, FIELD)
    assert not point_in_polygon(13, 4, FIELD)


def test_bow_tie_polygon_is_rejected():
    bow_tie = [(0, 0), (10, 10), (10, 0), (0, 10)]
    assert not is_simple(bow_tie)
    rover = make_rover("no_indication")
    send_survey(rover, bow_tie)
    assert rover.mission is None
    assert sent(rover, "mission_status")[-1]["error_code"] == "INVALID_SURVEY_POLYGON"


# ---------- scenarios ----------

def test_no_indication_completes_without_hazards():
    rover = make_rover("no_indication")
    send_survey(rover)
    run_to_end(rover)
    final = sent(rover, "mission_survey_status")[-1]
    assert (final["state"], final["phase"]) == ("completed", "completed")
    assert final["suspected_hazard_count"] == 0
    assert final["areas_m2"]["unreachable"] == 0
    assert final["areas_m2"]["valid_scanned"] >= 0.9 * final["areas_m2"]["requested"]
    assert sent(rover, "perception_ground_anomalies") == []
    for status in sent(rover, "mission_survey_status"):
        detail = status["detail"].lower().replace("not a safety certification", "")
        assert not any(word in detail for word in FORBIDDEN_WORDS)


def test_repeated_anomaly_keeps_one_id_and_replans():
    rover = make_rover("repeated_anomaly")
    send_survey(rover)
    target = rover.mission.survey.anomalies[0]
    closest = math.inf
    keep_out_seen = None
    for _ in range(20000):
        if not rover.active():
            break
        rover.step(0.1)
        if target.keep_out_m:
            keep_out_seen = target.keep_out_m
            closest = min(closest, math.dist((rover.x, rover.y), (target.zone_x, target.zone_y)))
    reports = sent(rover, "perception_ground_anomalies")
    assert len(reports) >= 2                               # seen more than once
    ids = {a["anomaly_id"] for r in reports for a in r["anomalies"]}
    assert ids == {"anomaly-0001"}                         # same id, not a new hazard
    assert reports[-1]["anomalies"][0]["observation_count"] == len(reports)
    assert closest > keep_out_seen                         # never drove into the keep-out
    phases = [s["phase"] for s in sent(rover, "mission_survey_status")]
    assert "replanning" in phases
    assert max(r["route_revision"] for r in sent(rover, "navigation_survey_route")) == 2
    final = sent(rover, "mission_survey_status")[-1]
    assert final["suspected_hazard_count"] == 1
    assert final["areas_m2"]["unreachable"] > 0


def test_unreachable_island_finishes_partial():
    rover = make_rover("unreachable_island")
    send_survey(rover)
    run_to_end(rover)
    final = sent(rover, "mission_survey_status")[-1]
    assert (final["state"], final["phase"]) == ("completed", "partial")
    assert final["completion_code"] == "PARTIAL_UNREACHABLE_SUBAREA"
    areas = final["areas_m2"]
    assert areas["unreachable"] > 0
    assert areas["reachable"] + areas["unreachable"] == pytest.approx(areas["requested"], abs=0.2)


def test_stop_cancels_survey():
    rover = make_rover("no_indication")
    send_survey(rover)
    for _ in range(50):
        rover.step(0.1)
    rover.on_message(None, None, SimpleNamespace(
        topic=rover.contract["command_stop"].path,
        payload=json.dumps(envelope(ROVER_ID, {"mission_id": "survey-test01",
                                               "reason": "operator_request"})).encode(),
        retain=False))
    final = sent(rover, "mission_survey_status")[-1]
    assert (final["state"], final["phase"]) == ("cancelled", "cancelled")
    assert sent(rover, "mission_status")[-1]["state"] == "cancelled"


def test_same_seed_gives_same_anomaly():
    def first_report(seed):
        rover = make_rover("repeated_anomaly", seed)
        send_survey(rover)
        run_to_end(rover)
        return sent(rover, "perception_ground_anomalies")[-1]["anomalies"]
    assert first_report(7) == first_report(7)
    assert first_report(7) != first_report(8)
