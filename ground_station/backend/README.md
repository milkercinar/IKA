# Ground Station backend (GS-BACKEND-001, v0.1)

FastAPI application with exactly one `RoverTransport` (MQTT). No ROS/DDS imports. The rover side is whatever process answers on the broker: Fake Rover (`ros2_ws/src/rover_mock/standalone/`), Gazebo Gateway or, later, a Physical Gateway. Switching between them changes only the broker endpoint/process in `.env`, never routes, domain models or schemas.

Wire authority: `compatibility/mqtt_contract.yaml` (topics, QoS, retain, `stale_after_seconds`) and `interfaces/schemas/` (payloads). This package reads both at start-up and invents no topic or field names.

## Layout

```text
ground_station/backend/
├── pyproject.toml / uv.lock      own Python 3.10 app + committed lock
├── src/gs_backend/
│   ├── config.py                 .env -> Settings (ROVER_ID, MQTT_HOST, MQTT_PORT, ...)
│   ├── contract.py               registry + schema validators, command envelope builder
│   ├── state.py                  RoverState: consumer rules, latest state, mission history
│   ├── transport.py              RoverTransport: the single MQTT client
│   └── main.py                   FastAPI HTTP routes + /ws WebSocket
└── tests/                        contract, state, API and broker-backed tests
```

## Run (macOS, from this folder)

```text
uv sync --locked
uv run --locked gs-backend            # http://127.0.0.1:8000, docs at /docs
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 uv run --locked pytest -q
```

Settings come from the repository root `.env` (`ROVER_ID`, `MQTT_HOST`, `MQTT_PORT`, optional `MQTT_USERNAME`/`MQTT_PASSWORD`, optional `GS_HTTP_HOST`/`GS_HTTP_PORT`). The HTTP server binds to `127.0.0.1` by default; there is no authentication yet, so it must not be exposed publicly.

## HTTP interface v0.1

Route names are this task's proposal; MQTT topics and JSON fields are frozen elsewhere.

| Method | Path | Effect |
| --- | --- | --- |
| GET | `/api/health` | `status`, `rover_id`, `broker_connected`, `contract_version` |
| GET | `/api/rover` | Snapshot: `pose.local_map`, `pose.wgs84` (kept separate), latest message per topic with `received_at` and `stale`, rejected-message counters |
| GET | `/api/missions` | Missions sent or seen in this process, newest first (memory only; DB TBD) |
| POST | `/api/missions/navigate` | Body `{"coordinate_system": "local_map", "target": {"x_m", "y_m", "yaw_rad", "z_m"?}}`. Backend adds `mission_id` and `frame_id: map`, validates against `command_navigate.schema.json`, publishes `rover/{rover_id}/command/navigate` |
| POST | `/api/missions/survey` | Body `{"boundary": [{"x_m", "y_m"}, ...], "policy_version"?}` (at least 3 corners, default policy `survey-policy-v0.1`). Backend adds `mission_id`, `coordinate_system: local_map`, `frame_id: map`, validates against `command_survey_area.schema.json`, publishes `rover/{rover_id}/command/survey_area`. Polygon shape (self-crossing, area limits) is checked by the rover, which answers on `mission/status` |
| POST | `/api/missions/{mission_id}/stop` | Body `{"reason"}` (default `operator_request`) -> `command/stop` |
| POST | `/api/missions/return_home` | Body `{"reason"}` (default `operator_request`) -> `command/return_home` with new `mission_id`, `home_reference: configured_home` |
| GET | `/api/cloud` | Colored 3D cloud files on offer: `available`, `simulated`, `frame`, `axes`, `transport`, `files[{name, label, size_bytes}]`. Read from `manifest.json` in `GS_CLOUD_DIR` (default `ai/samples/ground_station_v0.1`, the AI team's simulated sample). The 3D transport is TBD; this is a sample-file route, not a stream |
| GET | `/api/cloud/{name}` | One `.ply` file (`colorized_scan.ply` or `colorized_map.ply` only; any other name 404 `CLOUD_FILE_NOT_FOUND`) |

Command responses are `202 {"mission_id", "message_id", "topic"}`. Errors: `422 SCHEMA_INVALID` (with schema error list), `409 WGS84_DISABLED` (WGS84 is schema-reserved but disabled until GNSS/RTK and georeference policy are accepted), `503 BROKER_DISCONNECTED` (commands are never queued for later).

`command/survey_area` and survey layers are a separate acceptance slice and are not exposed yet.

## WebSocket `/ws`

On connect the server sends `{"type": "snapshot", "snapshot": <same as GET /api/rover>}`, then pushes:

- `{"type": "rover_message", "topic": "<registry key>", "message": <validated MQTT payload>}`
- `{"type": "command_sent", "topic": "<registry key>", "message": <published command>}`
- `{"type": "broker", "connected": true|false}`

## Consumer rules (state.py)

Incoming messages are processed in this order; a failure drops the message and increments a counter in the snapshot: invalid JSON, schema-invalid, foreign `rover_id`, duplicate `message_id` (last 1000 kept), retained message older than the topic's `stale_after_seconds`. The snapshot also marks stored state `stale` when it ages past that limit. Local-map and WGS84 poses are stored under separate keys and never converted.

## Not done in v0.1

Survey command/layers, persistent database, authentication/TLS, video, 3D map transport, Gazebo/Physical provider runs, frontend.
