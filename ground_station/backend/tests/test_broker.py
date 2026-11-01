"""Broker-backed test: needs a real MQTT broker on 127.0.0.1:1883 (e.g. mosquitto).

Skipped automatically when no broker is listening.
"""

import json
import socket
import time

import paho.mqtt.client as mqtt
import pytest

from conftest import message, raw, status_data

from gs_backend.state import RoverState
from gs_backend.transport import RoverTransport


def broker_running() -> bool:
    try:
        socket.create_connection(("127.0.0.1", 1883), timeout=0.5).close()
        return True
    except OSError:
        return False


pytestmark = pytest.mark.skipif(not broker_running(), reason="no MQTT broker on 127.0.0.1:1883")


def wait_for(condition, timeout=5.0):
    end = time.time() + timeout
    while time.time() < end:
        if condition():
            return True
        time.sleep(0.05)
    return False


def test_roundtrip_through_real_broker(settings, contract):
    received = []
    rover_side = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="test-rover-side")
    rover_side.on_message = lambda c, u, m: received.append((m.topic, json.loads(m.payload), m.retain))
    rover_side.connect("127.0.0.1", 1883)
    rover_side.subscribe("rover/ika-dev-test/command/#", qos=1)
    rover_side.loop_start()

    transport = RoverTransport(settings, contract, RoverState(contract))
    transport.start()
    try:
        assert wait_for(lambda: transport.state.broker_connected)

        rover_side.publish("rover/ika-dev-test/telemetry/status", raw(message(status_data())), qos=1)
        assert wait_for(lambda: "telemetry_status" in transport.state.latest)

        transport.send_command(
            "command_navigate",
            {
                "mission_id": "broker-test",
                "coordinate_system": "local_map",
                "frame_id": "map",
                "target": {"x_m": 1, "y_m": 1, "yaw_rad": 0},
            },
        )
        assert wait_for(lambda: received)
        topic, payload, retained = received[0]
        assert topic == "rover/ika-dev-test/command/navigate"
        assert payload["data"]["mission_id"] == "broker-test"
        assert retained is False
    finally:
        transport.stop()
        rover_side.loop_stop()
        rover_side.disconnect()
