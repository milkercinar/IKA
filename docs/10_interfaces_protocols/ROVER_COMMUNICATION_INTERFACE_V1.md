# Rover Communication Interface v1

Status: **Canonical single source of truth — frozen unless ADR changes it.**

ROS contract version: `1.6.0` (1.6.0, 2026-12-06: R17 hemisphere cameras `left`/`right`)

MQTT registry version: `1.2.0`; individual JSON payload schema version: `1.0.0`

This document governs Fake Rover, Gazebo Rover and Physical Rover.

2026-11-04 TURAN ürün yönü bu frozen sürümü değiştirmez. [Ürün mimarisi](../00_overview/TURAN_PRODUCT_ARCHITECTURE.md), [sensör/GNSS](../03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md), [modül standardı](../09_modules/module_standard.md) ve [TURAN Ground](../07_ground_station/TURAN_GROUND_REQUIREMENTS.md) içinde çoklu kamera/panorama, modül ID/health, çift-antenden heading, pause/resume/no-go ve parça parça 3B map transferi **hedef gereksinim** olarak bulunur. Bunların bu belgede topic/API/schema karşılığı henüz yoktur; mevcut istemci bunları kullanamaz. Yeni interface ancak ADR, compatibility registry, schema/example, Fake/Gazebo/Physical parity ve testler birlikte güncellendiğinde yürürlük kazanır.

## General Rules

- ROS 2 is internal. MQTT/API/WebSocket is the remote boundary.
- Prefer standard messages: `sensor_msgs`, `geometry_msgs`, `nav_msgs`, `vision_msgs`, `std_msgs`.
- Custom messages require a demonstrated need and ADR.
- Topics carry streams, services carry short request/response, actions carry long-running goals.
- Navigation uses Nav2 actions instead of a custom goal topic.
- Every timestamp is UTC ISO-8601 externally and ROS time internally.
- Local map and global WGS84 coordinates are explicit and never silently mixed.
- Video is WebRTC/RTSP, not MQTT.
- ROS topic names in this contract are global absolute names. The canonical launch does not support an additional ROS namespace; developer isolation uses registered `ROS_DOMAIN_ID` and `GZ_PARTITION` profiles.

## ROS 2 Topics

