# Ground Station API and Remote Contract

Ground-only HTTP routes and view models are Zeynep's implementation choice when canonical Gateway/MQTT schemas stay fixed; no captain approval or ADR is needed. Public Rover Gateway API and new MQTT/schema fields require affected producer/consumer owners' ADR and tests. See [decision authority](../01_team/DECISION_AUTHORITY.md).

Canonical wire contract: [ROVER_COMMUNICATION_INTERFACE_V1.md](../10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md).

TURAN Ground'un altı ekranı, panorama/RTK/3B harita hedefi ve komut olgunluk matrisi [TURAN_GROUND_REQUIREMENTS.md](TURAN_GROUND_REQUIREMENTS.md) içindedir. Bu belge **bugünkü wire sınırını** tanımlar; yeni ekran hedefleri tek başına API/MQTT route açmaz. Uygulama kanıtı için `ground_station/backend/README.md`, `ground_station/frontend/README.md` ve `workspaces/ground_station/STATUS.md` okunur; aşağıdaki ilk tasarım kesiti güncel kod durumunu tek başına kanıtlamaz.

## Responsibilities

Frontend presents 2D/3D map products, target/survey-polygon selection, survey coverage/hazard/route layers, telemetry, video endpoint, mission state, AI detections and logs/history. FastAPI validates inputs, persists mission/history as selected, publishes MQTT and broadcasts updates with WebSocket. The UI does not talk to ROS 2.

Product-code layout is fixed at `ground_station/backend/` (FastAPI, one `RoverTransport`, MQTT, persistence, WebSocket) and `ground_station/frontend/` (React/equivalent UI). The ROS-independent Fake Rover remains a separate MQTT provider at `ros2_ws/src/rover_mock/standalone/`. Backend v0.1 and frontend v0.2 exist on `develop`; exact implemented routes and screens are in their README files and Ground workspace STATUS. Database persistence and many target screens are separate tasks. Python apps commit their own `pyproject.toml` + `uv.lock`; Fake Rover's lock is not shared with the backend. See [product layout](../../ground_station/README.md).

## Target Flow

```text
map click -> POST mission to backend -> validate coordinate system
-> MQTT rover/{rover_id}/command/navigate -> Gateway -> Nav2
-> MQTT mission/status + telemetry -> backend -> WebSocket -> UI
```

`{rover_id}` is configuration from the selected runtime profile. Production examples may use `01`; application code must not hardcode it.

Recommended REST shape (route names may be frozen when implementation starts): create/cancel mission, read rover snapshot/history, health check. MQTT topic names and JSON fields are already frozen and cannot be renamed through an API decision.

## Survey Flow

```text
draw local-map polygon -> validate command_survey_area schema
-> MQTT rover/{rover_id}/command/survey_area -> Gateway -> SurveyArea action
-> MQTT perception/ground_anomalies + mission/survey_status + navigation/survey_route
-> backend audit store -> WebSocket -> layered UI
```

The UI uses exact evidence terms. `scanned_no_indication` is not displayed as cleared/safe ground; `suspected_hazard` is not a confirmed mine. Full point-cloud/video payloads never use MQTT. 3D map streaming/storage transport remains TBD and must not rename the frozen survey event/status contract.

## Local vs Global

The UI explicitly chooses local map or WGS84 mode. Local values are x/y metres in `map`; global values are latitude/longitude degrees. Conversion requires a defined georeference and must not be implicit.

Gateway v1 continuously publishes `local_map` pose whenever localization is active. WGS84 telemetry/commands are schema-reserved but remain disabled until exact GNSS/RTK hardware, fix-quality thresholds and map georeference policy are accepted. If later enabled, Ground Station keeps separate local/global state keyed by `coordinate_system`; it never treats alternating coordinate systems as the same numeric pose.

## Gateway Implementation Baseline

The rover-side Gateway v1 is Python 3.10 using `rclpy`, `paho-mqtt` and `jsonschema`. It bridges bounded state, mission and detection events only. Point clouds and video do not pass through MQTT. A later language rewrite must pass the same contract/parity tests and does not rename schemas.

## Fake Rover

`rover_mock` is a separate Gateway-boundary emulator. It publishes the exact MQTT schemas and accepts the same commands as the Gateway. Provider selection changes only configuration/process, never UI/backend schemas. Exact state, dedupe, stale and migration behavior is defined in [FAKE_ROVER_ARCHITECTURE.md](FAKE_ROVER_ARCHITECTURE.md).

## macOS

Daily work runs natively on macOS. Connect to Linux Gazebo Gateway through private Tailscale. Full ROS builds use Remote SSH. Raw DDS is not the remote API.

## Security

No public unauthenticated broker/API, secrets in source, retained motion commands or video bytes in MQTT. Authentication/TLS details remain TBD until deployment is selected.
