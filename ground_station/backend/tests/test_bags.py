"""Kayitlar (bag) listesi ve CSV/Excel indirme."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from gs_backend.bags import export_file, list_bags
from gs_backend.main import create_app

METADATA = """\
rosbag2_bagfile_information:
  version: 5
  storage_identifier: sqlite3
  duration:
    nanoseconds: 101462625559
  starting_time:
    nanoseconds_since_epoch: 1794147620758209387
  message_count: 965
  topics_with_message_count:
    - topic_metadata:
        name: /vehicle/battery
        type: sensor_msgs/msg/BatteryState
      message_count: 88
    - topic_metadata:
        name: /localization/pose
        type: geometry_msgs/msg/PoseWithCovarianceStamped
      message_count: 877
"""


@pytest.fixture
def bags_dir(tmp_path):
    bag = tmp_path / "demo_drive"
    bag.mkdir()
    (bag / "metadata.yaml").write_text(METADATA)
    (bag / "demo_drive_0.db3").write_bytes(b"x" * 10)
    export = tmp_path / "demo_drive_csv"
    export.mkdir()
    (export / "localization_pose.csv").write_text("t_s,x\n0.0,1.0\n")
    (export / "demo_drive.xlsx").write_bytes(b"xlsx")
    (export / "summary.json").write_text("{}")  # listede gorunmemeli
    (tmp_path / "bos_klasor").mkdir()  # metadata.yaml yok -> atlanir
    (tmp_path / "secret.csv").write_text("gizli")  # klasor disi, indirilemez
    return tmp_path


def test_list_bags_reads_metadata(bags_dir):
    [bag] = list_bags(bags_dir)
    assert bag["name"] == "demo_drive"
    assert bag["duration_s"] == 101.5
    assert bag["message_count"] == 965
    assert bag["start_time"] == "2026-11-08T14:20:20Z"
    assert bag["size_bytes"] > 0
    assert [t["name"] for t in bag["topics"]] == ["/localization/pose", "/vehicle/battery"]
    assert bag["exports"] == ["demo_drive.xlsx", "localization_pose.csv"]


def test_list_bags_missing_dir_is_empty(tmp_path):
    assert list_bags(tmp_path / "yok") == []


def test_export_file_blocks_path_escape(bags_dir):
    assert export_file(bags_dir, "demo_drive", "localization_pose.csv") is not None
    assert export_file(bags_dir, "demo_drive", "../secret.csv") is None
    assert export_file(bags_dir, "demo_drive", "summary.json") is None
    assert export_file(bags_dir, "yok", "localization_pose.csv") is None


class IdleTransport:
    """Broker'siz en kucuk transport: bag uclari transport'a hic dokunmaz."""

    def __init__(self):
        self.listeners = []
        self.state = None
        # create_app also reads these (3D cloud folder, event log, silence clock).
        self.settings = SimpleNamespace(cloud_dir=None)
        self.events = SimpleNamespace(recent=lambda limit=200: [])
        self.watch = SimpleNamespace(tick=lambda: None)

    def start(self):
        pass

    def stop(self):
        pass


@pytest.fixture
def client(bags_dir):
    with TestClient(create_app(transport=IdleTransport(), bags_dir=bags_dir)) as c:
        yield c


def test_api_bags_lists_bags(client):
    response = client.get("/api/bags")
    assert response.status_code == 200
    assert [b["name"] for b in response.json()] == ["demo_drive"]


def test_api_bag_file_download(client):
    response = client.get("/api/bags/demo_drive/files/localization_pose.csv")
    assert response.status_code == 200
    assert response.text == "t_s,x\n0.0,1.0\n"
    assert "demo_drive_localization_pose.csv" in response.headers["content-disposition"]


def test_api_bag_file_missing_is_404(client):
    assert client.get("/api/bags/demo_drive/files/yok.csv").status_code == 404
    assert client.get("/api/bags/demo_drive/files/summary.json").status_code == 404


def test_api_excel_name_is_not_doubled(client):
    response = client.get("/api/bags/demo_drive/files/demo_drive.xlsx")
    assert response.status_code == 200
    assert 'filename="demo_drive.xlsx"' in response.headers["content-disposition"]
