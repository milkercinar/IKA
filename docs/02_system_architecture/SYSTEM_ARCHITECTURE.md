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
Encoders ────┼─> local EKF -> 2D SLAM Toolbox -> Nav2 -> mux/smoother/collision monitor -> vehicle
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

Navigation goals go through Nav2. Both Nav2 controller and recovery/behavior commands publish only to `/cmd_vel_nav`; authorized local teleop publishes only to `/cmd_vel_teleop`. `twist_mux`, Velocity Smoother and Collision Monitor form the only route to final `/cmd_vel`, whose only publisher is Collision Monitor. The project custom Humble launch enforces the remaps; upstream `nav2_bringup/navigation_launch.py` is not a compliant direct entry point. Vehicle watchdog owns the selected-hardware adapter boundary. Physical E-stop remains independent of ROS. Ground Station and optional agents issue high-level actions only. No LLM/VLM directly writes motor commands or bypasses E-stop/safety/Nav2.

## Localization Modes

- `mapping` / `slam_localization`: SLAM Toolbox exclusively publishes `map -> odom`; local `robot_localization` EKF publishes `odom -> base_link`.
- future `outdoor_gnss_global`: global `robot_localization` filter may publish `map -> odom`, while SLAM Toolbox TF output is disabled.
- Exactly one publisher per TF edge is a launch acceptance condition.

Core Nav2 map is 2D `/mapping/map`; raw 4D/3D LiDAR remains `/sensors/lidar/points`, with canonical `/sensors/lidar/scan` derived/native input for SLAM Toolbox. Optional 3D mapping does not block core navigation.

## Environments

| Environment | Changes | Must remain stable |
| --- | --- | --- |
| Fake | simulator logic | Gateway topics/schema/semantics |
| Gazebo | plugins/bridge | ROS topics, frames, Gateway contract |
| Physical | device drivers | upper ROS and Gateway contracts |

## Physical-to-Digital Lifecycle

No physical hardware is currently selected or available. Exact hardware requirements/candidates are reviewed into a BOM revision; Oğuzhan hands the selected component package to Mechanical Lead Ahmet Bağcı. Ahmet's team, including Sümeyye, owns canonical CAD/fabrication/as-built geometry. Rover Core imports reviewed exports into Xacro/URDF and separately implements Gazebo behavior. Mechanical production and simulation/software proceed in parallel after BOM freeze and reunite through revisioned acceptance; a CAD-looking component is not considered behaviorally simulated without its plugin/adapter/model and evidence source.

## Current Sensors

One 4D/3D LiDAR, IMU, GNSS/RTK, wheel/track odometry and one front RGB camera. No active surround/360/top-camera architecture.

## Advanced Extension

After core acceptance only: calibrate front RGB camera to LiDAR, synchronize, project visible points and publish a colorized cloud. Unseen points may remain uncolored. This is not a core success criterion.

## Future Vision

Drone Dock and autonomous drone may be studied in a later period. Beach cleaner, robot arm and mine detector are not current SDP architecture.
