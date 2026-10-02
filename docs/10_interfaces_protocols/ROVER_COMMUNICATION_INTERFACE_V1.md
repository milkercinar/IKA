# Rover Communication Interface v1

Status: **Canonical single source of truth — frozen unless ADR changes it.**  
Schema version: `1.0.0`

This document governs Fake Rover, Gazebo Rover and Physical Rover.

## General Rules

- ROS 2 is internal. MQTT/API/WebSocket is the remote boundary.
- Prefer standard messages: `sensor_msgs`, `geometry_msgs`, `nav_msgs`, `vision_msgs`, `std_msgs`.
- Custom messages require a demonstrated need and ADR.
- Topics carry streams, services carry short request/response, actions carry long-running goals.
- Navigation uses Nav2 actions instead of a custom goal topic.
- Every timestamp is UTC ISO-8601 externally and ROS time internally.
- Local map and global WGS84 coordinates are explicit and never silently mixed.
- Video is WebRTC/RTSP, not MQTT.

## ROS 2 Topics

| Topic | Suggested type | Producer -> consumer | Notes |
| --- | --- | --- | --- |
| `/sensors/lidar/points` | `sensor_msgs/msg/PointCloud2` | LiDAR adapter -> mapping/navigation | frame `lidar_link` |
| `/sensors/imu/data` | `sensor_msgs/msg/Imu` | IMU -> localization | frame `imu_link` |
| `/sensors/gnss/fix` | `sensor_msgs/msg/NavSatFix` | GNSS -> localization | frame `gnss_link` |
| `/sensors/odometry/wheel` | `nav_msgs/msg/Odometry` | encoder adapter -> localization | covariance required when known |
| `/sensors/camera/front/image_raw` | `sensor_msgs/msg/Image` | camera -> perception | front camera only |
| `/sensors/camera/front/camera_info` | `sensor_msgs/msg/CameraInfo` | camera -> perception | calibrated values, no guesses |
| `/localization/pose` | `geometry_msgs/msg/PoseWithCovarianceStamped` | estimator -> consumers | frame `map` |
| `/localization/odometry` | `nav_msgs/msg/Odometry` | estimator -> Nav2 | `odom` -> `base_link` |
| `/mapping/map` | `nav_msgs/msg/OccupancyGrid` | 2D SLAM -> Nav2/Gateway | active if 2D stack selected |
| `/mapping/points` | `sensor_msgs/msg/PointCloud2` | 3D mapping -> storage/view | active if 3D stack selected |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Nav2 -> vehicle safety | only authorized control path; stamped variant is not v1 |
| `/navigation/status` | `action_msgs/msg/GoalStatusArray` | navigation status adapter -> Gateway | derived from Nav2 action lifecycle; not a command topic |
| `/vehicle/status` | `diagnostic_msgs/msg/DiagnosticArray` | vehicle -> Gateway | custom replacement is not v1 |
| `/vehicle/battery` | `sensor_msgs/msg/BatteryState` | power adapter -> Gateway | TBD until BMS known |
| `/perception/detections` | `vision_msgs/msg/Detection2DArray` | perception -> Gateway | front-camera detections |
| `/perception/scene_report` | custom, optional | advanced intelligence -> Gateway | add only by ADR |
| `/perception/lidar/colorized_points` | `sensor_msgs/msg/PointCloud2` | optional fusion -> view | advanced, not core |

The selected SLAM stack decides whether one or both mapping outputs exist. Absence is capability metadata, not silent repurposing.

## Services and Actions

Services (exact package names may remain stack-dependent): save map, clear/reset recoverable fault, request capability/health snapshot.

Actions:

- Nav2 `NavigateToPose` for `navigate_to`.
- Nav2 waypoint action if multi-waypoint is approved.
- Future `explore_area` requires ADR.
- High-level agent actions: `navigate_to`, `inspect`, `stop`, `return_home`, `capture_image`, `generate_report`. These map to validated APIs/actions, never motors.

## MQTT Namespace

Production logical rover ID starts with `01`; development profiles may substitute their documented IDs.

```text
rover/01/telemetry/pose
rover/01/telemetry/status
rover/01/telemetry/battery
rover/01/perception/detections
rover/01/mission/status
rover/01/command/navigate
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

`stop` cancels the active navigation action and requests the defined safe stop path. It is not a replacement for physical E-stop.

## Parity Acceptance

A consumer that switches `ROVER_MODE=fake|gazebo|real` must not need topic/schema renames. Environment-specific adapters may differ. Contract tests must validate examples and negative coordinate-system cases.

## Change Procedure

Open ADR; state compatibility impact; update this file, `ROS2_INTERFACE_CONTRACT.md`, `TF_FRAME_CONVENTION.md`, `MESSAGE_SCHEMAS.md`, `compatibility/*`, examples, mock and integration tests; bump schema for breaking change.
