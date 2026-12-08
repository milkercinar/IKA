"""W08: the backend only says where the video is; it never carries video."""

from dataclasses import replace

from fastapi.testclient import TestClient

from gs_backend.config import DEFAULT_VIDEO_URL, Settings, load_settings
from gs_backend.main import create_app
from gs_backend.state import RoverState
from gs_backend.video import video_info

from test_api import RecordingTransport


def test_tbd_means_no_video():
    info = video_info("TBD", DEFAULT_VIDEO_URL)
    assert info == {"available": False, "transport": "TBD", "reason": "VIDEO_TRANSPORT_TBD"}
    assert video_info(None, None)["reason"] == "VIDEO_TRANSPORT_TBD"


def test_webrtc_gives_the_whep_address():
    info = video_info("webrtc", "http://100.116.115.40:8889/front/whep")
    assert info["available"] is True
    assert info["protocol"] == "whep"
    assert info["url"] == "http://100.116.115.40:8889/front/whep"


def test_webrtc_case_and_spaces_do_not_matter():
    assert video_info(" WebRTC ", DEFAULT_VIDEO_URL)["available"] is True


def test_bad_url_is_refused():
    for url in ("", "rtsp://127.0.0.1:8554/front", "127.0.0.1:8889/front/whep", "http://"):
        info = video_info("webrtc", url)
        assert info["available"] is False
        assert info["reason"] == "VIDEO_URL_INVALID"


def test_rtsp_is_explained_not_played():
    assert video_info("rtsp", "rtsp://x")["reason"] == "RTSP_NOT_PLAYABLE_IN_BROWSER"


def test_unknown_transport():
    assert video_info("hls", DEFAULT_VIDEO_URL)["reason"] == "VIDEO_TRANSPORT_UNKNOWN"


def test_settings_default_is_tbd(settings: Settings):
    assert settings.video_transport == "TBD"
    assert settings.video_url == DEFAULT_VIDEO_URL


def test_env_file_is_read(tmp_path, repo_root, monkeypatch):
    # load_settings reads .env from the repo root; build a tiny fake root.
    (tmp_path / "compatibility").mkdir()
    (tmp_path / "compatibility" / "mqtt_contract.yaml").write_text("")
    (tmp_path / ".env").write_text("ROVER_ID=ika-dev-test\nVIDEO_TRANSPORT=webrtc\n")
    monkeypatch.delenv("VIDEO_TRANSPORT", raising=False)
    monkeypatch.delenv("GS_VIDEO_URL", raising=False)
    s = load_settings(tmp_path)
    assert s.video_transport == "webrtc"
    assert s.video_url == DEFAULT_VIDEO_URL
    monkeypatch.setenv("GS_VIDEO_URL", "http://10.0.0.5:8889/front/whep")
    assert load_settings(tmp_path).video_url == "http://10.0.0.5:8889/front/whep"


def test_api_video(settings, contract):
    for transport_value, available in (("TBD", False), ("webrtc", True)):
        s = replace(settings, video_transport=transport_value)
        transport = RecordingTransport(s, contract, RoverState(contract))
        with TestClient(create_app(transport=transport)) as client:
            body = client.get("/api/video").json()
        assert body["available"] is available
