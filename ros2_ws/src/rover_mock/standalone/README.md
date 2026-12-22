# Standalone Fake Rover

This is the platform-neutral Gateway-boundary emulator used by Ground Station development. Zeynep's `GS-FAKE-001` v0.1 implemented navigate/stop/return-home plus five outward MQTT streams. `GS-FAKE-002` v0.2 adds `command/survey_area` and the three survey outputs (`mission/survey_status`, `navigation/survey_route`, `perception/ground_anomalies`). This is still not full Fake/Gazebo/Physical parity.

## Survey scenarios (v0.2, v0.3 adds three)

The scenario is provider configuration chosen when the process starts; the Ground Station never sends it and must not branch on it. The same `--seed` always produces the same mission.

| `--scenario` | What happens | Final `state` / `phase` |
| --- | --- | --- |
| `no_indication` (default) | Lawnmower lanes over the polygon, no synthetic indication. | `completed` / `completed` |
| `repeated_anomaly` | One hidden synthetic target near the middle. Every observation updates the same `anomaly_id`; the first one adds a keep-out, publishes `route_revision` 2 and the rover drives around it. Route points inside the keep-out move to its edge; a rover that is inside when the keep-out appears leaves it first. | `completed` / `completed` if the ground around the keep-out was covered, else `partial`; keep-out area counted as `unreachable` |
| `unreachable_island` | A corner subarea is unreachable from the start; the rover covers the rest. | `completed` / `partial`, `completion_code` `PARTIAL_UNSCANNED_OR_UNREACHABLE` |
| `noisy_duplicate` | Same target as `repeated_anomaly`, plus noise: every `perception/ground_anomalies` message is published twice with the same `message_id` (the Ground Station must drop the copy), and one one-off reading `anomaly-0002` appears once and leaves the list after 6 s (`GHOST_DROP_S`) because it is never seen again. It gets no keep-out. | as `repeated_anomaly` |
| `degraded_detector` | The detector is degraded while the rover is in the middle band of the field (40–60 % of its width, `DEGRADED_BAND`). `telemetry/status` health is `warning` with `DETECTOR_DEGRADED`; cells driven there are `degraded` (not valid evidence) and no anomaly is reported there. | `completed` / `partial`, `PARTIAL_UNSCANNED_OR_UNREACHABLE`, `detail` says how many m² need a rescan |
| `localization_loss` | At 40 % progress (`LOC_LOSS_AT`) localization is lost for 15 s (`LOC_LOSS_S`, scaled by `--time-scale`): the rover holds position, publishes no pose, health `warning` with `LOCALIZATION_LOST`, no scanning; then it relocalizes, phase `replanning`, publishes `route_revision` + 1 and continues. | `completed` / `completed` |

Reconnect and cancellation, the last two scenarios in `docs/07_ground_station/GROUND_SURVEY_UI.md`, need no flag: stop and restart `rover-mock` (retained messages, `tests/test_reconnect.py`) and `rover-mock-send stop` (`cancelled` / `cancelled`). All 8 listed scenarios are now covered (GS-FAKE-SCENARIOS-002).

Completion rule (same as Gazebo `rover_survey` `coverage.completion`, GS-PARITY-LATENCY-001): when the route is used up, `completed` + `ALL_REACHABLE_CELLS_VISITED` only if no subarea was unreachable and unscanned reachable ground is at most 2 % of the reachable area; otherwise `partial` + `PARTIAL_UNSCANNED_OR_UNREACHABLE` with the reason in `detail`. Before this fix the Fake Rover said "all visited" with unscanned ground left (EXP_GCS_003 finding 1).

Battery (same reaction as Gazebo, R12 low-battery ADR; thresholds are simulation placeholders): at or below 20 % `telemetry/status` has `LOW_BATTERY` and a new survey is refused (`failed`, `error_code`/`completion_code` `BATTERY_LOW`, nothing scanned) while a running one continues; at or below 10 % a running survey stops, the rover drives back along its own track to the survey start and the survey ends `partial` with "retraced own track" in `detail`. It does not go home by itself. Try it with `--battery 21` (one survey, then the next one is refused) or `--battery 10.5`.

Example, from this directory with a broker running:

```bash
uv run --locked --python 3.10 rover-mock --home 0,0 --scenario repeated_anomaly --seed 42 --time-scale 4
uv run --locked --python 3.10 rover-mock-send survey 0,0 12,0 12,8 0,8
```

