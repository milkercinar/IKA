"""Fake Rover comes back within ~10 s after a broker outage (bounded reconnect wait).

paho's default wait doubles up to 120 s: after a 35 s outage the next try is
~28 s after the broker returns. With max_delay=10 it is at most ~10 s.
The broker test starts its own mosquitto on a free port and is skipped
when mosquitto is not installed (Mac: brew install mosquitto).
"""

import os
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path

import pytest

from rover_mock_gateway import fake_rover

OUTAGE_S = 35.0
MAX_RETURN_S = 12.0  # 10 s cap + connect time


def find_mosquitto() -> str | None:
    found = shutil.which("mosquitto")
    if found:
        return found
    for folder in ("/opt/homebrew/sbin", "/usr/local/sbin", "/usr/sbin"):
        path = Path(folder) / "mosquitto"
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    return None


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_broker(binary: str, port: int, conf: Path) -> subprocess.Popen:
    proc = subprocess.Popen([binary, "-c", str(conf)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
            return proc
        except OSError:
            time.sleep(0.05)
    proc.kill()
    pytest.fail("mosquitto did not start")


def test_client_reconnect_wait_is_bounded():
    client = fake_rover.make_client("ika-test", {})
    assert client._reconnect_min_delay == fake_rover.RECONNECT_MIN_DELAY_S == 1
    assert client._reconnect_max_delay == fake_rover.RECONNECT_MAX_DELAY_S == 10


def test_credentials_come_from_env():
    client = fake_rover.make_client("ika-test", {"MQTT_USERNAME": "gs", "MQTT_PASSWORD": "pw"})
    assert client._username == b"gs"


@pytest.mark.skipif(find_mosquitto() is None, reason="mosquitto not installed")
def test_back_within_ten_seconds_after_broker_outage(tmp_path):
    binary = find_mosquitto()
    port = free_port()
    conf = tmp_path / "mosquitto.conf"
    conf.write_text(f"listener {port} 127.0.0.1\nallow_anonymous true\n")

    connected = threading.Event()
    client = fake_rover.make_client("ika-test", {})
    client.on_connect = lambda *_: connected.set()

    broker = start_broker(binary, port, conf)
    try:
        client.connect_async("127.0.0.1", port, keepalive=5)
        client.loop_start()
        assert connected.wait(10), "first connect failed"

        connected.clear()
        broker.terminate()
        broker.wait(5)
        time.sleep(OUTAGE_S)

        broker = start_broker(binary, port, conf)
        back_at = time.monotonic()
        assert connected.wait(MAX_RETURN_S + 5), "no reconnect"
        took = time.monotonic() - back_at
        assert took <= MAX_RETURN_S, f"reconnect took {took:.1f} s"
    finally:
        client.loop_stop()
        client.disconnect()
        broker.terminate()
        broker.wait(5)
