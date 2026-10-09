# Rover Communication Interface v1

Status: **Canonical single source of truth — frozen unless ADR changes it.**

ROS contract version: `1.1.1`

MQTT payload schema version: `1.0.0`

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
- ROS topic names in this contract are global absolute names. The canonical launch does not support an additional ROS namespace; developer isolation uses registered `ROS_DOMAIN_ID` and `GZ_PARTITION` profiles.

## ROS 2 Topics

| Topic | Suggested type | Producer -> consumer | Notes |
| --- | --- | --- | --- |
| `/sensors/lidar/points` | `sensor_msgs/msg/PointCloud2` | LiDAR adapter -> mapping/navigation | frame `lidar_link` |
| `/sensors/lidar/scan` | `sensor_msgs/msg/LaserScan` | configured cloud projection/native driver -> SLAM Toolbox | frame `lidar_link`; core 2D SLAM input |
| `/sensors/imu/data` | `sensor_msgs/msg/Imu` | IMU -> localization | frame `imu_link` |
| `/sensors/gnss/fix` | `sensor_msgs/msg/NavSatFix` | GNSS -> localization | frame `gnss_link` |
| `/sensors/odometry/wheel` | `nav_msgs/msg/Odometry` | encoder adapter -> localization | `odom`/`base_link`; input only, no competing TF |
| `/sensors/camera/front/image_raw` | `sensor_msgs/msg/Image` | camera -> perception | front camera only |
| `/sensors/camera/front/camera_info` | `sensor_msgs/msg/CameraInfo` | camera -> perception | calibrated values, no guesses |
| `/localization/pose` | `geometry_msgs/msg/PoseWithCovarianceStamped` | estimator -> consumers | frame `map` |
| `/localization/odometry` | `nav_msgs/msg/Odometry` | local EKF -> Nav2 | `odom`/`base_link`; local EKF owns TF |
| `/mapping/map` | `nav_msgs/msg/OccupancyGrid` | SLAM Toolbox -> Nav2/Gateway | core 2D navigation map |
| `/mapping/points` | `sensor_msgs/msg/PointCloud2` | optional 3D mapper -> storage/view | optional, not Nav2 core success criterion |
| `/cmd_vel_nav` | `geometry_msgs/msg/Twist` | Nav2 `controller_server` + `behavior_server` -> selector | autonomous candidate command; recovery behaviors use the same protected route |
| `/cmd_vel_teleop` | `geometry_msgs/msg/Twist` | authorized local teleop -> selector | manual candidate command; not E-stop |
| `/cmd_vel_selected` | `geometry_msgs/msg/Twist` | `twist_mux` -> velocity smoother | exactly one selected source |
| `/cmd_vel_smoothed` | `geometry_msgs/msg/Twist` | Nav2 Velocity Smoother -> Collision Monitor | limited/smoothed candidate |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Nav2 Collision Monitor -> `rover_vehicle` | final software-safe command; only Collision Monitor publishes |
| `/navigation/status` | `action_msgs/msg/GoalStatusArray` | navigation status adapter -> Gateway | derived from Nav2 action lifecycle; not a command topic |
| `/vehicle/status` | `diagnostic_msgs/msg/DiagnosticArray` | vehicle -> Gateway | custom replacement is not v1 |
| `/vehicle/battery` | `sensor_msgs/msg/BatteryState` | power adapter -> Gateway | TBD until BMS known |
| `/perception/detections` | `vision_msgs/msg/Detection2DArray` | perception -> Gateway | front-camera detections |
| `/perception/scene_report` | custom, optional | advanced intelligence -> Gateway | add only by ADR |
| `/perception/lidar/colorized_points` | `sensor_msgs/msg/PointCloud2` | optional fusion -> view | advanced, not core |

SLAM Toolbox 2D `/mapping/map` is the core navigation baseline. Optional 3D mapping may additionally publish `/mapping/points`; absence is capability metadata and never repurposes the 2D topic.

Control chain is frozen as `Nav2 controller/behaviors + teleop -> twist_mux -> Velocity Smoother -> Collision Monitor -> /cmd_vel -> rover_vehicle`. Humble's upstream `nav2_bringup/navigation_launch.py` must not be included directly because its default behavior and smoother remaps do not enforce this authority model. The canonical project launch is `rover_navigation/launch/safe_navigation.launch.py`. Runtime acceptance requires exactly one publisher on final `/cmd_vel`, named `collision_monitor`.

Humble Collision Monitor treats stale observation data as invalid and ignores that source; this may leave an empty obstacle set and pass the requested command. Therefore it is an obstacle-filter layer, not the fail-safe sensor-loss owner. Before any physical nonzero actuation, `rover_vehicle` must independently reject/stop on stale final command or stale `/sensors/lidar/scan`. Exact timeouts and driver behavior remain TBD until hardware/electrical review and controlled tests. The physical E-stop remains independent of ROS.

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

Gateway pose policy for v1: local `coordinate_system=local_map`, `frame_id=map` is the required continuous pose whenever localization is active. WGS84 payloads are optional and disabled until the GNSS/RTK path and quality policy are accepted; when later enabled they remain explicitly labeled and never replace/mix with local state silently.

## Parity Acceptance

A consumer that switches `ROVER_MODE=fake|gazebo|real` must not need topic/schema renames. Environment-specific adapters may differ. Contract tests must validate examples and negative coordinate-system cases.

## Change Procedure

Open ADR; state compatibility impact; update this file, `ROS2_INTERFACE_CONTRACT.md`, `TF_FRAME_CONVENTION.md`, `MESSAGE_SCHEMAS.md`, `compatibility/*`, examples, mock and integration tests. Version ROS contracts and MQTT payload schemas independently. Bump MQTT schema only when its payload contract changes; breaking changes require an appropriate major-version decision.
