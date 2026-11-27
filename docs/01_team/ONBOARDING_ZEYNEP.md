# Zeynep Çakır — Ground Station Onboarding

Role: Ground Station, Backend, IoT and Remote Communication. Zeynep is the sole active owner; Baran returned to AI/Perception on 2026-10-16.

**Karar yetkisi (2026-11-07):** [DECISION_AUTHORITY.md](DECISION_AUTHORITY.md) gereği Ground içindeki UI, FastAPI route, Fake Rover, test, `ground_station/tools` geliştirme köprüsü, yerel Docker/GPU ayarı ve CI-yeşil `develop` teslimi için Oğuzhan onayı bekleme. Mevcut wire contract'ı kullan. Yeni Gateway/MQTT alanı gerekiyorsa ilgili Rover Core/Gateway sahibiyle ADR, schema, parity ve testleri birlikte hazırla; kaptanın ayrıca imzası genel şart değildir. `main` release ve fiziksel hareket ayrı kapıdır.

## TURAN Ground ürün hedefi (2026-11-04)

Git düzeltmesi: Fake Rover v0.2 survey provider'ı PR #10 merge commit'i `c998a41` ile `develop` üzerindedir. Aşağıdaki ilk görevlerin v0.1 anlatımı tarihsel kesittir; bugün açık olan iş survey backend/UI ve Gazebo provider geçişidir.

Altı ekran ve uygulama/aday ayrımı için [TURAN_GROUND_REQUIREMENTS.md](../07_ground_station/TURAN_GROUND_REQUIREMENTS.md), modül semantiği için [module_standard.md](../09_modules/module_standard.md) ve kanıt için `workspaces/ground_station/STATUS.md` oku. Mevcut uygulamanın gerçekten tamamlanan kısmını güncel Git/STATUS ile doğrula; panorama, RTK, 3B viewer/stream, modül tabı ve yeni görev komutları varsayılan olarak hazır sayılmaz. Frozen MQTT 1.1.0/schema 1.0.0 üzerinden survey akışını ve Gazebo geçişini geliştir; provider değişiminde `RoverTransport` ve UI domain modeli aynı kalsın. Gelecek modül kimlik/health ve pause/resume/no-go gibi komutlar için etkilenen Gateway/AI sahipleriyle ADR, schema/example ve Fake/Gazebo/Physical parity tasarla. Yeni UI butonu tek başına komut contract'ı değildir. Video WebRTC/RTSP, 3B bulut ayrı aktarım; ikisi de MQTT payload'ı değildir. RTK FIX/heading ile local-map pozunu karıştırma; stale/simulated/unavailable durumunu açık göster. Fiziksel E-stop yazılım Stop'tan ayrıdır.

## Mandatory Read Order

Read root AI/project files, canonical Interface v1 and Message Schemas, `compatibility/mqtt_contract.yaml`, every `interfaces/schemas/*.json` and valid example, `GROUND_STATION_API.md`, `GROUND_SURVEY_UI.md`, `FAKE_ROVER_ARCHITECTURE.md`, mine-aware scope/safety docs, Development Environment, then `workspaces/ground_station/CONTRACT_USAGE.md` and workspace records. Also read `people/registry.yaml`, `people/zeynep_cakir/PROFILE.md` and the newest record in `people/zeynep_cakir/AI_WORKLOG.md`.

## Daily macOS Path

Physical-provider authority is `docs/03_hardware/CURRENT_HARDWARE_STATE.md`; reported presence alone does not enable a real endpoint.

Zeynep runs frontend, FastAPI, MQTT/WebSocket, database/map and the separate Fake Rover process natively on macOS; local full ROS/Gazebo is not required. Gazebo/future physical integration connects only through the Gateway; Zeynep uses Tailscale + Remote SSH into the Jammy/Humble Linux container when full ROS access is needed.

Current provider state is simulation-primary: a partial chassis/drive/compute platform is reported present but no accepted physical Gateway/sensor stack exists. `Physical Rover` stays unavailable until Gateway, network and safety acceptance are recorded. Zeynep's UI continues Fake -> Gazebo -> Physical through the same `RoverTransport`; reported presence is not a usable endpoint.

Zeynep copies `compatibility/env/zeynep.env.example` to root `.env` and runs `bash compatibility/validate_runtime_env.sh .env`. Personal Fake Rover work uses `ika-dev-zeynep`; switch to the `integration` identity only for a coordinated shared test.

## Exact Boundary

The UI/backend never imports ROS messages and never talks to DDS. It publishes/subscribes only through the following frozen Gateway topics:

