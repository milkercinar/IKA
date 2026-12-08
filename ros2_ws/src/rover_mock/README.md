# rover_mock

The Fake Rover provider must implement MQTT registry 1.2.0, including deterministic `command/survey_area` scenarios and schema-valid `mission/survey_status`, `perception/ground_anomalies`, `navigation/survey_route` and (since 1.2.0) a made-up live 3D map on `mapping/cloud` (`standalone/src/rover_mock_gateway/live_map.py`, same packing and limits as the Gazebo Gateway; `--no-live-map` turns it off). It emulates the Gateway boundary, not ROS or detector physics. No-indication output is never called safe/cleared.

Fake Rover is a Gateway-boundary emulator for Ground Station development. It is not a second protocol.

The executable emulator must remain plain Python/platform-neutral and runnable on macOS without sourcing ROS. This directory stays in the common workspace only as the named `rover_mock` skeleton and contract fixture location; its `package.xml` has no ROS client runtime dependency. Do not add `rclcpp`/`rclpy` to the Ground Station Fake Rover. ROS-side sensor simulation belongs to `rover_simulation` and the Gazebo Gateway path.

Implement against:

- `compatibility/mqtt_contract.yaml` for topic/QoS/retain/schema mapping.
- `interfaces/schemas/` and `interfaces/examples/` for payload validation.
- `docs/07_ground_station/FAKE_ROVER_ARCHITECTURE.md` for state, dedupe, stale and provider-switch behavior.

It runs as a separate MQTT client, consumes navigate/stop/return-home commands and publishes pose/status/battery/detections/mission status. `ROVER_ID` and `ROVER_MODE=fake` come from config. UI/backend code must be identical when this process is replaced by the Gazebo or physical Rover Gateway.

Place the future standalone implementation under `standalone/`; it must validate the shared JSON Schemas and use MQTT directly. Status: package/standalone skeleton; implementation pending.
