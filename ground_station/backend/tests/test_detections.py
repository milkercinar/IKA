"""A recorded AI detection message passes the backend's checks and reaches the snapshot."""

import json

from conftest import ROVER_ID, iso

from gs_backend.state import RoverState, Verdict


def sample_line(repo_root, index: int) -> dict:
    lines = (repo_root / "ai/samples/ground_station_v0.1/detections.jsonl").read_text().splitlines()
    return json.loads(lines[index])


def test_recorded_detection_is_accepted_for_our_rover(repo_root, contract):
    state = RoverState(contract)
    msg = {**sample_line(repo_root, 0), "rover_id": ROVER_ID, "timestamp": iso()}
    verdict, _ = state.ingest(contract["perception_detections"], json.dumps(msg).encode(), False)
    assert verdict == Verdict.ACCEPTED
    stored = state.snapshot()["topics"]["perception_detections"]["message"]
    assert [d["class_id"] for d in stored["data"]["detections"]] == ["person", "backpack"]


def test_recording_with_its_own_rover_id_is_rejected(repo_root, contract):
    # This is why the replay tool rewrites rover_id: ika-dev-ilker is not our rover.
    state = RoverState(contract)
    msg = sample_line(repo_root, 0)
    verdict, _ = state.ingest(contract["perception_detections"], json.dumps(msg).encode(), False)
    assert verdict == Verdict.ROVER_ID_MISMATCH
