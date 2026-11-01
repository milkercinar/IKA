import time

from conftest import (
    local_pose_data,
    message,
    mission_status_data,
    raw,
    status_data,
    wgs84_pose_data,
)

from gs_backend.state import RoverState, Verdict


def test_valid_status_is_stored(contract):
    state = RoverState(contract)
    verdict, _ = state.ingest(contract["telemetry_status"], raw(message(status_data())), retained=False)
    assert verdict == Verdict.ACCEPTED
    assert state.snapshot()["topics"]["telemetry_status"]["stale"] is False


def test_invalid_json_is_rejected(contract):
    state = RoverState(contract)
    verdict, _ = state.ingest(contract["telemetry_status"], b"{not json", retained=False)
    assert verdict == Verdict.INVALID_JSON
    assert state.snapshot()["rejected"]["invalid_json"] == 1


def test_schema_invalid_is_rejected(contract):
    state = RoverState(contract)
    verdict, _ = state.ingest(contract["telemetry_status"], raw(message(status_data("flying"))), False)
    assert verdict == Verdict.SCHEMA_INVALID
    assert "telemetry_status" not in state.snapshot()["topics"]


def test_other_rover_is_rejected(contract):
    state = RoverState(contract)
    msg = message(status_data(), rover_id="someone-else")
    verdict, _ = state.ingest(contract["telemetry_status"], raw(msg), False)
    assert verdict == Verdict.ROVER_ID_MISMATCH


def test_duplicate_message_id_is_processed_once(contract):
    state = RoverState(contract)
    msg = raw(message(status_data()))
    assert state.ingest(contract["telemetry_status"], msg, False)[0] == Verdict.ACCEPTED
    assert state.ingest(contract["telemetry_status"], msg, True)[0] == Verdict.DUPLICATE


def test_stale_retained_state_is_rejected(contract):
    state = RoverState(contract)
    old = message(status_data(), seconds_ago=60)  # telemetry_status stale_after_seconds = 10
    verdict, _ = state.ingest(contract["telemetry_status"], raw(old), retained=True)
    assert verdict == Verdict.STALE_RETAINED


def test_fresh_retained_state_is_accepted(contract):
    state = RoverState(contract)
    fresh = message(status_data(), seconds_ago=2)
    assert state.ingest(contract["telemetry_status"], raw(fresh), retained=True)[0] == Verdict.ACCEPTED


def test_snapshot_marks_old_state_stale(contract):
    now = [time.time()]
    state = RoverState(contract, clock=lambda: now[0])
    state.ingest(contract["telemetry_status"], raw(message(status_data())), False)
    now[0] += 30
    assert state.snapshot()["topics"]["telemetry_status"]["stale"] is True


def test_local_and_wgs84_pose_are_kept_apart(contract):
    state = RoverState(contract)
    state.ingest(contract["telemetry_pose"], raw(message(local_pose_data(4, 5))), False)
    state.ingest(contract["telemetry_pose"], raw(message(wgs84_pose_data())), False)
    pose = state.snapshot()["pose"]
    assert pose["local_map"]["message"]["data"]["pose"]["x_m"] == 4
    assert pose["wgs84"]["message"]["data"]["pose"]["latitude_deg"] == 41.0


def test_mission_status_updates_history(contract):
    state = RoverState(contract)
    state.ingest(contract["mission_status"], raw(message(mission_status_data("m1", "completed"))), False)
    assert state.mission_list()[0]["state"] == "completed"