| Topic | Suggested type | Producer -> consumer | Notes |
| --- | --- | --- | --- |
| `/sensors/lidar/points` | `sensor_msgs/msg/PointCloud2` | LiDAR adapter -> mapping/navigation | frame `lidar_link` |
| `/sensors/lidar/scan` | `sensor_msgs/msg/LaserScan` | `pointcloud_to_laserscan` level projection -> Collision Monitor, `rover_vehicle` freshness | frame `base_link` (1.4.0); level obstacle slice of the own-body-filtered cloud (private `/lidar_self_filter/points`, ADR 2026-11-07 R7), not the SLAM input; stamp is the LiDAR stamp; unobserved directions are +inf, never free |
| `/sensors/ground_detector/reading` | `rover_interfaces/msg/GroundDetectorReading` | Fake/Gazebo/physical adapter -> anomaly pipeline | frame `ground_detector_link`; normalized, vendor-neutral; no confirmed-mine semantics |
| `/sensors/ground_detector/status` | `diagnostic_msgs/msg/DiagnosticArray` | detector adapter -> autonomy/Gateway | health/self-test; exact hardware fields remain private adapter detail |
| `/sensors/imu/data` | `sensor_msgs/msg/Imu` | IMU -> localization | frame `imu_link` |
| `/sensors/gnss/fix` | `sensor_msgs/msg/NavSatFix` | GNSS -> localization | frame `gnss_link` |
| `/sensors/odometry/wheel` | `nav_msgs/msg/Odometry` | encoder adapter -> localization | `odom`/`base_link`; input only, no competing TF |
| `/sensors/camera/front/image_raw` | `sensor_msgs/msg/Image` | camera -> perception | front camera only |
| `/sensors/camera/front/camera_info` | `sensor_msgs/msg/CameraInfo` | camera -> perception | calibrated values, no guesses |
| `/sensors/camera/left/image_raw`, `/sensors/camera/right/image_raw` | `sensor_msgs/msg/Image` | R17 hemisphere camera driver -> `rover_colorization` | 1.6.0; frames `camera_{left,right}_optical_frame`; stamp = exposure time; physical driver only, Gazebo keeps private `/sim/r17/cam/*` |
| `/sensors/camera/left/camera_info`, `/sensors/camera/right/camera_info` | `sensor_msgs/msg/CameraInfo` | R17 hemisphere camera driver -> `rover_colorization` | 1.6.0; `distortion_model` `equidistant`, coefficients from the calibration file, no guesses |
| `/localization/pose` | `geometry_msgs/msg/PoseWithCovarianceStamped` | `lio_map_bridge` (GLIM) -> consumers/Gateway | frame `map`; base_link pose with GLIM covariance |
| `/localization/odometry` | `nav_msgs/msg/Odometry` | local EKF -> Nav2 | `odom`/`base_link`; local EKF owns TF |
| `/mapping/map` | `nav_msgs/msg/OccupancyGrid` | `map_projection` -> Nav2/Gateway | core 2D navigation map in `map`: 100 obstacle (0.15-1.2 m above local ground, sim placeholders), 0 ground seen, -1 not observed (incl. under canopy); navigation occupancy only, never a survey/safety statement |
| `/mapping/points` | `sensor_msgs/msg/PointCloud2` | `map_projection` -> storage/view | live core 3D voxel map in `map` (0.2 m × 0.1 m voxels returned in ≥ 2 scans, ground included), ~1 Hz; GLIM's loop-closure-corrected map stays private on `/glim_ros/map` |
| `/mapping/traversability` | `nav_msgs/msg/OccupancyGrid` | `map_projection` -> Nav2/Gateway | 2.5D cost 0-99 from local ground slope and repeated sub-obstacle steps, 100 obstacle/lethal slope, -1 unknown; vehicle limits are simulation placeholders; not survey evidence |
| `/mapping/survey_state` | `rover_interfaces/msg/SurveyGrid` | coverage evaluator -> planner/Gateway | evidence state; `scanned_no_indication` is not safe/cleared |
| `/mapping/hazard_zones` | `rover_interfaces/msg/HazardZoneArray` | anomaly policy -> Nav2/Gateway | uncertainty-aware keep-out/exclusion zones |
| `/cmd_vel_nav` | `geometry_msgs/msg/Twist` | Nav2 `controller_server` + `behavior_server` -> selector | autonomous candidate command; recovery behaviors use the same protected route |
| `/cmd_vel_teleop` | `geometry_msgs/msg/Twist` | authorized local teleop -> selector | manual candidate command; not E-stop |
| `/cmd_vel_selected` | `geometry_msgs/msg/Twist` | `twist_mux` -> velocity smoother | exactly one selected source |
| `/cmd_vel_smoothed` | `geometry_msgs/msg/Twist` | Nav2 Velocity Smoother -> Collision Monitor | limited/smoothed candidate |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Nav2 Collision Monitor -> `rover_vehicle` | final software-safe command; only Collision Monitor publishes |
| `/navigation/status` | `action_msgs/msg/GoalStatusArray` | navigation status adapter -> Gateway | derived from Nav2 action lifecycle; not a command topic |
| `/navigation/survey_route` | `nav_msgs/msg/Path` | coverage/hazard-aware planner -> Gateway | candidate route, not safety certification |
| `/mission/survey_status` | `rover_interfaces/msg/SurveyStatus` | survey orchestrator -> Gateway | areas, phase, progress, anomaly count and completion code |
| `/vehicle/status` | `diagnostic_msgs/msg/DiagnosticArray` | vehicle -> Gateway | custom replacement is not v1 |
| `/vehicle/battery` | `sensor_msgs/msg/BatteryState` | power adapter -> Gateway | TBD until BMS known |
| `/perception/detections` | `vision_msgs/msg/Detection2DArray` | perception -> Gateway | front-camera detections |
| `/perception/ground_anomalies` | `rover_interfaces/msg/GroundAnomalyArray` | evidence clustering -> autonomy/Gateway | `map`-localized suspected indications, not confirmed mines |
| `/perception/scene_report` | custom, optional | advanced intelligence -> Gateway | add only by ADR |
| `/perception/lidar/colorized_points` | `sensor_msgs/msg/PointCloud2` | front-camera/LiDAR fusion -> 3D view/storage | frame `map`; core minimum; visible points colorized, out-of-FOV points may remain uncolored |

Core mapping publishes 3D `/mapping/points` plus front-camera `/perception/lidar/colorized_points`. Since ROS 1.4.0 the 3D mapper is GLIM LiDAR-inertial mapping (ADR 2026-11-04); `/mapping/map` and `/mapping/traversability` are projections of its 3D map. `/glim_ros/*` is a private implementation namespace consumed only by `lio_map_bridge`; the live `/mapping/points` and the 2D/2.5D grids come from `map_projection`. Non-MQTT 3D Ground Station transport is TBD, but absence of the 3D/colorized minimum fails final core acceptance. Extra cameras do not exist in the contract until ADR.

Survey states are exactly `unknown`, `scanned_no_indication`, `suspected_hazard`, `degraded_scan`, `authority_confirmed_clear`, `authority_confirmed_hazard`. Rover software may assign only the first four. No-indication or rover traversal never implies safe/cleared/mine-free ground.

Control chain is frozen as `Nav2 controller/behaviors + teleop -> twist_mux -> Velocity Smoother -> Collision Monitor -> /cmd_vel -> rover_vehicle`. Humble's upstream `nav2_bringup/navigation_launch.py` must not be included directly because its default behavior and smoother remaps do not enforce this authority model. The canonical project launch is `rover_navigation/launch/safe_navigation.launch.py`. Runtime acceptance requires exactly one publisher on final `/cmd_vel`, named `collision_monitor`.

