# Zeynep Çakır + Baran Azabağaoğlu — Ground Station Onboarding

Shared role: Ground Station, Backend, IoT and Remote Communication. Every task names Zeynep or Baran as the actual human owner.

## Mandatory Read Order

Read root AI/project files, canonical Interface v1 and Message Schemas, `compatibility/mqtt_contract.yaml`, every `interfaces/schemas/*.json` and valid example, `GROUND_STATION_API.md`, `FAKE_ROVER_ARCHITECTURE.md`, Development Environment, then `workspaces/ground_station/CONTRACT_USAGE.md` and workspace records. Also read `people/registry.yaml`; Zeynep reads `people/zeynep_cakir/PROFILE.md` + `AI_WORKLOG.md`, while Baran reads `people/baran_azabagaoglu/PROFILE.md` + `AI_WORKLOG.md`.

## Daily macOS Path

Zeynep runs frontend, FastAPI, MQTT/WebSocket, database/map and the separate Fake Rover process natively on macOS; local full ROS/Gazebo is not required. Baran works from Ubuntu/Linux with the same frontend/backend/Fake Rover contracts and may use the shared Docker/devcontainer path. They do not build separate Zeynep/Baran APIs or schemas. Gazebo/future physical integration connects only through the Gateway; Zeynep uses Tailscale + Remote SSH into the Jammy/Humble Linux container when full ROS access is needed.

Current provider state is `SIMULATION_ONLY`: Fake/Gazebo only, because no physical rover hardware exists. `Physical Rover` in the transport abstraction is a future provider name, not an available endpoint. Until Oğuzhan updates `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, Zeynep's AI must not claim that Oğuzhan selected hardware or that a physical Gateway can be tested.

Zeynep copies `compatibility/env/zeynep.env.example`; Baran copies `compatibility/env/baran.env.example` to root `.env`. Each runs `bash compatibility/validate_runtime_env.sh .env`. Personal Fake Rover work uses that person's rover ID; switch to the `integration` identity only for a coordinated shared test.

## Exact Boundary

The UI/backend never imports ROS messages and never talks to DDS. It publishes/subscribes only through the following frozen Gateway topics:

- Commands: `rover/{rover_id}/command/navigate`, `rover/{rover_id}/command/stop`, `rover/{rover_id}/command/return_home`.
- Inputs: `rover/{rover_id}/telemetry/pose`, `rover/{rover_id}/telemetry/status`, `rover/{rover_id}/telemetry/battery`, `rover/{rover_id}/perception/detections`, `rover/{rover_id}/mission/status`.
- Exact QoS, retain and schemas come from `compatibility/mqtt_contract.yaml`.
- Local targets use `local_map` + `map` x/y metres; global targets use `wgs84` latitude/longitude. Never mix or silently convert.

Backend parses the common v1 envelope and validates JSON Schema before use. UI receives one internal view model independent of source. It may display `runtime_mode`, but behavior/routes/components do not branch on fake/gazebo/real.

Local `map` pose is the required v1 continuous state. WGS84 stays disabled until GNSS/RTK hardware, fix-quality thresholds and georeference policy are accepted; keep local/global stores explicit and never interpret one as the other.

## Fake Rover Rule

Fake Rover is a separate Gateway-boundary emulator. It consumes the exact command topics and publishes the exact telemetry/perception/mission schemas. When integration changes to Gazebo or physical rover, only provider process/config/broker endpoint changes; frontend/backend contract and UI code do not.

Use mission states exactly: `created`, `accepted`, `running`, `completed`, `failed`, `cancelled`. Deduplicate `message_id`, reject unsupported schemas, reject stale retained state and never execute retained commands. Video remains WebRTC/RTSP, not MQTT.

## First Tasks

1. Implement schema-validation tests and a single `RoverTransport` abstraction.
2. Run the Fake Rover as a separate process against the same MQTT broker.
3. Implement map mode explicitly and the mission state machine.
4. Test invalid messages, duplicates, stale retained state, disconnect/reconnect and stop.
5. Replace Fake Rover with Linux Gazebo Gateway without modifying UI/business schemas. Physical replacement is a later task only after hardware receipt is documented.
6. Record `EXP_GCS_###` results.

## Git Delivery

On a clean macOS/Linux/Remote-SSH session run `bash scripts/sync_develop.sh` before opening `feature/ground-station-*`. Name Zeynep or Baran as the actual owner. Fake Rover, backend and UI work is visible to other chats only after review/test, merge to `develop` and push to `origin/develop`. Daily Ground Station work never targets `main`; the release coordinator promotes an accepted full-system version later.

## Mandatory End-of-Task Record

Before ending: update Ground Station `ACTIVE_TASK.md`, `STATUS.md`, append `WORKLOG.md`, and write `HANDOFF.md` for Gateway/AI needs. Prepend a detailed record to the actual owner's log: `people/zeynep_cakir/AI_WORKLOG.md` or `people/baran_azabagaoglu/AI_WORKLOG.md`. Do not update both merely because the role is shared. Explicitly separate the AI tool from the human owner. Record routes/topics/schemas and files touched, tests actually run and not run, Fake/Gazebo/real mode, Git branch/commit/share state, failures/TBDs and exact next step. This preserves Fake -> Gazebo -> physical migration history without changing the outward contract. Contract changes require shared coordination and synchronized ADR/docs/registry/schema/example/tests.
