"""RoverTransport: the backend's one and only connection to the rover side.

It talks MQTT to a broker. Whoever answers on the other side of the broker
(Fake Rover, Gazebo Gateway or a future Physical Gateway) is invisible here:
the same topics, QoS and schemas are used for all of them.

- Subscribes to every non-command topic in the contract.
- Every incoming message goes through RoverState.ingest (validate, dedupe, stale).
- Commands are built from the canonical envelope, validated, then published
  with the registry's QoS and retain=False (commands are never retained).
- paho-mqtt runs its network loop in a background thread and reconnects by
  itself (1 s, 2 s, 4 s ... at most 10 s apart); subscriptions are renewed in
  on_connect after every reconnect. Commands are never queued while the broker
  is down (see send_command).
- Connection changes, commands and rover state changes go to the event log
  (events.py); the log notes how long an outage lasted.
"""

from __future__ import annotations

import json
import logging
import socket
import time
from typing import Callable

import paho.mqtt.client as mqtt

from .config import Settings
from .contract import Contract, ContractError
from .events import EventLog, RoverWatch, command_text, duration_text
from .live_map import TOPIC_KEY as LIVE_MAP_KEY
from .state import RoverState, Verdict

log = logging.getLogger("gs_backend.transport")

EventListener = Callable[[dict], None]


def endpoint_text(settings: Settings) -> str:
    """'host:port' plus the endpoint name and TLS, e.g. '10.0.0.5:8883, Gateway physical, TLS'."""
    parts = [f"{settings.mqtt_host}:{settings.mqtt_port}"]
    if settings.gateway:
        parts.append(f"Gateway {settings.gateway}")
    if settings.mqtt_tls:
        parts.append("TLS")
    return ", ".join(parts)


def setup_tls(client: mqtt.Client, settings: Settings) -> None:
    """TLS to the broker. MQTT_CA_FILE = the lab CA (else the system's trusted CAs).
    MQTT_TLS_INSECURE=true only skips the host name check (self-signed lab broker)."""
    import ssl

    client.tls_set(ca_certs=str(settings.mqtt_ca_file) if settings.mqtt_ca_file else None,
                   cert_reqs=ssl.CERT_REQUIRED)
    if settings.mqtt_tls_insecure:
        client.tls_insecure_set(True)


class BrokerUnavailable(RuntimeError):
    """A command was requested while the broker connection is down."""


