"""Fake front camera for the Ground Station video panel (W08), without Gazebo.

The real path will be: rover camera -> RTSP -> MediaMTX -> WebRTC -> browser.
This helper plays the "camera" part on a laptop: ffmpeg draws a moving test
picture (colour bars, a clock and a counter, clearly NOT a real camera) and
publishes it as H.264 over RTSP to MediaMTX. The Ground Station then plays it
from MediaMTX exactly as it will play the sim / real camera; only the source
changes.

Same picture size and rate as the sim camera (config/simulation/sensor_models.yaml:
1280x720, 15 fps). Video never goes over MQTT.

If ffmpeg stops (MediaMTX not running yet, or MediaMTX restarted) it is started
again every 2 s, so the reconnect of the panel can be tested by stopping
MediaMTX for a moment. Ctrl+C stops it.

Example, from ros2_ws/src/rover_mock/standalone with MediaMTX running:
    uv run --locked --python 3.10 rover-mock-camera
"""

from __future__ import annotations

import argparse
import logging
import shutil
import signal
import subprocess
import time

log = logging.getLogger("rover_mock.camera")

DEFAULT_URL = "rtsp://127.0.0.1:8554/front"
WIDTH, HEIGHT, FPS = 1280, 720, 15
RESTART_S = 2.0


def ffmpeg_command(url: str = DEFAULT_URL, width: int = WIDTH, height: int = HEIGHT, fps: int = FPS,
                   ffmpeg: str = "ffmpeg") -> list[str]:
    """The ffmpeg call, kept in one place so the tests can check it."""
    if not url.startswith("rtsp://"):
        raise ValueError("the camera publishes over RTSP: the address must start with rtsp://")
    if width <= 0 or height <= 0 or fps <= 0:
        raise ValueError("size and fps must be positive")
    return [
        ffmpeg, "-hide_banner", "-loglevel", "warning",
        # -re: send at real speed, like a camera (not as fast as the CPU can).
        "-re", "-f", "lavfi", "-i", f"testsrc2=size={width}x{height}:rate={fps}",
        # H.264 that every browser's WebRTC can play: baseline profile (no
        # B-frames), low-latency settings, one key frame per second so a new
        # viewer gets a picture within ~1 s.
        "-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency",
        "-profile:v", "baseline", "-pix_fmt", "yuv420p",
        "-g", str(fps), "-b:v", "1500k",
        "-f", "rtsp", "-rtsp_transport", "tcp", url,
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish a fake front-camera test picture to MediaMTX (RTSP)")
    parser.add_argument("--url", default=DEFAULT_URL, help=f"RTSP address (default {DEFAULT_URL})")
    parser.add_argument("--fps", type=int, default=FPS, help=f"frames per second (default {FPS})")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SystemExit("ffmpeg not found. On the Mac: brew install ffmpeg")
    command = ffmpeg_command(args.url, fps=args.fps, ffmpeg=ffmpeg)
    log.info("fake camera -> %s (%dx%d, %d fps, TEST PICTURE, simulated)", args.url, WIDTH, HEIGHT, args.fps)
    # A plain `kill` (SIGTERM, e.g. from a test script) stops the camera like Ctrl+C,
    # and ffmpeg is always stopped with it: otherwise an orphan ffmpeg keeps
    # publishing and a "camera lost" test would still see a picture (W09).
    signal.signal(signal.SIGTERM, _stop)
    proc: subprocess.Popen | None = None
    try:
        while True:
            started = time.monotonic()
            proc = subprocess.Popen(command)
            code = proc.wait()
            log.warning("ffmpeg stopped (code %s); is MediaMTX running? trying again in %.0f s", code, RESTART_S)
            # Do not spin if ffmpeg fails instantly.
            time.sleep(max(0.0, RESTART_S - (time.monotonic() - started)) or RESTART_S)
    except KeyboardInterrupt:
        log.info("fake camera stopped")
    finally:
        stop_child(proc)


def _stop(_signum, _frame) -> None:
    raise KeyboardInterrupt


def stop_child(proc: subprocess.Popen | None, wait_s: float = 3.0) -> None:
    """Stop ffmpeg if it is still running (terminate, then kill)."""
    if proc is None or proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(wait_s)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


if __name__ == "__main__":
    main()
