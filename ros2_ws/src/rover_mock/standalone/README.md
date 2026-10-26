# Standalone Fake Rover

This is the platform-neutral Gateway-boundary emulator used by Ground Station development. Zeynep's `GS-FAKE-001` v0.1 implements only navigate/stop/return-home plus five outward MQTT streams. The canonical area-survey/anomaly/route paths remain a separate incomplete milestone; this is not full Fake/Gazebo/Physical parity.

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

Acceptance behavior is in `docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md`; exact wire paths are in `compatibility/mqtt_contract.yaml`. Retained/stale/reconnect, survey/anomaly/route, backend/UI and Gazebo-switch tests remain open. No physical rover endpoint is accepted.
