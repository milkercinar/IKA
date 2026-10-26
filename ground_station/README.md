# Ground Station — product code layout

Owner: Zeynep Çakır. This directory is the product-code home; `workspaces/ground_station/` is the task/status/history home, not an application package.

```text
ground_station/
├── backend/   FastAPI application, one RoverTransport, MQTT client, persistence and WebSocket
└── frontend/  React/equivalent operator UI, 2D/3D views and mission controls

ros2_ws/src/rover_mock/standalone/  separate Python/MQTT Fake Rover provider
ros2_ws/src/rover_gateway/          ROS-side Gazebo/physical Gateway
```

The backend and frontend folders currently contain architecture notes only: no FastAPI server, UI, database or broker integration has been implemented by creating this layout. Zeynep starts each implementation slice as a separate `feature/ground-station-*` task and records actual tests in her workspace and personal AI worklog.

## One outward contract

```text
Frontend -> Backend HTTP/WebSocket -> one RoverTransport -> MQTT broker
                                                    <- Fake Rover OR Gazebo Gateway OR Physical Gateway
```

The Fake Rover is a distinct broker client, not an in-process backend mock. Changing provider changes process/configuration, not API domain models, UI view models, MQTT topic names or JSON schemas. `compatibility/mqtt_contract.yaml` and `interfaces/schemas/` are the executable wire authority; [Interface v1](../docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md) is the human-readable source. No direct ROS/DDS dependency belongs in the backend or frontend. Video and 3D point clouds do not ride in MQTT payloads.

The physical tank is not a usable Ground Station endpoint yet. Current partial hardware is `reported_present_unverified`; see [current hardware state](../docs/03_hardware/CURRENT_HARDWARE_STATE.md). Zeynep's `GS-FAKE-001` v0.1 covers only navigate/stop/return-home and five outward MQTT streams. Survey/anomaly/route parity, backend, UI and Gazebo switch remain separate acceptance work; do not label them complete.

## Dependency/lock policy

- Each runnable Python application keeps `pyproject.toml` and its committed `uv.lock` together. The existing Fake Rover lock belongs in `ros2_ws/src/rover_mock/standalone/`. When the FastAPI backend is implemented, it gets its own `ground_station/backend/pyproject.toml` and `ground_station/backend/uv.lock`; there is no root or shared Fake Rover/backend Python lock.
- Use Python 3.10 for the current application environment. Check the lock with `uv lock --check` and install/test with `uv sync --locked` or `uv run --locked ...` from that application's directory. Never edit a lock by hand; update it together with dependency changes.
- Do not commit `.venv/`, `.env`, broker credentials, API tokens or machine-local files. Frontend package manager and its lockfile are selected in the frontend implementation task, then kept with that application.

Read [Ground Station API](../docs/07_ground_station/GROUND_STATION_API.md), [Fake Rover architecture](../docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md), [role onboarding](../docs/01_team/ONBOARDING_ZEYNEP.md) and [contract usage](../workspaces/ground_station/CONTRACT_USAGE.md) before implementation.
