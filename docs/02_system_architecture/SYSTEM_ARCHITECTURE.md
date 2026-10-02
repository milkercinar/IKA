# System Architecture — Architecture Freeze v0.1

Status: **Frozen unless an accepted ADR changes it.**

## Mission and Scope

İKA is a Senior Design tracked rover for hazardous/difficult-area exploration, mapping and AI-assisted situational awareness. Physical rover is primary; simulation is the development method and procurement-failure contingency.

BÖRÜ may be used as team branding. It is not a technical subsystem or mandatory school-document name.

## Boundaries

```text
4D/3D LiDAR ─┐
IMU ─────────┤
GNSS/RTK ────┤   ROS 2 Humble / CycloneDDS
Encoders ────┼─> localization -> mapping -> Nav2 -> vehicle safety/control
Front RGB ───┘           └-> perception
                                  |
                         Rover Gateway
                      MQTT + API/WebSocket
                                  |
                         Ground Station
```

Video follows WebRTC/RTSP separately and never travels in MQTT payloads.

## Components

- `rover_description`: the single URDF/Xacro robot and TF sensor mount definitions.
- `rover_simulation`: Fortress worlds/plugins/bridges for the same robot.
- `rover_bringup`: role/environment launch and parameter composition.
- `rover_interfaces`: only unavoidable custom interfaces; standards preferred.
- `rover_mock`: Fake Rover implementing outward Gateway contracts.
- `rover_gateway`: ROS 2 <-> MQTT/API boundary.
- `rover_localization`: odometry, IMU, GNSS/RTK fusion.
- `rover_navigation`: SLAM/map integration, Nav2, obstacle avoidance.
- `rover_perception`: front-camera detection/segmentation and later optional fusion.
- `rover_vehicle`: safe `/cmd_vel` adaptation, watchdog and driver boundary.

## Safety and Authority

Navigation goals go through Nav2. Vehicle safety/watchdog owns actuator authority. Ground Station and optional agents issue high-level actions only. No LLM/VLM directly writes motor commands or bypasses E-stop/safety/Nav2.

## Environments

| Environment | Changes | Must remain stable |
| --- | --- | --- |
| Fake | simulator logic | Gateway topics/schema/semantics |
| Gazebo | plugins/bridge | ROS topics, frames, Gateway contract |
| Physical | device drivers | upper ROS and Gateway contracts |

## Current Sensors

One 4D/3D LiDAR, IMU, GNSS/RTK, wheel/track odometry and one front RGB camera. No active surround/360/top-camera architecture.

## Advanced Extension

After core acceptance only: calibrate front RGB camera to LiDAR, synchronize, project visible points and publish a colorized cloud. Unseen points may remain uncolored. This is not a core success criterion.

## Future Vision

Drone Dock and autonomous drone may be studied in a later period. Beach cleaner, robot arm and mine detector are not current SDP architecture.