class RoverTransport:
    def __init__(
        self,
        settings: Settings,
        contract: Contract,
        state: RoverState,
        events: EventLog | None = None,
        clock=time.time,
    ):
        self.settings = settings
        self.contract = contract
        self.state = state
        self.clock = clock
        self.listeners: list[EventListener] = []
        self.events = events or EventLog(clock=clock)
        self.events.listeners.append(lambda e: self._emit({"type": "event", "event": e}))
        # "Rover silent" uses the heartbeat topic's own stale limit from the contract.
        silent = contract["telemetry_status"].stale_after_seconds or 10
        self.watch = RoverWatch(self.events, silent_after_seconds=silent, clock=clock)
        self.watch.remember(state.restored_records())  # missions from the database (store.py)
        self._down_since: float | None = None  # when the broker link dropped
        self._unreachable_logged = False  # one "cannot reach" event per outage
        self._ever_connected = False
        self._stopping = False
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"ground-station-{settings.rover_id}",
        )
        if settings.mqtt_username:
            self.client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
        if settings.mqtt_tls:
            setup_tls(self.client, settings)
        self.client.reconnect_delay_set(min_delay=1, max_delay=10)
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_connect_fail = self._on_connect_fail
        self.client.on_message = self._on_message
        self.client.on_socket_open = _no_delay

    # ---- lifecycle ---------------------------------------------------------

    def start(self) -> None:
        log.info("Connecting to MQTT %s", endpoint_text(self.settings))
        self.events.add(
            "backend_started",
            f"Backend açıldı, broker'a bağlanıyor ({endpoint_text(self.settings)})",
            category="system",
        )
        self._down_since = self.clock()
        self.client.connect_async(self.settings.mqtt_host, self.settings.mqtt_port)
        self.client.loop_start()

    def stop(self) -> None:
        self._stopping = True
        self.events.add("backend_stopped", "Backend kapatılıyor", category="system")
        self.client.disconnect()
        self.client.loop_stop()

    # ---- commands ----------------------------------------------------------

    def send_command(self, key: str, data: dict) -> dict:
        """Validate and publish one command. Raises ContractError or BrokerUnavailable."""
        label = command_text(key, data).replace("Komut gönderildi: ", "")
        try:
            message = self.contract.build_command(key, data)
        except ContractError:
            self.events.add("command_rejected", f"Komut şemaya uymadı, gönderilmedi: {label}",
                            category="command", level="error", mission_id=data.get("mission_id"))
            raise
        if not self.state.broker_connected:
            # Never queue motion commands for later: a late "navigate" is dangerous.
            self.events.add("command_blocked", f"Broker bağlı değil, komut gönderilmedi: {label}",
                            category="command", level="error", mission_id=data.get("mission_id"))
            raise BrokerUnavailable("MQTT broker is not connected")
        topic = self.contract[key]
        self.publish(topic.path, message, topic.qos)
        self.state.record_command(key, message)
        self._emit({"type": "command_sent", "topic": key, "message": message})
        self.events.add("command_sent", command_text(key, data), category="command",
                        mission_id=data.get("mission_id"))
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
        n = len(self.contract.inbound_topics())
        if self._ever_connected and self._down_since is not None:
            outage = duration_text(self.clock() - self._down_since)
            self.events.add("broker_back", f"Broker bağlantısı geri geldi ({outage} kesinti), {n} konuya yeniden abone olundu",
                            category="link")
        else:
            self.events.add("broker_connected", f"Broker'a bağlandı, {n} konuya abone olundu", category="link")
        self._ever_connected = True
        self._down_since = None
        self._unreachable_logged = False

    def _on_disconnect(self, client, userdata, flags, reason_code, properties) -> None:
        was_connected = self.state.broker_connected
        self.state.broker_connected = False
        log.warning("MQTT disconnected: %s", reason_code)
        self._emit({"type": "broker", "connected": False})
        if was_connected and not self._stopping:
            self._down_since = self.clock()
            self.events.add("broker_lost", "Broker bağlantısı koptu, kendiliğinden yeniden denenecek",
                            category="link", level="error")

    def _on_connect_fail(self, client, userdata) -> None:
        # paho keeps retrying by itself; tell the operator once per outage, not every try.
        if not self._unreachable_logged:
            self._unreachable_logged = True
            self.events.add(
                "broker_unreachable",
                f"Broker'a ulaşılamıyor ({self.settings.mqtt_host}:{self.settings.mqtt_port}), en çok 10 sn arayla deneniyor",
                category="link", level="warn",
            )

    def _on_message(self, client, userdata, msg: mqtt.MQTTMessage) -> None:
        self.handle_incoming(msg.topic, msg.payload, bool(msg.retain))

    def handle_incoming(self, path: str, payload: bytes, retained: bool) -> Verdict:
        topic = self.contract.by_path(path)
        if topic is None or topic.is_command:
            log.warning("Ignoring message on unexpected topic %s", path)
            return Verdict.SCHEMA_INVALID
        verdict, message = self.state.ingest(topic, payload, retained)
        if verdict == Verdict.ACCEPTED and topic.key == LIVE_MAP_KEY:
            # MQTT 1.2.0 live 3D map: ~320 kB, so it is not pushed on the WebSocket;
            # the 3D panel fetches it from GET /api/map/live (live_map.py).
            self.watch.on_accepted(topic.key, message)
            if self.state.live_map.count == 1:
                data = message["data"]
                self.events.add(
                    "live_map_first",
                    f"Canlı 3B harita gelmeye başladı ({data['point_count']} nokta, "
                    f"{data['voxel_size_m']:g} m voksel{', kırpılmış' if data['truncated'] else ''})",
                    category="data",
                )
        elif verdict == Verdict.ACCEPTED:
            self._emit({"type": "rover_message", "topic": topic.key, "message": message})
            self.watch.on_accepted(topic.key, message)
        else:
            log.warning("Rejected %s message: %s", topic.key, verdict.value)
            self.watch.on_rejected(topic.key, verdict.value)
        return verdict

    def _emit(self, event: dict) -> None:
        for listener in self.listeners:
            listener(event)


def _no_delay(_client, _userdata, sock) -> None:
    """Send commands at once. Without TCP_NODELAY a small packet sent right after
    another one could wait ~40 ms (Nagle + delayed ACK, EXP_GCS_005)."""
    try:
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    except (OSError, AttributeError):
        pass  # not a TCP socket: nothing to tune
