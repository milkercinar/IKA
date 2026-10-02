# Standalone Fake Rover

This directory is reserved for the platform-neutral Gateway-boundary emulator used by Ground Station development.

## Runtime boundary

- Runs natively on macOS/Linux or in a generic Python container.
- Does **not** import `rclpy`, `rclcpp` or ROS message packages.
- Uses MQTT directly and reads the exact registry in `compatibility/mqtt_contract.yaml`.
- Validates payloads against `interfaces/schemas/` and reuses `interfaces/examples/` in tests.
- Reads `ROVER_ID`, `ROVER_MODE=fake`, broker address and credentials from the local untracked `.env`; no identity or secret is hardcoded.

## Required future layout

```text
standalone/
├── pyproject.toml                 # dependencies and rover-mock entry point
├── src/rover_mock_gateway/        # transport, state machine and scenario providers
└── tests/                         # schema, duplicate, retained, stale and reconnect cases
```

Do not create implementation files until a Ground Station task owns them. Acceptance behavior is frozen in `docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md`.
