"""Contract tests: the Fake Rover reads the exact registry and schemas from the repo."""

import pytest

from rover_mock_gateway.contract import Contract, envelope, find_repo_root

ROVER_ID = "ika-test"


@pytest.fixture(scope="module")
def contract():
    return Contract(find_repo_root(), ROVER_ID)


def test_registry_has_14_topics(contract):
    # MQTT 1.2.0 (ADR 2026-12-03) added mapping_cloud to the 12 topics of 1.1.0;
    # 1.3.0 (W12 proposal) adds the retained navigation_georeference.
    assert len(contract.topics) == 14
    assert contract["navigation_georeference"].retain is True
    assert contract["mapping_cloud"].qos == 0 and contract["mapping_cloud"].retain is False


def test_topic_paths_use_rover_id(contract):
    for topic in contract.topics.values():
        assert topic.path.startswith(f"rover/{ROVER_ID}/")


def test_valid_navigate_command_passes(contract):
    data = {"mission_id": "mission-test01", "coordinate_system": "local_map",
            "frame_id": "map", "target": {"x_m": 5.0, "y_m": 3.0, "yaw_rad": 0.0}}
    message = envelope(ROVER_ID, data)
    assert contract.errors(contract["command_navigate"], message) == []


def test_navigate_without_target_fails(contract):
    data = {"mission_id": "mission-test01", "coordinate_system": "local_map",
            "frame_id": "map"}
    message = envelope(ROVER_ID, data)
    assert contract.errors(contract["command_navigate"], message) != []
