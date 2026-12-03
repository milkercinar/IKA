# Ground Station — product code layout

2026-11-04 TURAN Ground altı ekranlı ürün hedefi ve mevcut uygulama ayrımı [TURAN_GROUND_REQUIREMENTS.md](../docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md) içindedir. `ground_station/backend/README.md` ve `ground_station/frontend/README.md` gerçek mevcut route/UI kanıtıdır; bu dosyanın eski ilk-kurulum anlatımı tarihsel kesittir.

Owner: Zeynep Çakır. This directory is the product-code home; `workspaces/ground_station/` is the task/status/history home, not an application package.

```text
ground_station/
├── backend/   FastAPI application, one RoverTransport, MQTT client, persistence and WebSocket
├── frontend/  React/equivalent operator UI, 2D/3D views and mission controls
├── tools/     development-only helpers (bag -> CSV, parity/latency measurement, dev broker config)
└── video/     MediaMTX settings for the live front camera (RTSP in, WebRTC out)

ros2_ws/src/rover_mock/standalone/  separate Python/MQTT Fake Rover provider
ros2_ws/src/rover_gateway/          ROS-side Gazebo/physical Gateway
```

Backend FastAPI v0.1 ve frontend React/TypeScript v0.2 2026-11-01 itibarıyla `develop` üzerindedir; bellek içi geçmiş ve local-map ekranı vardır. Panorama, gerçek RTK, 3B viewer/stream, modül UI, fiziksel provider ve tam survey backend/UI henüz yoktur. Zeynep her yeni dilimi ayrı `feature/ground-station-*` görevinde kanıtlar ve kişisel/workspace günlüğüne yazar.

## One outward contract

```text
Frontend -> Backend HTTP/WebSocket -> one RoverTransport -> MQTT broker
                                                    <- Fake Rover OR Gazebo Gateway OR Physical Gateway
```

The Fake Rover is a distinct broker client, not an in-process backend mock. Changing provider changes process/configuration, not API domain models, UI view models, MQTT topic names or JSON schemas. `compatibility/mqtt_contract.yaml` and `interfaces/schemas/` are the executable wire authority; [Interface v1](../docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md) is the human-readable source. No direct ROS/DDS dependency belongs in the backend or frontend. Video and 3D point clouds do not ride in MQTT payloads.

The physical tank is not a usable Ground Station endpoint yet. Current partial hardware is `reported_present_unverified`; see [current hardware state](../docs/03_hardware/CURRENT_HARDWARE_STATE.md). `GS-FAKE-001` v0.1 covered navigate/stop/return-home; Fake Rover v0.2 survey dilimi PR #10 (`c998a41`) ile `develop`a birleşti. Backend v0.1 ve frontend v0.2 mevcut olsa da tam survey/Gazebo/Physical parity tamamlanmış değildir.

## Dependency/lock policy

- Each runnable Python application keeps `pyproject.toml` and its committed `uv.lock` together. The existing Fake Rover lock belongs in `ros2_ws/src/rover_mock/standalone/`. When the FastAPI backend is implemented, it gets its own `ground_station/backend/pyproject.toml` and `ground_station/backend/uv.lock`; there is no root or shared Fake Rover/backend Python lock.
- Use Python 3.10 for the current application environment. Check the lock with `uv lock --check` and install/test with `uv sync --locked` or `uv run --locked ...` from that application's directory. Never edit a lock by hand; update it together with dependency changes.
- Do not commit `.venv/`, `.env`, broker credentials, API tokens or machine-local files. Frontend package manager and its lockfile are selected in the frontend implementation task, then kept with that application.

Read [Ground Station API](../docs/07_ground_station/GROUND_STATION_API.md), [Fake Rover architecture](../docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md), [role onboarding](../docs/01_team/ONBOARDING_ZEYNEP.md) and [contract usage](../workspaces/ground_station/CONTRACT_USAGE.md) before implementation.
