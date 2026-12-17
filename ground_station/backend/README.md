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

Settings come from the repository root `.env` (`ROVER_ID`, `MQTT_HOST`, `MQTT_PORT`, optional `MQTT_USERNAME`/`MQTT_PASSWORD`, optional `GS_HTTP_HOST`/`GS_HTTP_PORT`), or from a Gateway endpoint file with `GS_GATEWAY=<name>` (W10, see below). The HTTP server binds to `127.0.0.1` by default; there is no authentication yet, so it must not be exposed publicly. H4: a `GS_HTTP_HOST` other than this computer (`127.x`, `localhost`, `::1`) stops the start with a Turkish message unless `GS_HTTP_REMOTE=allowed` is given in the shell (ignored in `.env`, like `GS_PHYSICAL_MOTION`).

## HTTP interface v0.1

Route names are this task's proposal; MQTT topics and JSON fields are frozen elsewhere.

| Method | Path | Effect |
| --- | --- | --- |
| GET | `/api/health` | `status`, `rover_id`, `broker_connected`, `contract_version` |
| GET | `/api/rover` | Snapshot: `pose.local_map`, `pose.wgs84` (kept separate), latest message per topic with `received_at` and `stale`, rejected-message counters |
| GET | `/api/missions` | Missions sent or seen, newest first, also from earlier backend runs (mission database, see below). GS-side notes: `superseded_by` (a newer mission ran), `no_answer_after_s` (W09: no `mission_status` within 10 s) |
| POST | `/api/missions/navigate` | Body `{"coordinate_system": "local_map", "target": {"x_m", "y_m", "yaw_rad", "z_m"?}}`. Backend adds `mission_id` and `frame_id: map`, validates against `command_navigate.schema.json`, publishes `rover/{rover_id}/command/navigate` |
| POST | `/api/missions/survey` | Body `{"boundary": [{"x_m", "y_m"}, ...], "policy_version"?}` (at least 3 corners, default policy `survey-policy-v0.1`). Backend adds `mission_id`, `coordinate_system: local_map`, `frame_id: map`, validates against `command_survey_area.schema.json`, publishes `rover/{rover_id}/command/survey_area`. W09: a self-crossing polygon or one under 1 m² is refused here with `422 POLYGON_INVALID` (same rule as the map, `polygon.py`); other limits (e.g. maximum area) are checked by the rover, which answers on `mission/status` |
| POST | `/api/missions/{mission_id}/stop` | Body `{"reason"}` (default `operator_request`) -> `command/stop` |
| GET | `/api/missions/{mission_id}/report.csv` | GS-REPORT-EXPORT-001: one mission's report as CSV (UTF-8 with BOM; first column = section). `404 MISSION_NOT_FOUND` if the id is unknown (not in the mission database) (`report.py`) |
| GET | `/api/missions/{mission_id}/report.pdf` | The same report as an A4 PDF (Turkish letters, Helvetica, no new dependency: `pdf.py`). Both carry mode, UTC times, map frame + georeference state, software/contract revision and the statement "Rover kanıtı arazi temizleme sertifikası değildir." |
| POST | `/api/missions/return_home` | Body `{"reason"}` (default `operator_request`) -> `command/return_home` with new `mission_id`, `home_reference: configured_home` |
| GET | `/api/cloud` | Colored 3D cloud files on offer: `available`, `simulated`, `frame`, `axes`, `transport`, `files[{name, label, size_bytes}]`. Read from `manifest.json` in `GS_CLOUD_DIR` (default `ai/samples/ground_station_v0.1`, the AI team's simulated sample). The 3D transport is TBD; this is a sample-file route, not a stream |
| GET | `/api/cloud/{name}` | One `.ply` file (`colorized_scan.ply` or `colorized_map.ply` only; any other name 404 `CLOUD_FILE_NOT_FOUND`) |
| GET | `/api/map/live?known=<message_id>` | MQTT 1.2.0 live 3D map (`mapping_cloud`, ADR 2026-12-03; `live_map.py`). Newest map only: `in_contract`, `available`, `received_count`, `stale_after_s` (15), and once a map came `message_id`, `map_stamp`, `age_s`, `stale`, `received_at`, `received_age_s`, `frame_id`, `voxel_size_m`, `point_count`, `source_point_count`, `truncated`, `encoding`, `scale_m`, `origin`, `points_b64`. `points_b64` is `null` when `known` is the newest `message_id` (the screen already has it). The map (~320 kB) is never in `/api/rover`, on `/ws` or in the event log |
| GET | `/api/events?limit=200` | Event log, oldest first (at most 500). See "Event log" below |
| GET | `/api/hardware` | Hardware delivery status (W06), read-only from `config/hardware/bom.yaml`: `available`, `source`, `status_date`, `groups`, `counts`, `components[{key, name, group, physical_state, selection_state, model, screen_source}]`. Groups: `olculdu` (verified), `geldi` (received / reported_present_unverified), `gelecek` (ordered / selected), `gelmedi` (requirement_only / candidate / not_present / not_confirmed), `bilinmiyor` (any other value, never guessed). See `hardware.py` |
| GET | `/api/video` | Where the browser plays the live front camera (W08, `video.py`). Only an address, never video bytes. `VIDEO_TRANSPORT=webrtc` in `.env` -> `{"available": true, "transport": "webrtc", "protocol": "whep", "url": GS_VIDEO_URL, "relay": "mediamtx"}` (default URL `http://127.0.0.1:8889/front/whep`). Otherwise `{"available": false, "transport", "reason"}` with `VIDEO_TRANSPORT_TBD` (shared default), `RTSP_NOT_PLAYABLE_IN_BROWSER`, `VIDEO_URL_INVALID` or `VIDEO_TRANSPORT_UNKNOWN` |
| GET | `/api/gateway` | W10 (`gateway.py`): which Gateway endpoint is in use: `name`, `kind` (`env`, `fake`, `gazebo`, `physical`, `custom`), `file`, `rover_id`, `mqtt{host, port, tls, tls_verify_host, login, connected}` (never the user name or password), `video{transport, url}`, `rover_runtime_mode`, `expected_runtime_mode`, `mismatch` (endpoint name vs the rover's own `runtime_mode`), `physical`, `physical_motion` (`n/a`, `blocked`, `allowed`). See "Gateway endpoints" below |
| POST | `/api/drafts` | W08 operator request -> high-level **draft**, sends nothing (`drafts.py`). Body `{"text" (1..300 chars), "source": "voice"|"typed"}`; speech becomes text in the browser, audio never reaches the backend. Answer 201: `draft_id`, `action` (`navigate_to`, `survey_area`, `stop`, `return_home`; or `not_allowed`, `unknown`, `capture_image`/`inspect`/`generate_report` = no contract command yet), `status` (`ready`, `needs_input`, `rejected`), Turkish `summary`, `params`, `problems`, `warnings`, `expires_at` (2 min). Event `draft_created` |
| GET | `/api/drafts` | Last 20 drafts, newest first (memory only) |
| POST | `/api/drafts/{draft_id}/approve` | The operator approves: the draft's command is built by the same code as the mission routes, schema-checked and published **once**. 202 like the mission routes. Errors: 404 `DRAFT_NOT_FOUND`, 409 `DRAFT_NOT_READY` / `DRAFT_ALREADY_DECIDED`, 410 `DRAFT_EXPIRED`; if the broker is down (503) the draft stays approvable. Event `draft_approved` |
| POST | `/api/drafts/{draft_id}/reject` | Operator discards the draft; nothing is sent. Event `draft_rejected` |
| GET | `/api/gnss` | Low-GNSS-fix guard (W06): `fix`, `absolute_allowed`, `wgs84_received`, `reason`. Absolute (WGS84) position is allowed only with `rtk_fixed`; contract 1.1.0 has no fix field, so `fix` is `unknown` and the guard is always on. See `gnss.py` |

Command responses are `202 {"mission_id", "message_id", "topic"}`. Errors: `422 SCHEMA_INVALID` (with schema error list), `409 GNSS_FIX_LOW` (WGS84 navigate blocked by the low-GNSS-fix guard; today always, because there is no fix field), `409 WGS84_DISABLED` (even with RTK fixed, WGS84 stays disabled until the georeference policy is accepted), `503 BROKER_DISCONNECTED` (commands are never queued for later). `409 PHYSICAL_MOTION_BLOCKED` (W10: motion command to a physical rover before the safety acceptance; Stop is never blocked). `422 POLYGON_INVALID` (W09: a survey polygon whose edges cross or whose area is under 1 m², the same rule the map uses; also for approved drafts; `reason` says which).

`command/survey_area` and survey layers are a separate acceptance slice and are not exposed yet.

## WebSocket `/ws`

On connect the server sends `{"type": "snapshot", "snapshot": <same as GET /api/rover>, "events": [<last 200 events>]}`, then pushes:

- `{"type": "rover_message", "topic": "<registry key>", "message": <validated MQTT payload>}`
- `{"type": "command_sent", "topic": "<registry key>", "message": <published command>}`
- `{"type": "broker", "connected": true|false}`
- `{"type": "event", "event": <one event log entry>}`

A browser that reconnects gets a fresh snapshot and event list, so nothing from the gap is missing on screen.

## Event log (events.py, GS-EVENTS-RECONNECT-001, W05)

Only *changes* become events, so the list stays readable: backend start/stop; broker connected / lost / unreachable (once per outage) / back (with outage length); rover first heard / silent (no accepted message for `telemetry_status.stale_after_seconds`, 10 s) / back; command sent / blocked (broker down) / rejected (schema); `mission/status` state change; `mission/survey_status` phase change and new suspected hazards (worded "aday", never "safe"); `telemetry/status` operating state or health change; rejected incoming messages (at most one per reason every 30 s; an old retained message is information, not a warning).

Entry: `{"id", "time" (UTC ISO), "kind", "category": link|command|mission|data|system, "level": info|warn|error, "text" (Turkish, for the operator), "mission_id"?}`.

Kind `gnss_fix_low` (category `data`, level `warn`): a WGS84 pose arrived but the low-GNSS-fix guard (`gnss.py`) does not allow absolute position. Written once per data streak (again only after the rover was silent), so a 2 Hz pose stream does not flood the log.

Every event is also appended as one JSON line to `ground_station/backend/logs/events.jsonl` (`logs/` is git-ignored). On start the backend reads the last 500 lines back, so a restart keeps the history on screen. `GS_EVENT_LOG=off` keeps events in memory only; `GS_EVENT_LOG=/some/file.jsonl` writes elsewhere. A write error never stops the backend.

## Mission database (GS-MISSION-DB-001)

Missions and what their report needs (sent command, last survey status, every suspected point, GS-side notes such as `no_answer_after_s`, `superseded_by`, `orphaned_after_s`) are written to one SQLite file, `ground_station/backend/logs/missions.sqlite3` (git-ignored; `sqlite3` is part of Python, no new dependency, no server). Every event is written there too, so a report finds an old mission's events even after many newer ones. On start the backend reads the missions back: `GET /api/missions` and both report routes work for missions of earlier runs (TESLIM.md H3).

- `GS_DB=off` keeps missions in memory only (as before); `GS_DB=/some/file.sqlite3` (or a path relative to the repository) uses another file. `gateway_check.py` uses `off`, `gs_screen_record.py` its own temporary file, so rehearsals never mix into the operator's history.
- Nothing about the rover is assumed after a restart: a mission saved as running stays running until the rover reports again, or H1's rule (rover idle 5 s, silent about it) marks it "sonuç gelmedi". A mission that never got an answer starts its 10 s "no answer" clock again.
- The rover's retained messages about a saved mission do not log the same changes twice (the event watcher starts from the saved state).
- The report's "Veri kaynağı (mod)" is the source written on the mission's own events, so an old Fake mission stays "Fake" after a switch to Gazebo.
- A write error (disk full, file removed) never stops the backend: one warning, then memory only. A broken file or one written by a newer version stops the start with a Turkish message (back the file up and delete it, or set `GS_DB`).
- Tables: `missions(mission_id, seq, record, command_data, survey, anomalies)` (JSON text), `events(id, time, mission_id, category, body)` and (version 2) `revisions(id, mission_id, kind, received_at, body)`; layout version in `PRAGMA user_version` (`store.py`, `SCHEMA_VERSION`). A version 1 file is upgraded in place on start (the new table is added, nothing is changed).
- Survey history (GS-SURVEY-HISTORY-001, GROUND_SURVEY_UI.md "Persistence"): `revisions` is append-only. `kind=route`: one row per new `route_revision` of `navigation/survey_route` (points x/y). `kind=anomaly`: one row each time a suspected point is first reported, moves, changes uncertainty or confidence (`revised`), leaves the rover's list (`dropped`) or returns (`back`); a growing `observation_count` alone is not a revision. Rows are never changed or deleted; retained copies after a restart add nothing. The report lists every route revision (number, time, points, length) and a summary of the point history (first report, list changes, confidence moves of 10 points or more and the last state; the title says how many of the stored changes are shown). Look inside with `sqlite3 ground_station/backend/logs/missions.sqlite3 "select mission_id, json_extract(record, '$.state') from missions order by seq"`.
- To start with an empty history, stop the backend and move the file away (`mv ground_station/backend/logs/missions.sqlite3 ~/Desktop/`).

Mission failure reasons (GS-FAILURE-REASONS-001): a `failed` / `cancelled` mission event names the reason in Turkish with the code, e.g. `Görev 1a2b3c4d: sürüyor → başarısız (Hedef haritalanan alanın dışında, kod GOAL_OUTSIDE_MAP)`. Table: `src/gs_backend/failures.py`, equal to the screen's `frontend/src/failures.ts` (`tests/test_failures.py`). An unknown code is shown as it is. The MQTT contract is unchanged (`error_code` is free text). To see the reasons on screen without Gazebo, with broker and backend running: `uv run --project ground_station/backend python ground_station/tools/failure_reasons_demo.py` (publishes four short made-up failed missions, retain false).

## Reconnect behaviour and test

paho-mqtt reconnects by itself (1 s doubling to at most 10 s) and `on_connect` subscribes again to every inbound topic. While the broker is down, commands get `503 BROKER_DISCONNECTED` and are **not queued**: a late motion command is dangerous; the operator presses again after the link is back.

`tests/test_reconnect.py` proves it with a real mosquitto it starts on a free port: connect, accept a rover message, stop the broker (backend notices, refuses a command), start it again on the same port (backend reconnects without help, renews subscriptions, accepts a new rover message, a new command reaches the rover, the refused command never arrives). It looks for `mosquitto` on PATH, `/opt/homebrew/sbin`, `/usr/local/sbin`, `/usr/sbin` or `$MOSQUITTO`, and is skipped if not found. Run alone with `uv run --locked pytest -q tests/test_reconnect.py -s` (prints the reconnect time).

## Parity and latency (GS-PARITY-LATENCY-001, W09)

`ground_station/tools/gcs_latency.py` listens to the same rover on the broker and on `/ws` at once and compares them: every rover message must reach the WebSocket with the same `message_id` and the same JSON (parity), per-topic latency (rover timestamp -> MQTT -> WebSocket) and gaps (continuity, against `stale_after_seconds`), then navigate + stop pairs through HTTP (command -> first `mission_status`, stop -> `cancelled`). Thresholds are fixed in the file. From the repository root, with broker, rover and backend running:

```bash
uv run --project ground_station/backend python ground_station/tools/gcs_latency.py --survey "0,0 12,0 12,8 0,8"
```

If the rover runs on another computer (Gazebo over Tailscale) the rover-timestamp numbers include the clock difference; the tool warns, and the backend share and the command round trip stay valid.

Finding (EXP_GCS_005): with a default mosquitto, retained QoS 1 messages (status, mission) waited ~40 ms (Nagle + delayed ACK) and stop -> `cancelled` p95 was ~90 ms. The backend and the Fake Rover now set `TCP_NODELAY` on their MQTT socket; the broker needs `set_tcp_nodelay true` too (`ground_station/tools/mosquitto_dev.conf`). Both together: rover -> WebSocket p95 ~5 ms on one computer.

## End-to-end demo, operator errors, video (GS-E2E-DEMO-001, W09)

`ground_station/tools/gs_e2e_check.py` acts like the operator: it only uses the HTTP API and reads the answers back (missions, rover snapshot, event log); a side listener on the broker counts what really left the Ground Station. One call = one phase; between phases the B script stops/starts a program (rover, broker, camera, MediaMTX). Phases: `demo` (connect, navigate, survey with suspected points, typed/voice draft -> approve, stop, return home, event log, no video on MQTT), `errors` (bow-tie / tiny / 2-corner polygon, WGS84 target, missing field, driving words, safety bypass, missing coordinates, double approve, approve after reject, unknown draft: each refused and nothing reaches the broker; a too-large area is refused by the rover and its reason is shown), `rover_off` / `rover_back`, `broker_off` / `broker_back`, `video` / `video_lost` / `video_back` (RTSP stream, a real WebRTC/WHEP playback with aiortc like the browser, camera and MediaMTX loss and recovery). `report` prints the table. Thresholds are fixed in the file. Results: `workspaces/ground_station/experiments/EXP_GCS_006.md`.

```bash
uv run --project ground_station/backend --with aiortc==1.9.0 python ground_station/tools/gs_e2e_check.py demo --out /tmp/e2e.jsonl
```

Two backend rules came out of it:

- `POST /api/missions/survey` (and an approved survey draft) refuses a polygon the map would refuse: `422 POLYGON_INVALID` (`polygon.py`). Fewer than 3 corners stays `422 SCHEMA_INVALID`.
- A navigate / survey / return-home command that gets no `mission_status` at all within 10 s (`NO_ANSWER_AFTER_S`; H2: `GS_NO_ANSWER_S=<3-120>` in `.env` or the shell changes it, e.g. 25 for a slow Gazebo) gets the GS-side note `no_answer_after_s` in `/api/missions` and one `command_no_answer` warning event (rover off, wrong `rover_id` or broker). The mission stays active, so Stop stays available; a late answer clears the note.

## Gateway endpoints (GS-GATEWAY-ENDPOINT-001, W10)

Moving to the physical Rover Gateway is a configuration change only: `GS_GATEWAY=<name>` reads `ground_station/gateways/<name>.env` (broker host/port, optional user/password and TLS, video address, optional `ROVER_ID`). Shell variables > endpoint file > `.env`; with an endpoint chosen, `.env`'s broker/video values are ignored. An empty `MQTT_HOST` stops the start (never guessed). Rules and the file list: [`ground_station/gateways/README.md`](../gateways/README.md).

```bash
GS_GATEWAY=gazebo uv run --locked gs-backend
GS_GATEWAY=physical uv run --project ground_station/backend python ground_station/tools/gateway_check.py check   # from the repository root
```

Physical motion lock: when the endpoint name starts with `physical` or the rover reports `runtime_mode: real`, navigate / survey / return-home (and approved drafts) answer `409 PHYSICAL_MOTION_BLOCKED` with a Turkish `reason` and a `command_refused` event; nothing is published. Stop always goes out. `GS_PHYSICAL_MOTION=allowed` (shell only, after the electrical/vehicle safety acceptance) opens it.

`gateway_check.py rehearsal` (EXP_GCS_007) starts a mosquitto with a plain local listener for the rover side and a TLS + password listener for the Ground Station, then runs the real backend with different endpoint files: fake, physical (TLS + password, lock on), physical with the lock opened, wrong password, wrong CA, empty address; and compares what the screen receives. The routes and fields the screen relies on are pinned in `tests/test_ui_contract.py` (`ground_station/UI_CONTRACT_FREEZE.md`).

## Consumer rules (state.py)

Incoming messages are processed in this order; a failure drops the message and increments a counter in the snapshot: invalid JSON, schema-invalid, foreign `rover_id`, duplicate `message_id` (last 1000 kept), retained message older than the topic's `stale_after_seconds`. The snapshot also marks stored state `stale` when it ages past that limit. Local-map and WGS84 poses are stored under separate keys and never converted.

## Not done in v0.1

Persistent database (events go to a JSON-lines file only), authentication/TLS, video relay (by design: the browser plays MediaMTX directly), 3D map transport, Gazebo/Physical provider runs, frontend.

## Voice / typed requests as drafts (GS-VOICE-DRAFTS-001, W08)

`deadlines.pdf` W08 (Ground Station): voice requests are first handled as a high-level draft under operator control. AGENTS.md: voice/LLM layers use high-level actions only, never motors, never bypass Nav2/safety/E-stop.

- `drafts.py` is a small rule-based Turkish parser (no LLM, offline, deterministic, tested in `tests/test_drafts.py`). It maps one request to one of the four contract commands. Numbers are only taken from the text ("x 5 y 3", "5, 3", "beş üç", "eksi 2,5"); a missing value makes the draft `needs_input`, never a guess. Heading "yönü 90 derece" -> `yaw_rad`, default 0 with a warning. Survey: two opposite corners "0 0 ile 10 8 arasını tara" -> rectangle; other shapes are drawn on the map. `stop` targets the newest unfinished mission ("acil" -> `safety_request`, "iptal" -> `mission_cancel`).
- Refused (`rejected`): driving words (ileri/geri git, sola/sağa dön, hız, motor, manuel, teleop), safety bypass (E-stop, Nav2, engel/çarpışma kapat), WGS84 targets (`WGS84_DISABLED`), and actions without a contract command. Two actions in one sentence -> `needs_input` (one draft = one action); "dur" always wins.
- A draft lives 2 minutes and can be approved once. Approval is the only path that sends.
- An LLM could later produce the same draft shape behind the same approval step; the boundary does not change.
