"""3D cloud sample files: what is on offer, download, and nothing else reachable."""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from test_api import RecordingTransport

from gs_backend.main import create_app
from gs_backend.state import RoverState


@pytest.fixture
def cloud_client(settings, contract, tmp_path):
    def make(cloud_dir):
        s = replace(settings, cloud_dir=cloud_dir)
        return TestClient(create_app(transport=RecordingTransport(s, contract, RoverState(contract))))
    return make


def test_sample_is_offered_and_marked_simulated(cloud_client, repo_root):
    with cloud_client(repo_root / "ai/samples/ground_station_v0.1") as client:
        info = client.get("/api/cloud").json()
    assert info["available"] is True
    assert info["simulated"] is True
    assert info["frame"] == "map"
    assert [f["name"] for f in info["files"]] == ["colorized_scan.ply", "colorized_map.ply"]


def test_ply_file_downloads(cloud_client, repo_root):
    with cloud_client(repo_root / "ai/samples/ground_station_v0.1") as client:
        response = client.get("/api/cloud/colorized_scan.ply")
    assert response.status_code == 200
    assert response.content.startswith(b"ply\nformat binary_little_endian 1.0")


def test_only_listed_files_can_be_downloaded(cloud_client, repo_root):
    with cloud_client(repo_root / "ai/samples/ground_station_v0.1") as client:
        assert client.get("/api/cloud/manifest.json").status_code == 404
        assert client.get("/api/cloud/..%2F..%2F.env").status_code == 404


def test_missing_folder_means_not_available(cloud_client, tmp_path):
    with cloud_client(tmp_path / "nothing-here") as client:
        assert client.get("/api/cloud").json() == {"available": False, "files": []}
        assert client.get("/api/cloud/colorized_map.ply").status_code == 404