Humble Collision Monitor treats stale observation data as invalid and ignores that source; this may leave an empty obstacle set and pass the requested command. Therefore it is an obstacle-filter layer, not the fail-safe sensor-loss owner. Before any physical nonzero actuation, `rover_vehicle` must independently reject/stop on stale final command or stale `/sensors/lidar/scan`. Exact timeouts and driver behavior remain TBD until hardware/electrical review and controlled tests. The physical E-stop remains independent of ROS.

## Services and Actions

Services (exact package names may remain stack-dependent): save map, clear/reset recoverable fault, request capability/health snapshot.

Actions:

- Nav2 `NavigateToPose` for `navigate_to`.
- `rover_interfaces/action/SurveyArea` for a long-running local-`map` polygon survey. WGS84 survey polygons are disabled until georeference policy is accepted.
- Nav2 waypoint action if multi-waypoint is approved.
- Future generic `explore_area` remains separate and requires ADR.
- High-level agent actions: `navigate_to`, `inspect`, `stop`, `return_home`, `capture_image`, `generate_report`. These map to validated APIs/actions, never motors.

## MQTT Namespace

Production logical rover ID starts with `01`; development profiles may substitute their documented IDs.

```text
rover/01/telemetry/pose
rover/01/telemetry/status
rover/01/telemetry/battery
rover/01/perception/detections
rover/01/perception/ground_anomalies
rover/01/mission/status
rover/01/mission/survey_status
rover/01/navigation/survey_route
rover/01/command/navigate
rover/01/command/survey_area
rover/01/command/stop
rover/01/command/return_home
```

Exact MQTT QoS, retain, stale-state and schema mappings are frozen in `compatibility/mqtt_contract.yaml`. Commands use QoS 1 and are never retained. Retained state is accepted only after timestamp freshness validation. Broker authentication/TLS deployment is TBD and must be configured, not hardcoded. `compatibility/qos_profiles.yaml` applies only to ROS 2 DDS QoS.

## Common Envelope

```json
{
  "schema_version": "1.0.0",
  "message_id": "uuid",
  "rover_id": "01",
  "timestamp": "2026-10-02T12:00:00Z",
  "data": {}
}
```

Unknown required values are rejected; they are not synthesized.

The MQTT registry version is `1.1.0` because additive survey topics were registered. The message-level `schema_version` remains `1.0.0`; consumers select the schema by MQTT topic and reject unsupported payload versions. Existing v1 payload shapes were not silently changed.

## Navigate — Local Map Example

Topic: `rover/01/command/navigate`

```json
{
  "schema_version": "1.0.0",
  "message_id": "4d1d32d2-c0c2-4e41-8c5d-9ab243699abc",
  "rover_id": "01",
  "timestamp": "2026-10-02T12:00:00Z",
  "data": {
    "mission_id": "mission-001",
    "coordinate_system": "local_map",
    "frame_id": "map",
    "target": {"x_m": 12.5, "y_m": -3.0, "yaw_rad": 1.57}
  }
}
```

For global targets use `coordinate_system: "wgs84"` and `latitude_deg`, `longitude_deg`, optional `altitude_m`; never place lat/lon in x/y.

## Mission Flow

```text
UI target -> backend validates/versioned JSON -> MQTT navigate
-> Rover Gateway validates/deduplicates -> Nav2 action
-> status/result -> Gateway -> MQTT mission/status
-> backend -> WebSocket -> UI
```

Survey flow:

```text
UI local-map polygon -> backend validates command/survey_area
-> Gateway -> SurveyArea action -> coverage + 3D map + anomaly keep-out/replan
-> ground_anomalies + survey_status + survey_route -> backend/WebSocket/UI
```

An indication does not require per-event operator approval: the rover records it, updates an uncertainty-aware keep-out and continues reachable coverage. If no permitted route remains, it reports unreachable/partial; it never forces a crossing. No audible alarm is required, but software event/status/audit output is mandatory.

`stop` cancels the active navigation action and requests the defined safe stop path. It is not a replacement for physical E-stop.

Gateway pose policy for v1: local `coordinate_system=local_map`, `frame_id=map` is the required continuous pose whenever localization is active. WGS84 payloads are optional and disabled until the GNSS/RTK path and quality policy are accepted; when later enabled they remain explicitly labeled and never replace/mix with local state silently.

## Parity Acceptance

A consumer that switches `ROVER_MODE=fake|gazebo|real` must not need topic/schema renames. Environment-specific adapters may differ. Contract tests must validate examples and negative coordinate-system cases.

## Change Procedure

Open ADR; state compatibility impact; update this file, `ROS2_INTERFACE_CONTRACT.md`, `TF_FRAME_CONVENTION.md`, `MESSAGE_SCHEMAS.md`, `compatibility/*`, examples, mock and integration tests. Version ROS contracts and MQTT payload schemas independently. Bump MQTT schema only when its payload contract changes; breaking changes require an appropriate major-version decision.