`--wgs84 LAT,LON` (off by default) also publishes a fake `wgs84` `telemetry_pose` around that origin (flat-earth offset, x east, y north). Without `--rtk` it claims no fix and the Ground Station must hide it (low-GNSS-fix guard, W06). MQTT 1.3.0 (W12 proposal): `--rtk fixed|float|single|none` adds a fake receiver quality (`gnss`), and `--wgs84` also sends `navigation_georeference` every 5 s (`method: sim_world_origin`, map +x = east). `--rtk-offset EAST,NORTH` moves the WGS84 pose that many metres away from the map pose, so the Ground Station shows a disagreement (W12 gap). Fake only: not a real georeference.

Fake-only limits (simulation values, not detector measurements): 0.5 m grid, lanes at most 2 m apart and spread to reach both edges, 1 m detector half-swath, 1-2500 m² polygons, self-crossing polygons rejected with `INVALID_SURVEY_POLYGON`. Each lane runs as wide as the cells its swath can reach, so lanes may leave a concave or slanted polygon. `scanned_no_indication` is never presented as safe or cleared. Still open: degraded scan, localization loss, noisy/duplicate readings, reconnect and the backend/UI survey slice.

## Detections replay (GS-PERCEPTION-VIEW-001)

`rover-mock-detections` publishes the AI team's recorded detections (`ai/samples/ground_station_v0.1/detections.jsonl`, Gazebo = simulated) on `rover/{ROVER_ID}/perception/detections`, so the Ground Station detection panel can be developed without Gazebo. Each line keeps its detections; only `rover_id` (from `.env`), `message_id` (new uuid) and `timestamp` (now) are renewed, and each message is validated before it is sent. Waits follow the recorded simulation clock (`detections_index.csv`), pauses longer than 2 s are shortened.

```bash
uv run --locked --python 3.10 rover-mock-detections --loop     # Ctrl+C to stop; --speed 2 for twice as fast
```

It can run next to `rover-mock` (separate MQTT client). It is a test helper, not a perception node.

## Fake front camera (GS-LIVE-CAMERA-001)

`rover-mock-camera` plays the camera for the Ground Station video panel without Gazebo: ffmpeg draws a moving test picture (colour bars, clock, counter; clearly not a real camera) at the sim camera's size and rate (1280×720, 15 fps) and publishes it as browser-friendly H.264 (baseline, low latency, one key frame per second) over RTSP to MediaMTX (`rtsp://127.0.0.1:8554/front`). Video never goes over MQTT. If ffmpeg stops (MediaMTX not running yet or restarted) it is started again every 2 s. Stopping the camera (Ctrl+C or a plain `kill`) also stops its ffmpeg, so no orphan keeps publishing. Needs `ffmpeg` (`brew install ffmpeg`) and MediaMTX running with `ground_station/video/mediamtx.yml`.

```bash
uv run --locked --python 3.10 rover-mock-camera     # Ctrl+C to stop; --url rtsp://host:8554/front
```

## Runtime boundary

- Runs natively on macOS/Linux or in a generic Python container.
- Does **not** import `rclpy`, `rclcpp` or ROS message packages.
- Uses MQTT directly and reads the exact registry in `compatibility/mqtt_contract.yaml`.
- Validates payloads against `interfaces/schemas/` and reuses `interfaces/examples/` in tests.
- Reads `ROVER_ID`, `ROVER_MODE=fake`, broker address and credentials from the local untracked `.env`; no identity or secret is hardcoded.

## Layout and ownership

```text
standalone/
├── pyproject.toml                 # dependencies and rover-mock entry point
├── uv.lock                        # committed cross-platform dependency resolution
├── src/rover_mock_gateway/        # transport, state machine and scenario providers
└── tests/                         # current schema tests; behavioral/fault tests must expand
```

`pyproject.toml` and `uv.lock` belong together here. Commit lock changes with dependencies; never commit `.venv` or `.env`. On macOS/Linux, copy the Zeynep runtime template to root `.env`, validate it, then from this directory run `uv sync --locked --python 3.10` and `uv run --locked --python 3.10 pytest -q`. A local MQTT broker is required for live commands but not for schema-only tests. The `rover-mock` process is separate from both `ground_station/backend/` and `ground_station/frontend/`; `rover-mock-send` is only a temporary command test helper, not the backend.

Acceptance behavior is in `docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md`; exact wire paths are in `compatibility/mqtt_contract.yaml`. Retained/stale/reconnect, degraded/localization-loss survey scenarios, backend/UI and Gazebo-switch tests remain open. No physical rover endpoint is accepted.
