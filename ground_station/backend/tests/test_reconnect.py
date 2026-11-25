"""Reconnect test with a real mosquitto that this test starts, stops and starts again.

What it proves (W05 "yeniden bağlanma"):
1. The backend connects and accepts rover messages.
2. When the broker goes away, the backend notices (broker_connected False,
   "koptu" event) and refuses commands instead of queueing them.
3. When the broker comes back on the same port, paho reconnects by itself,
   subscriptions are renewed (a new rover message is accepted again) and a new
   command reaches the rover. The command refused during the outage never arrives.

Needs the `mosquitto` program (Mac: brew install mosquitto). It uses its own free
port, so a mosquitto already running on 1883 does not matter. Skipped if not found.
Set MOSQUITTO=/path/to/mosquitto if it is somewhere unusual.
"""

import json
import os
import shutil
import socket
import subprocess
import time
from pathlib import Path

import paho.mqtt.client as mqtt
import pytest

from conftest import ROVER_ID, message, raw, status_data

from gs_backend.config import Settings
from gs_backend.events import EventLog
from gs_backend.state import RoverState
from gs_backend.transport import BrokerUnavailable, RoverTransport


def find_mosquitto() -> str | None:
    candidates = [
        os.environ.get("MOSQUITTO"),
        shutil.which("mosquitto"),
        "/opt/homebrew/sbin/mosquitto",  # Apple Silicon Mac, Homebrew
        "/usr/local/sbin/mosquitto",  # Intel Mac, Homebrew
        "/usr/sbin/mosquitto",  # Ubuntu apt
    ]
    return next((c for c in candidates if c and Path(c).is_file()), None)


MOSQUITTO = find_mosquitto()
pytestmark = pytest.mark.skipif(MOSQUITTO is None, reason="mosquitto program not found")


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_for(condition, timeout: float) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        if condition():
            return True
        time.sleep(0.05)
    return False


class Broker:
    def __init__(self, port: int):
        self.port = port
        self.proc: subprocess.Popen | None = None

    def start(self) -> None:
        self.proc = subprocess.Popen(
            [MOSQUITTO, "-p", str(self.port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        assert wait_for(self.listening, 5), "mosquitto did not start"

    def stop(self) -> None:
        if self.proc:
            self.proc.terminate()
            self.proc.wait(5)
            self.proc = None

    def listening(self) -> bool:
        try:
            socket.create_connection(("127.0.0.1", self.port), timeout=0.2).close()
            return True
        except OSError:
            return False


def rover_client(port: int, inbox: list) -> mqtt.Client:
    """Plays the rover: listens for commands. A fresh one is made after each broker start."""
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"test-rover-{time.time_ns()}")
    c.on_message = lambda _c, _u, m: inbox.append(json.loads(m.payload))
    c.connect("127.0.0.1", port)
    c.subscribe(f"rover/{ROVER_ID}/command/#", qos=1)
    c.loop_start()
    return c


def home_data(mission_id: str) -> dict:
    return {"mission_id": mission_id, "home_reference": "configured_home", "reason": "operator_request"}


def test_backend_reconnects_after_broker_restart(repo_root, contract):
    broker = Broker(free_port())
    broker.start()
    settings = Settings(repo_root=repo_root, rover_id=ROVER_ID, mqtt_host="127.0.0.1", mqtt_port=broker.port)
    transport = RoverTransport(settings, contract, RoverState(contract), EventLog())
    inbox: list = []
    rover = None
    try:
        transport.start()
        assert wait_for(lambda: transport.state.broker_connected, 10)
        rover = rover_client(broker.port, inbox)
        first = message(status_data("idle"))
        rover.publish(contract["telemetry_status"].path, raw(first), qos=1)
        assert wait_for(lambda: "telemetry_status" in transport.state.latest, 5)

        # --- broker goes away ---
        rover.loop_stop()
        broker.stop()
        assert wait_for(lambda: not transport.state.broker_connected, 10)
        with pytest.raises(BrokerUnavailable):
            transport.send_command("command_return_home", home_data("during-outage"))

        # --- broker comes back on the same port; nobody touches the backend ---
        time.sleep(1.5)
        broker.start()
        started = time.time()
        assert wait_for(lambda: transport.state.broker_connected, 20), "backend did not reconnect"
        reconnect_s = time.time() - started

        rover = rover_client(broker.port, inbox)
        second = message(status_data("autonomous"))
        rover.publish(contract["telemetry_status"].path, raw(second), qos=1)
        assert wait_for(
            lambda: transport.state.latest["telemetry_status"]["message"]["message_id"] == second["message_id"], 5
        ), "subscriptions were not renewed after reconnect"

        transport.send_command("command_return_home", home_data("after-outage"))
        assert wait_for(lambda: len(inbox) >= 1, 5)
        time.sleep(0.5)
        assert [m["data"]["mission_id"] for m in inbox] == ["after-outage"]  # the refused one never arrives

        kinds = [e["kind"] for e in transport.events.recent()]
        for expected in ["broker_connected", "broker_lost", "command_blocked", "broker_back", "command_sent"]:
            assert expected in kinds
        print(f"\nreconnected {reconnect_s:.1f} s after the broker came back")
    finally:
        if rover:
            rover.loop_stop()
        transport.stop()
        broker.stop()
