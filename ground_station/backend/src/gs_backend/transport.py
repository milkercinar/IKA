"""RoverTransport: the backend's one and only connection to the rover side.

It talks MQTT to a broker. Whoever answers on the other side of the broker
(Fake Rover, Gazebo Gateway or a future Physical Gateway) is invisible here:
the same topics, QoS and schemas are used for all of them.

- Subscribes to every non-command topic in the contract.
- Every incoming message goes through RoverState.ingest (validate, dedupe, stale).
- Commands are built from the canonical envelope, validated, then published
  with the registry's QoS and retain=False (commands are never retained).
- paho-mqtt runs its network loop in a background thread and reconnects by
  itself; subscriptions are renewed in on_connect after every reconnect.
"""

from __future__ import annotations

import json
import logging
from typing import Callable

import paho.mqtt.client as mqtt

from .config import Settings
from .contract import Contract
from .state import RoverState, Verdict

log = logging.getLogger("gs_backend.transport")

EventListener = Callable[[dict], None]


class BrokerUnavailable(RuntimeError):
    """A command was requested while the broker connection is down."""


class RoverTransport:
    def __init__(self, settings: Settings, contract: Contract, state: RoverState):
        self.settings = settings
        self.contract = contract
        self.state = state
        self.listeners: list[EventListener] = []
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"ground-station-{settings.rover_id}",
        )
        if settings.mqtt_username:
            self.client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
        self.client.reconnect_delay_set(min_delay=1, max_delay=10)
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

    # ---- lifecycle ---------------------------------------------------------

    def start(self) -> None:
        log.info("Connecting to MQTT %s:%s", self.settings.mqtt_host, self.settings.mqtt_port)
        self.client.connect_async(self.settings.mqtt_host, self.settings.mqtt_port)
        self.client.loop_start()

    def stop(self) -> None:
        self.client.disconnect()
        self.client.loop_stop()

    # ---- commands ----------------------------------------------------------

    def send_command(self, key: str, data: dict) -> dict:
        """Validate and publish one command. Raises ContractError or BrokerUnavailable."""
        message = self.contract.build_command(key, data)
        if not self.state.broker_connected:
            # Never queue motion commands for later: a late "navigate" is dangerous.
            raise BrokerUnavailable("MQTT broker is not connected")
        topic = self.contract[key]
        self.publish(topic.path, message, topic.qos)
        self.state.record_command(key, message)
        self._emit({"type": "command_sent", "topic": key, "message": message})
        return message

    def publish(self, path: str, message: dict, qos: int) -> None:
        self.client.publish(path, json.dumps(message), qos=qos, retain=False)

    # ---- paho callbacks (run in paho's background thread) ------------------

    def _on_connect(self, client, userdata, flags, reason_code, properties) -> None:
        if reason_code.is_failure:
            log.warning("MQTT connect failed: %s", reason_code)
            return
        for topic in self.contract.inbound_topics():
            client.subscribe(topic.path, qos=topic.qos)
        self.state.broker_connected = True
        log.info("MQTT connected, subscribed to %d topics", len(self.contract.inbound_topics()))
        self._emit({"type": "broker", "connected": True})

    def _on_disconnect(self, client, userdata, flags, reason_code, properties) -> None:
        self.state.broker_connected = False
        log.warning("MQTT disconnected: %s", reason_code)
        self._emit({"type": "broker", "connected": False})

    def _on_message(self, client, userdata, msg: mqtt.MQTTMessage) -> None:
        self.handle_incoming(msg.topic, msg.payload, bool(msg.retain))

    def handle_incoming(self, path: str, payload: bytes, retained: bool) -> Verdict:
        topic = self.contract.by_path(path)
        if topic is None or topic.is_command:
            log.warning("Ignoring message on unexpected topic %s", path)
            return Verdict.SCHEMA_INVALID
        verdict, message = self.state.ingest(topic, payload, retained)
        if verdict == Verdict.ACCEPTED:
            self._emit({"type": "rover_message", "topic": topic.key, "message": message})
        else:
            log.warning("Rejected %s message: %s", topic.key, verdict.value)
        return verdict

    def _emit(self, event: dict) -> None:
        for listener in self.listeners:
            listener(event)
