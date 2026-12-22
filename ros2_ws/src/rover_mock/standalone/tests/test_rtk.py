"""MQTT 1.3.0 (W12 proposal, GS-RTK-PREP-001): fake RTK quality and georeference."""

import json
import math

from rover_mock_gateway.contract import Contract, find_repo_root
from rover_mock_gateway.fake_rover import GNSS_FAKE, FakeRover, local_to_wgs84

ROVER_ID = "ika-test"


class RecordingClient:
    def __init__(self):
        self.sent = []

    def publish(self, path, payload, qos, retain):
        self.sent.append((path, json.loads(payload), qos, retain))


def rover(**kw):
    c = Contract(find_repo_root(), ROVER_ID)
    r = FakeRover(c, ROVER_ID, "fake", (0.0, 0.0), 100.0, "no_indication", 42)
    r.client = RecordingClient()
    for k, v in kw.items():
        setattr(r, k, v)
    return r


def sent(r, suffix):
    return [(m, retain) for path, m, _q, retain in r.client.sent if path.endswith(suffix)]


def wgs_poses(r):
    return [m["data"] for m, _ in sent(r, "telemetry/pose") if m["data"]["coordinate_system"] == "wgs84"]


def test_without_rtk_the_wgs84_pose_claims_no_fix():
    r = rover(wgs84_origin=(41.0, 29.0))
    r.publish_pose()
    (data,) = wgs_poses(r)
    assert "gnss" not in data


def test_every_rtk_value_is_schema_valid():
    for name in GNSS_FAKE:
        r = rover(wgs84_origin=(41.0, 29.0), rtk_fix=name)
        r.publish_pose()
        (data,) = wgs_poses(r)  # an invalid message would not be published at all
        assert data["gnss"]["fix_type"] == GNSS_FAKE[name]["fix_type"]


def test_georeference_is_retained_and_matches_the_pose_conversion():
    r = rover(wgs84_origin=(41.0082, 28.9784), rtk_fix="fixed")
    r.publish_georeference()
    ((msg, retain),) = sent(r, "navigation/georeference")
    g = msg["data"]
    assert retain and g["valid"] and g["method"] == "sim_world_origin" and g["map_x_heading_deg"] == 90.0
    # map +x is east: 10 m along x moves only the longitude.
    lat, lon = local_to_wgs84((g["origin"]["latitude_deg"], g["origin"]["longitude_deg"]), 10.0, 0.0)
    assert lat == g["origin"]["latitude_deg"] and lon > g["origin"]["longitude_deg"]


def test_no_georeference_without_wgs84_origin():
    r = rover()
    r.publish_georeference()
    assert sent(r, "navigation/georeference") == []


def test_rtk_offset_moves_only_the_wgs84_pose():
    r = rover(wgs84_origin=(41.0, 29.0), rtk_fix="fixed", rtk_offset=(0.6, -0.3))
    r.publish_pose()
    (data,) = wgs_poses(r)
    lat, lon = local_to_wgs84((41.0, 29.0), 0.0, 0.0)
    north_m = (data["pose"]["latitude_deg"] - lat) * 111_320.0
    east_m = (data["pose"]["longitude_deg"] - lon) * 111_320.0 * math.cos(math.radians(41.0))
    assert abs(east_m - 0.6) < 0.01 and abs(north_m + 0.3) < 0.01
