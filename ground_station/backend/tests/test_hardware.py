"""Hardware delivery panel (hardware.py) and the GNSS guard (gnss.py), no broker needed."""

import pytest
from fastapi.testclient import TestClient

from conftest import message, raw, wgs84_pose_data

from gs_backend.events import EventLog, RoverWatch
from gs_backend.gnss import gnss_guard
from gs_backend.hardware import group_of, hardware_status
from gs_backend.main import create_app
from gs_backend.state import RoverState
from test_api import RecordingTransport

# ---- hardware.py -------------------------------------------------------------------


@pytest.mark.parametrize(
    "physical, selection, group",
    [
        ("verified", "selected", "olculdu"),
        ("received", "ordered", "geldi"),
        ("reported_present_unverified", "existing_platform_pending_identification", "geldi"),
        ("not_present", "ordered", "gelecek"),
        ("not_present", "selected", "gelecek"),
        ("not_present", "requirement_only", "gelmedi"),
        ("not_confirmed", "candidate", "gelmedi"),
        ("ordered", None, "gelecek"),
        ("broken_state", "requirement_only", "bilinmiyor"),  # never guessed
        (None, None, "bilinmiyor"),
    ],
)
def test_group_of(physical, selection, group):
    assert group_of(physical, selection) == group


def test_real_bom_is_read_and_nothing_is_called_measured(repo_root):
    status = hardware_status(repo_root)
    assert status["available"] is True
    by_key = {c["key"]: c for c in status["components"]}
    # Owner-reported but unverified items are "here, not measured"; sensors are not here.
    assert by_key["tracked_chassis"]["group"] == "geldi"
    assert by_key["embedded_compute"]["model"] == "NVIDIA_Jetson_Orin_NX_16GB"
    assert by_key["gnss_rtk"]["group"] == "gelmedi"
    assert by_key["lidar_4d_3d"]["group"] == "gelmedi"
    assert by_key["lidar_4d_3d"]["model"] == "TBD"
    assert sum(status["counts"].values()) == len(status["components"])
    # bom.yaml (2026-10-25) has nothing verified; the panel must not invent it.
    assert status["counts"]["olculdu"] == 0
    groups = [c["group"] for c in status["components"]]
    assert groups == sorted(groups, key=list(status["groups"]).index)


def test_missing_bom_is_reported_not_crashed(tmp_path):
    status = hardware_status(tmp_path)
    assert status["available"] is False
    assert status["components"] == []


# ---- gnss.py ---------------------------------------------------------------------


def test_guard_blocks_absolute_position_without_fix_field():
    guard = gnss_guard(wgs84_pose_data())
    assert guard["fix"] == "unknown"
    assert guard["absolute_allowed"] is False
    assert guard["wgs84_received"] is True
    assert "local_map" in guard["reason"]


def test_guard_allows_only_rtk_fixed(monkeypatch):
    import gs_backend.gnss as gnss

    for fix, allowed in [("none", False), ("gnss", False), ("rtk_float", False), ("rtk_fixed", True)]:
        monkeypatch.setattr(gnss, "fix_quality", lambda data, f=fix: f)
        assert gnss.gnss_guard(wgs84_pose_data())["absolute_allowed"] is allowed


def test_wgs84_pose_gives_one_warning_per_streak():
    log = EventLog()
    clock = [1000.0]
    watch = RoverWatch(log, silent_after_seconds=10, clock=lambda: clock[0])
    for _ in range(3):
        watch.on_accepted("telemetry_pose", message(wgs84_pose_data()))
    assert [e["kind"] for e in log.recent()].count("gnss_fix_low") == 1
    clock[0] += 20
    watch.tick()  # rover went silent
    watch.on_accepted("telemetry_pose", message(wgs84_pose_data()))
    assert [e["kind"] for e in log.recent()].count("gnss_fix_low") == 2


# ---- HTTP ------------------------------------------------------------------------


@pytest.fixture
def client(settings, contract):
    transport = RecordingTransport(settings, contract, RoverState(contract))
    with TestClient(create_app(transport=transport)) as c:
        c.transport = transport
        yield c


def test_api_hardware(client):
    body = client.get("/api/hardware").json()
    assert body["available"] is True
    assert body["source"] == "config/hardware/bom.yaml"
    assert set(body["counts"]) == {"olculdu", "geldi", "gelecek", "gelmedi", "bilinmiyor"}


def test_api_gnss_before_and_after_wgs84_pose(client, contract):
    assert client.get("/api/gnss").json()["wgs84_received"] is False
    client.transport.state.ingest(contract["telemetry_pose"], raw(message(wgs84_pose_data())), False)
    body = client.get("/api/gnss").json()
    assert body["wgs84_received"] is True
    assert body["absolute_allowed"] is False
