import pytest

from gs_backend.contract import ContractError


def test_registry_has_all_topics(contract):
    # MQTT 1.2.0 (ADR 2026-12-03): 12 topics of 1.1.0 + mapping_cloud (inbound, live 3D map);
    # 1.3.0 (W12 proposal): + navigation_georeference (inbound, retained).
    assert len(contract.topics) == 14
    assert len(contract.inbound_topics()) == 10
    assert contract["mapping_cloud"].qos == 0 and not contract["mapping_cloud"].retain
    assert contract["navigation_georeference"].retain
    assert contract.contract_version == "1.3.0"
    assert all(t.path.startswith("rover/ika-dev-test/") for t in contract.topics.values())


def test_commands_are_never_retained_in_registry(contract):
    assert all(not t.retain for t in contract.topics.values() if t.is_command)


def test_build_valid_navigate(contract):
    data = {
        "mission_id": "m1",
        "coordinate_system": "local_map",
        "frame_id": "map",
        "target": {"x_m": 5, "y_m": 3, "yaw_rad": 0},
    }
    msg = contract.build_command("command_navigate", data)
    assert msg["rover_id"] == "ika-dev-test"
    assert msg["schema_version"] == "1.0.0"


def test_navigate_without_target_is_rejected(contract):
    data = {"mission_id": "m1", "coordinate_system": "local_map", "frame_id": "map"}
    with pytest.raises(ContractError):
        contract.build_command("command_navigate", data)


def test_only_command_topics_can_be_built(contract):
    with pytest.raises(KeyError):
        contract.build_command("telemetry_status", {})
