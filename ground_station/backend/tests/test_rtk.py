"""MQTT 1.3.0 (W12 proposal, GS-RTK-PREP-001): fix quality from `gnss`, georeference, RTK-vs-map gap."""

import pytest
from fastapi.testclient import TestClient

from gs_backend.gnss import gnss_guard, map_to_wgs84, wgs84_to_map
from gs_backend.main import create_app
from gs_backend.state import RoverState
from test_hardware import RecordingTransport, message, raw

GEOREF = {"frame_id": "map", "valid": True, "method": "sim_world_origin",
          "origin": {"latitude_deg": 41.0082, "longitude_deg": 28.9784}, "map_x_heading_deg": 90.0}


def wgs(lat, lon, fix=None):
    data = {"coordinate_system": "wgs84", "pose": {"latitude_deg": lat, "longitude_deg": lon},
            "linear_speed_mps": 0.0, "mission_id": None}
    if fix:
        data["gnss"] = {"fix_type": fix, "horizontal_accuracy_m": 0.02, "satellites_used": 24}
    return data


def local(x, y):
    return {"coordinate_system": "local_map", "frame_id": "map",
            "pose": {"x_m": x, "y_m": y, "z_m": 0.0, "yaw_rad": 0.0}, "linear_speed_mps": 0.0, "mission_id": None}


@pytest.mark.parametrize("receiver,fix,allowed", [
    (None, "unknown", False), ("none", "none", False), ("single", "gnss", False),
    ("dgps", "gnss", False), ("rtk_float", "rtk_float", False), ("rtk_fixed", "rtk_fixed", True)])
def test_fix_comes_from_the_receiver_field(receiver, fix, allowed):
    guard = gnss_guard(wgs(41.0, 29.0, receiver))
    assert guard["fix"] == fix and guard["absolute_allowed"] is allowed


@pytest.mark.parametrize("heading", [0.0, 90.0, 37.5, 270.0])
def test_map_and_wgs84_conversions_are_inverse(heading):
    g = {**GEOREF, "map_x_heading_deg": heading}
    lat, lon = map_to_wgs84(g, 12.3, -45.6)
    x, y = wgs84_to_map(g, lat, lon)
    assert abs(x - 12.3) < 1e-6 and abs(y + 45.6) < 1e-6


def test_heading_90_means_map_x_is_east():
    lat, lon = map_to_wgs84(GEOREF, 10.0, 0.0)
    assert lat == pytest.approx(41.0082) and lon > 28.9784
    lat, lon = map_to_wgs84(GEOREF, 0.0, 10.0)
    assert lon == pytest.approx(28.9784) and lat > 41.0082
    # ~10 m north is ~0.0000900 degrees at this latitude
    assert (lat - 41.0082) * 111_050 == pytest.approx(10.0, rel=0.01)


def test_gap_is_measured_only_with_rtk_fixed_and_valid_georeference():
    lat, lon = map_to_wgs84(GEOREF, 3.0, 4.0)
    ok = gnss_guard(wgs(lat, lon, "rtk_fixed"), GEOREF, local(3.0, 4.0))
    assert ok["overlap"]["gap_m"] == pytest.approx(0.0, abs=1e-3) and not ok["overlap"]["warn"]
    assert ok["georeference"]["usable"]
    far = gnss_guard(wgs(lat, lon, "rtk_fixed"), GEOREF, local(3.0, 3.0))
    assert far["overlap"]["gap_m"] == pytest.approx(1.0, abs=1e-3) and far["overlap"]["warn"]
    assert gnss_guard(wgs(lat, lon, "rtk_float"), GEOREF, local(3.0, 4.0))["overlap"] is None
    assert gnss_guard(wgs(lat, lon, "rtk_fixed"), {**GEOREF, "valid": False}, local(3.0, 4.0))["overlap"] is None
    assert gnss_guard(wgs(lat, lon, "rtk_fixed"), GEOREF, local(3.0, 4.0), georef_stale=True)["overlap"] is None
    assert gnss_guard(wgs(lat, lon, "rtk_fixed"), None, local(3.0, 4.0))["georeference"]["received"] is False


@pytest.fixture
def client(settings, contract):
    transport = RecordingTransport(settings, contract, RoverState(contract))
    with TestClient(create_app(transport=transport)) as c:
        c.transport = transport
        yield c


def test_api_gnss_reports_the_gap(client, contract):
    state = client.transport.state
    lat, lon = map_to_wgs84(GEOREF, 2.0, 0.0)
    state.ingest(contract["telemetry_pose"], raw(message(local(1.5, 0.0))), False)
    state.ingest(contract["telemetry_pose"], raw(message(wgs(lat, lon, "rtk_fixed"))), False)
    state.ingest(contract["navigation_georeference"], raw(message(GEOREF)), False)
    body = client.get("/api/gnss").json()
    assert body["absolute_allowed"] and body["georeference"]["usable"]
    assert body["overlap"]["gap_m"] == pytest.approx(0.5, abs=1e-3)
    assert body["accuracy_m"] == 0.02


def test_wgs84_navigate_stays_disabled_even_with_rtk_fixed(client, contract):
    state = client.transport.state
    state.ingest(contract["telemetry_pose"], raw(message(wgs(41.0, 29.0, "rtk_fixed"))), False)
    r = client.post("/api/missions/navigate", json={"coordinate_system": "wgs84",
                                                   "target": {"latitude_deg": 41.0, "longitude_deg": 29.0}})
    assert r.status_code == 409 and r.json()["detail"]["error"] == "WGS84_DISABLED"
