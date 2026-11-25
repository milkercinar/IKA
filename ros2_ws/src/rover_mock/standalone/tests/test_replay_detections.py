"""The detections replay keeps the recorded detections and only renews the envelope."""

from rover_mock_gateway.contract import Contract, find_repo_root
from rover_mock_gateway.replay_detections import DEFAULT_SAMPLE, MAX_GAP_S, load_gaps, load_messages, renew

ROOT = find_repo_root()
SAMPLE = ROOT / DEFAULT_SAMPLE


def test_every_replayed_message_is_schema_valid_for_our_rover():
    contract = Contract(ROOT, "ika-dev-test")
    topic = contract["perception_detections"]
    messages = load_messages(SAMPLE)
    assert len(messages) == 131
    for message in messages:
        out = renew(message, "ika-dev-test")
        assert contract.errors(topic, out) == []
        assert out["rover_id"] == "ika-dev-test"
        assert out["message_id"] != message["message_id"]
        assert out["data"] == message["data"]  # detections are not touched


def test_gaps_follow_the_recording_and_long_pauses_are_shortened():
    messages = load_messages(SAMPLE)
    gaps = load_gaps(SAMPLE, messages)
    assert len(gaps) == len(messages)
    assert gaps[0] == 0.0
    assert all(0.0 <= g <= MAX_GAP_S for g in gaps)
    assert abs(gaps[1] - 0.064) < 1e-6  # 52.076 s -> 52.140 s in detections_index.csv
