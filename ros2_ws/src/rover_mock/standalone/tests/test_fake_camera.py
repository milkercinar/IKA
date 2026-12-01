"""The fake camera's ffmpeg call: RTSP out, browser-friendly H.264, sim camera size."""

import shutil
import subprocess

import pytest

from rover_mock_gateway.fake_camera import DEFAULT_URL, FPS, HEIGHT, WIDTH, ffmpeg_command


def test_default_command_matches_sim_camera():
    cmd = ffmpeg_command()
    assert cmd[-1] == DEFAULT_URL == "rtsp://127.0.0.1:8554/front"
    assert f"testsrc2=size={WIDTH}x{HEIGHT}:rate={FPS}" in cmd
    assert (WIDTH, HEIGHT, FPS) == (1280, 720, 15)


def test_browser_friendly_h264():
    cmd = ffmpeg_command()
    pairs = dict(zip(cmd, cmd[1:]))
    assert pairs["-c:v"] == "libx264"
    assert pairs["-profile:v"] == "baseline"  # no B-frames: WebRTC plays it
    assert pairs["-tune"] == "zerolatency"
    assert pairs["-g"] == str(FPS)  # one key frame per second
    assert pairs["-rtsp_transport"] == "tcp"


def test_only_rtsp_addresses():
    with pytest.raises(ValueError):
        ffmpeg_command("http://127.0.0.1:8889/front/whep")
    with pytest.raises(ValueError):
        ffmpeg_command(fps=0)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")
def test_ffmpeg_accepts_the_encoder_settings(tmp_path):
    # Same input/encoder settings, one second into a file instead of RTSP.
    cmd = ffmpeg_command(fps=5)[:-5] + ["-t", "1", "-f", "mp4", str(tmp_path / "x.mp4")]
    assert subprocess.call(cmd) == 0
    assert (tmp_path / "x.mp4").stat().st_size > 0
