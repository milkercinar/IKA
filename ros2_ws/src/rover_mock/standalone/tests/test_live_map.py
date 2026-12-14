"""Fake live 3D map (MQTT 1.2.0 mapping_cloud, ADR 2026-12-03): same data shape as the Gazebo Gateway."""

import base64
import json
import shutil
from pathlib import Path

import yaml

from rover_mock_gateway import live_map
from rover_mock_gateway.contract import Contract, envelope, find_repo_root
from rover_mock_gateway.fake_rover import FakeRover

ROVER_ID = "ika-test"
STAMP = "2026-12-03T12:00:00Z"


class RecordingClient:
    def __init__(self):
        self.sent = []

    def publish(self, path, payload, qos, retain):
        self.sent.append((path, json.loads(payload), qos, retain))


def contract():
    return Contract(find_repo_root(), ROVER_ID)


def test_data_is_schema_valid_and_decodes_back():
    m = live_map.FakeLiveMap()
    m.observe(0.0, 0.0)
    data = m.data(STAMP)
    c = contract()
    assert c.errors(c["mapping_cloud"], envelope(ROVER_ID, data)) == []
    assert data["encoding"] == "uint16le_xyz_cm" and data["scale_m"] == 0.01 and data["frame_id"] == "map"
    assert len(base64.b64decode(data["points_b64"])) == 6 * data["point_count"]
    back = live_map.decode_points(data)
    original = m.points()
    assert len(back) == len(original) == data["point_count"] and not data["truncated"]
    # 1 cm packing: every point comes back within half a centimetre (+ origin rounding to 1 mm).
    assert max(max(abs(a - b) for a, b in zip(p, q)) for p, q in zip(back, original)) < 0.007


def test_the_canonical_example_decodes_like_the_gateway():
    example = json.loads((find_repo_root() / "interfaces/examples/mapping_cloud.json").read_text())
    pts = live_map.decode_points(example["data"])
    assert len(pts) == example["data"]["point_count"] == 4
    assert [round(v, 2) for v in pts[0]] == [1.0, 2.0, 0.1]  # origin + (0, 300, 0) cm


def test_map_grows_only_where_the_rover_went():
    m = live_map.FakeLiveMap()
    assert m.observe(0.0, 0.0)
    first = len(m.seen)
    assert not m.maybe_observe(0.5, 0.0)  # less than 1 m: not looked at again
    assert m.maybe_observe(5.0, 0.0)
    assert len(m.seen) > first
    xs = [p[0] for p in m.points()]
    assert max(xs) <= 5.0 + live_map.SEE_RADIUS_M + live_map.VOXEL_M
    assert min(xs) >= -live_map.SEE_RADIUS_M - live_map.VOXEL_M


def test_obstacles_stand_up_from_the_ground_when_seen():
    m = live_map.FakeLiveMap()
    m.observe(6.0, 3.0)  # the rock at (6, 3), 0.6 m high
    near_rock = [p for p in m.points() if abs(p[0] - 6.0) < 0.4 and abs(p[1] - 3.0) < 0.4]
    ground = live_map.ground_z(6.0, 3.0)
    assert max(p[2] for p in near_rock) > ground + 0.5


def test_big_map_is_cut_to_max_points_and_says_so():
    m = live_map.FakeLiveMap(max_points=500)
    m.observe(0.0, 0.0)
    data = m.data(STAMP)
    assert data["truncated"] is True
    assert data["point_count"] == 500 < data["source_point_count"]


def test_empty_map_is_still_valid():
    data = live_map.FakeLiveMap().data(STAMP)
    c = contract()
    assert data["point_count"] == 0 and data["points_b64"] == ""
    assert c.errors(c["mapping_cloud"], envelope(ROVER_ID, data)) == []


def test_full_size_message_stays_near_the_adr_budget():
    # ADR 2026-12-03: at most 40 000 points, about 320 kB per message in base64.
    m = live_map.FakeLiveMap()
    for x in range(-30, 31, 4):
        for y in range(-30, 31, 4):
            m.observe(float(x), float(y))
    data = m.data(STAMP)
    assert data["truncated"] and data["point_count"] == live_map.MAX_POINTS
    size = len(json.dumps(envelope(ROVER_ID, data)))
    assert 300_000 < size < 340_000


def test_fake_rover_publishes_the_map_with_the_contract_qos():
    c = contract()
    rover = FakeRover(c, ROVER_ID, "fake", (0.0, 0.0), 100.0)
    rover.client = RecordingClient()
    rover.step(0.1)
    rover.publish_live_map()
    sent = [s for s in rover.client.sent if s[0] == c["mapping_cloud"].path]
    assert len(sent) == 1
    _, message, qos, retain = sent[0]
    assert (qos, retain) == (0, False)
    assert c.errors(c["mapping_cloud"], message) == []
    assert message["data"]["point_count"] > 1000


def test_no_map_without_the_contract_topic(tmp_path: Path):
    # Like the Gazebo Gateway: a 1.1.0 contract (no mapping_cloud) means no live map.
    root = find_repo_root()
    (tmp_path / "compatibility").mkdir()
    raw = yaml.safe_load((root / "compatibility/mqtt_contract.yaml").read_text())
    raw["topics"].pop("mapping_cloud")
    (tmp_path / "compatibility/mqtt_contract.yaml").write_text(yaml.safe_dump(raw))
    shutil.copytree(root / "interfaces", tmp_path / "interfaces")
    old = Contract(tmp_path, ROVER_ID)
    rover = FakeRover(old, ROVER_ID, "fake", None, 100.0)
    rover.client = RecordingClient()
    assert rover.live_map is None
    rover.publish_live_map()
    assert rover.client.sent == []
