# Fake Rover Architecture

Status: mandatory parity design for Ground Station development.

Implementation checkpoint (2026-10-26): `GS-FAKE-001` v0.1 implements only navigate/stop/return-home and five outward MQTT streams. The full requirements below remain the acceptance target; survey/anomaly/route, retained/stale/reconnect and provider-switch acceptance are not completed by v0.1. Product folders are `ground_station/backend/` and `ground_station/frontend/`, while this provider remains at `ros2_ws/src/rover_mock/standalone/`. Its `pyproject.toml` and `uv.lock` are committed together; the future backend owns a separate lock.

## Purpose

Fake Rover lets Zeynep build/test Ground Station before ROS/Gazebo/physical hardware is available. She may run it natively on macOS using the same schemas later exposed by the Gazebo/future physical Gateway. It emulates the **Rover Gateway boundary**, not ROS sensors and not frontend internals.

```text
Ground Station UI
    -> FastAPI/domain layer
    -> one RoverTransport (MQTT client)
    -> MQTT broker
    -> provider: Fake Rover OR Gazebo Rover Gateway OR Physical Rover Gateway
```

Only the provider process/config changes. Backend routes, domain models, MQTT topics, schema version and UI components remain unchanged.

## Process Boundary

`rover_mock` runs as a separate process/container and separate MQTT client. It subscribes/publishes every applicable exact path in `compatibility/mqtt_contract.yaml`, including additive area-survey command/status/anomaly/route topics. It must not be imported as an in-memory UI mock or call FastAPI internals.

`ROVER_MODE=fake|gazebo|real` configures the provider/deployment and is published as `runtime_mode` in status. Consumers may display it but must not branch into different schemas or route trees.

## Required Behavior

1. Validate schema version and JSON Schema before executing.
2. Deduplicate `message_id`; repeated delivery never executes a command twice.
3. Use UTC RFC 3339 timestamps and the configured `ROVER_ID`.
4. Never execute retained command messages.
5. Reject stale retained status according to `mqtt_contract.yaml` on the consumer side.
6. Emit mission states only: `created`, `accepted`, `running`, `completed`, `failed`, `cancelled`.
7. `stop` cancels the current simulated mission and transitions to `cancelled`/safe stopped behavior; it is not a physical E-stop.
8. `return_home` targets a configured home; if no home exists, fail explicitly rather than inventing coordinates.
9. Invalid or unsupported messages are logged and not executed. If a valid mission ID can be safely recovered, publish `failed` with an error code; otherwise stay silent on command topics.
10. Simulate disconnect/reconnect, stale telemetry, low battery and perception events without changing schemas.
11. Support deterministic survey scenarios: no indication, repeated anomaly, degraded scan, unreachable subarea and replanning. Never emit `safe/cleared` from a no-indication pass.

## Coordinates

Local commands use `local_map`, frame `map`, metres/radians. Global commands use `wgs84`, latitude/longitude degrees and optional altitude. The Fake Rover never silently converts between them.

## Video

Fake video uses a separate WebRTC/RTSP test source or a documented placeholder endpoint. Image/video bytes never enter MQTT.

## Parity Acceptance Matrix

| Check | Fake | Gazebo | Physical |
| --- | --- | --- | --- |
| Same MQTT topic paths | required | required | required |
| Same JSON schemas 1.0.0 | required | required | required |
| Same mission state enum | required | required | required |
| Same local/WGS84 meaning | required | required | required |
| Same dedupe/stale handling | required | Gateway | Gateway |
| Provider-specific implementation hidden from UI | required | required | required |
| Same survey/anomaly/route semantics | required | required | required |

Run `interfaces/tests/validate_examples.py` and Ground Station integration tests before switching provider. A provider switch that requires frontend schema changes fails parity.
