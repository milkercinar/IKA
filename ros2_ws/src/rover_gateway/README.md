# rover_gateway

Contract 1.2/registry 1.1 adds `SurveyArea` translation and bounded survey status/anomaly/route messages. The Gateway validates/deduplicates MQTT, calls the internal action and bridges only bounded state/events. Raw detector packets, 3D point clouds and video do not travel over MQTT. Vendor detector protocol stays inside the rover adapter.

ROS 2 to MQTT/API boundary; remote clients never require raw DDS.

Status: **telemetry slice implemented** (2026-11-08, ADR "Gateway Telemetri Dilimi"); mission/command bridging (navigate/stop/return_home/survey) is not implemented and nothing is subscribed on `command/*`. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

## Telemetry slice (`telemetry_gateway`, `launch/telemetry.launch.py`)

| ROS 2 in | MQTT out (`compatibility/mqtt_contract.yaml`) | Rate |
| --- | --- | --- |
| `/localization/pose` (`map`) + `/localization/odometry` speed | `rover/{id}/telemetry/pose`, `local_map` | 2 Hz, only while the pose is fresh (3 s) |
| `/vehicle/status` (+ input freshness, battery) | `rover/{id}/telemetry/status` (retained) | on change, else every 2 s |
| `/vehicle/battery` | `rover/{id}/telemetry/battery` (retained) | 10 s |

`operating_state`: `idle` (command watchdog stopped), `manual` (moving; no autonomy executor exists yet), `stopped` + `LIDAR_STALE` (R7 interlock), `fault` (`VEHICLE_ERROR`, `VEHICLE_STATUS_STALE` after 5 s). `LOCALIZATION_STALE` and `LOW_BATTERY` (< 20 %) raise `warning`. Every payload is validated against `interfaces/schemas/` (installed under `share/rover_gateway/contract`) before publishing. Environment: `ROVER_ID`, `ROVER_MODE` (`gazebo`|`real`; `fake` belongs to the Fake Rover), `MQTT_HOST`, `MQTT_PORT`, `MQTT_USERNAME`/`MQTT_PASSWORD`. Freshness is wall time, so a live simulation and `ros2 bag play` behave the same. One Gateway per `ROVER_ID`: a second one takes over the broker session. Usage, recording and replay: [SIM_TELEMETRY_DEMO.md](../../../docs/07_ground_station/SIM_TELEMETRY_DEMO.md). Tests: `test/test_telemetry.py`.

Frozen v1 implementation baseline is Python 3.10 with `rclpy`, `paho-mqtt` and executable JSON Schema validation. The Gateway carries bounded mission/state/detection messages only; raw LiDAR and video do not cross MQTT. Only the telemetry slice exists so far.

Pose policy: continuously publish validated `local_map` pose while localization is active. WGS84 output remains disabled until GNSS/RTK model, quality and georeference policy are accepted; enabling it later must preserve explicit `coordinate_system` separation.
