# rover_gateway

Contract 1.2/registry 1.1 adds `SurveyArea` translation and bounded survey status/anomaly/route messages. The Gateway validates/deduplicates MQTT, calls the internal action and bridges only bounded state/events. Raw detector packets, 3D point clouds and video do not travel over MQTT. Vendor detector protocol stays inside the rover adapter.

ROS 2 to MQTT/API boundary; remote clients never require raw DDS.

Status: **telemetry slice** (2026-11-08, ADR "Gateway Telemetri Dilimi") and **command slice** (2026-11-11, ADR "Gateway Komut Dilimi") implemented; `survey_area` drives the `rover_survey` SurveyArea action (ADR "R13 Dilim 1"). Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

## Telemetry slice (`telemetry_gateway`, `launch/telemetry.launch.py`)

| ROS 2 in | MQTT out (`compatibility/mqtt_contract.yaml`) | Rate |
| --- | --- | --- |
| `/localization/pose` (`map`) + `/localization/odometry` speed | `rover/{id}/telemetry/pose`, `local_map` | 2 Hz, only while the pose is fresh (3 s) |
| `/vehicle/status` (+ input freshness, battery) | `rover/{id}/telemetry/status` (retained) | on change, else every 2 s |
| `/vehicle/battery` | `rover/{id}/telemetry/battery` (retained) | 10 s |

`operating_state`: `idle` (command watchdog stopped), `manual` (moving without a Gateway mission), `autonomous` (a Gateway mission owns the Nav2 goal), `stopped` + `LIDAR_STALE` (R7 interlock), `fault` (`VEHICLE_ERROR`, `VEHICLE_STATUS_STALE` after 5 s). `LOCALIZATION_STALE`, `LOW_BATTERY` (< 20 %) `OBSTACLE_AHEAD` (rover_vehicle front gate: forward motion zeroed) and `REVERSE_BLOCKED` / `TURN_BLOCKED` (rover_vehicle map gate) raise `warning`. Every payload is validated against `interfaces/schemas/` (installed under `share/rover_gateway/contract`) before publishing. Environment: `ROVER_ID`, `ROVER_MODE` (`gazebo`|`real`; `fake` belongs to the Fake Rover), `MQTT_HOST`, `MQTT_PORT`, `MQTT_USERNAME`/`MQTT_PASSWORD`. Freshness is wall time, so a live simulation and `ros2 bag play` behave the same. One Gateway per `ROVER_ID`: a second one takes over the broker session. Usage, recording and replay: [SIM_TELEMETRY_DEMO.md](../../../docs/07_ground_station/SIM_TELEMETRY_DEMO.md). Tests: `test/test_telemetry.py`.

## Command slice (same node and MQTT session)

| MQTT in | ROS 2 | `mission/status` (retained) |
| --- | --- | --- |
| `command/navigate` (`local_map`) | `navigate_to_pose` goal in `map` | `accepted → running` (progress from `distance_remaining`) `→ completed / failed NAV2_ABORTED`; a new goal cancels the old mission (`PREEMPTED_BY_NEW_MISSION`) |
| `command/navigate` (`wgs84`) | — | `failed WGS84_NOT_SUPPORTED` (no accepted georeference) |
| `command/stop` | cancel every NavigateToPose and SurveyArea goal (also RViz ones) | active mission `cancelled` |
| `command/return_home` | goal to parameter `home_xy` (`launch ... home_xy:=0,0`) | as navigate; `failed HOME_NOT_CONFIGURED` if unset (home is never invented) |
| `command/survey_area` | `survey_area` (SurveyArea) goal, polygon in `map` | `accepted → running → completed / failed / cancelled`; plus `mission/survey_status` (phase `surveying` → `completed`/`partial`, areas, suspected count, `policy_version`, every 2 s) and `navigation/survey_route` (candidate route). `SURVEY_POLICY_MISMATCH`, `SURVEY_REJECTED`, `SURVEY_NOT_AVAILABLE` (no server, e.g. bag replay), `SURVEY_FAILED` |

Same consumer rules as the Fake Rover: retained commands are never executed, schema and `rover_id` are checked, a `message_id` runs once. Without Nav2 (bag replay) navigate/return_home fail `NAV2_UNAVAILABLE`. The Gateway never publishes a velocity command. Tests: `test/test_commands.py` (fake NavigateToPose server, no broker).

Frozen v1 implementation baseline is Python 3.10 with `rclpy`, `paho-mqtt` and executable JSON Schema validation. The Gateway carries bounded mission/state/detection messages only; raw LiDAR and video do not cross MQTT. The anomaly bridge and hazard keep-out come with R14.

Pose policy: continuously publish validated `local_map` pose while localization is active. WGS84 output remains disabled until GNSS/RTK model, quality and georeference policy are accepted; enabling it later must preserve explicit `coordinate_system` separation.