- Commands: `rover/{rover_id}/command/navigate`, `rover/{rover_id}/command/stop`, `rover/{rover_id}/command/return_home`.
- Survey command: `rover/{rover_id}/command/survey_area` with a validated local-map polygon.
- Inputs: existing telemetry/detections/mission status plus `perception/ground_anomalies`, `mission/survey_status` and `navigation/survey_route`.
- Exact QoS, retain and schemas come from `compatibility/mqtt_contract.yaml`.
- Local targets use `local_map` + `map` x/y metres; global targets use `wgs84` latitude/longitude. Never mix or silently convert.

Backend parses the common v1 envelope and validates JSON Schema before use. UI receives one internal view model independent of source. It may display `runtime_mode`, but behavior/routes/components do not branch on fake/gazebo/real.

Local `map` pose is the required v1 continuous state. WGS84 stays disabled until GNSS/RTK hardware, fix-quality thresholds and georeference policy are accepted; keep local/global stores explicit and never interpret one as the other.

## Fake Rover Rule

Fake Rover is a separate Gateway-boundary emulator. It consumes the exact command topics and publishes the exact telemetry/perception/mission schemas. When integration changes to Gazebo or physical rover, only provider process/config/broker endpoint changes; frontend/backend contract and UI code do not.

For survey, show separate colorized 3D/elevation, traversability, coverage/evidence, suspected-hazard and candidate-route layers, plus a distinct 2D GNSS/local-map view. Never label `scanned_no_indication` safe/cleared or a candidate route safe for people. Full/colorized point clouds do not use MQTT; 3D transport is a separate TBD API/WebSocket/artifact decision. Charging/key/contactor fault state, when implemented, arrives through existing status schemas rather than UI-specific ROS/DDS access.

Use mission states exactly: `created`, `accepted`, `running`, `completed`, `failed`, `cancelled`. Deduplicate `message_id`, reject unsupported schemas, reject stale retained state and never execute retained commands. Video remains WebRTC/RTSP, not MQTT.

## First Tasks

Product code goes to `ground_station/backend/` (FastAPI + single `RoverTransport`) and `ground_station/frontend/` (React/equivalent UI); the standalone Fake Rover stays at `ros2_ws/src/rover_mock/standalone/` as a separate broker client. `workspaces/ground_station/` contains task memory, not app code. Keep `pyproject.toml` and committed `uv.lock` together per Python app; never commit `.venv`/`.env`. [Product layout](../../ground_station/README.md) is the starting map for Zeynep and her AI.

`GS-FAKE-001` v0.1 covered navigate/stop/return-home and five outward topics; `GS-FAKE-002` v0.2 survey/anomaly/route provider code is merged to `develop`. Retained/stale/reconnect, backend/UI survey and Gazebo parity gates remain open; do not label this full Fake Rover acceptance.

1. Implement schema-validation tests and a single `RoverTransport` abstraction.
2. Run the Fake Rover as a separate process against the same MQTT broker.
3. Implement map mode explicitly and the mission state machine.
4. Test invalid messages, duplicates, stale retained state, disconnect/reconnect and stop.
5. Replace Fake Rover with Linux Gazebo Gateway without modifying UI/business schemas. Physical replacement is a later task only after hardware receipt is documented.
6. Add deterministic no-indication, repeated anomaly, degraded scan, unreachable-area and replanning Fake scenarios.
7. Record `EXP_GCS_###` results.

## Git Delivery

On a clean macOS/Remote-SSH session run `bash scripts/sync_develop.sh` before opening `feature/ground-station-*`. Name Zeynep as the actual owner. Fake Rover, backend and UI work is visible to other chats only after review/test, merge to `develop` and push to `origin/develop`. Daily Ground Station work never targets `main`; the release coordinator promotes an accepted full-system version later.

## Mandatory End-of-Task Record

Before ending: update Ground Station `ACTIVE_TASK.md`, `STATUS.md`, append `WORKLOG.md`, and write `HANDOFF.md` for Gateway/AI needs. Prepend a detailed record to `people/zeynep_cakir/AI_WORKLOG.md`. Explicitly separate the AI tool from Zeynep as human owner. Record routes/topics/schemas and files touched, tests actually run and not run, Fake/Gazebo/real mode, Git branch/commit/share state, failures/TBDs and exact next step. This preserves Fake -> Gazebo -> physical migration history without changing the outward contract. Contract changes require shared coordination and synchronized ADR/docs/registry/schema/example/tests.
