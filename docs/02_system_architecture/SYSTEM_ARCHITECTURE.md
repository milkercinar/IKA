# System Architecture — Architecture Freeze v0.1

Status: **Frozen unless an accepted ADR changes it.**

## Mission and Scope

İKA is a Senior Design tracked rover for hazardous/difficult-area exploration, core 3D mapping, mine-aware bounded-area survey and AI-assisted situational awareness. Physical rover is primary; simulation is the development method and procurement-failure contingency.

As of 2026-10-25 the chassis, mounted motors/drivers, battery, Jetson Orin NX 16 GB, FlySky i6 system and ESP32-class parts are owner-reported present but unverified. Major sensors, detector and field network are absent; exact ratings/interfaces remain TBD. Software is simulation-primary and the physical platform is in pre-integration. The boxes below are logical interfaces, not evidence that absent hardware has arrived.

BÖRÜ may be used as team branding. It is not a technical subsystem or mandatory school-document name.

## Boundaries

```text
4D/3D LiDAR ─┐
IMU ─────────┤
GNSS/RTK ────┤   ROS 2 Humble / CycloneDDS
Encoders ────┼─> local EKF -> core 3D map + 2D/2.5D Nav products -> coverage/Nav2 -> safe control -> vehicle
Front RGB ───┤           ├-> visual perception
             │           └-> LiDAR projection -> core colorized 3D points
Ground detector ─> normalized reading -> anomaly clustering -> hazard zones/keep-out ────────────┘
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
- `rover_perception`: front-camera detection/segmentation and minimum front-camera LiDAR colorization; semantic/multi-camera fusion remains advanced.
- `rover_vehicle`: safe `/cmd_vel` adaptation, watchdog and driver boundary.

## Safety and Authority

Navigation goals go through Nav2. Both Nav2 controller and recovery/behavior commands publish only to `/cmd_vel_nav`; authorized local teleop publishes only to `/cmd_vel_teleop`. `twist_mux`, Velocity Smoother and Collision Monitor form the only route to final `/cmd_vel`, whose only publisher is Collision Monitor. The project custom Humble launch enforces the remaps; upstream `nav2_bringup/navigation_launch.py` is not a compliant direct entry point. Canonical topics are global absolute and the launch has no ROS namespace mode; per-developer isolation is at ROS domain/Gazebo partition level.

Humble Collision Monitor ignores stale sensor sources and is not credited as a fail-safe sensor-loss stop. `rover_vehicle` owns independent command- and LiDAR-freshness interlocks at the private actuator boundary. Nonzero physical actuation is blocked until these interlocks, selected-hardware limits and the independent physical E-stop are implemented and tested. Ground Station and optional agents issue high-level actions only. No LLM/VLM directly writes motor commands or bypasses E-stop/safety/Nav2.

## Localization Modes

- `mapping` / `slam_localization`: SLAM Toolbox exclusively publishes `map -> odom`; local `robot_localization` EKF publishes `odom -> base_link`.
- future `outdoor_gnss_global`: global `robot_localization` filter may publish `map -> odom`, while SLAM Toolbox TF output is disabled.
- Exactly one publisher per TF edge is a launch acceptance condition.

Core 3D mapping publishes `/mapping/points`; raw 4D/3D LiDAR remains `/sensors/lidar/points`. `/mapping/map`, `/mapping/traversability` and `/sensors/lidar/scan` remain Nav2/incremental 2D/2.5D products. Exact 3D SLAM stack is TBD until LiDAR/compute evidence, but 3D mapping is no longer optional.

Mine-aware survey uses one logical `ground_detector_link`: adapter -> `/sensors/ground_detector/reading` -> clustered `/perception/ground_anomalies` -> `/mapping/hazard_zones` -> Nav2 keep-out/replan. `/mapping/survey_state` records evidence states; no-indication/traversal never means safe or cleared. `SurveyArea` is a long-running action. A valid indication produces a silent software event and autonomous replanning; if no valid path exists the system reports unreachable/partial instead of crossing.

## Environments

| Environment | Changes | Must remain stable |
| --- | --- | --- |
| Fake | simulator logic | Gateway topics/schema/semantics |
| Gazebo | plugins/bridge | ROS topics, frames, Gateway contract |
| Physical | device drivers | upper ROS and Gateway contracts |

## Physical-to-Digital Lifecycle

Oğuzhan first records as-is identity/nameplate/measurement evidence for reported-present items. Nisa Koyak owns the external keyed-control, contactor, coordinated fuse, E-stop, charging/interlock, power/interface and EMI review. Mechanical Lead Ahmet Bağcı owns packaging/CAD/fabrication/as-built geometry with Sümeyye Sultan Çetinkaya and his team: external service panel, rigid LiDAR-camera mast, two GNSS antenna mast positions, separate communication mast/feed-through and detector mount. Absent parts remain parametric/TBD. Rover Core imports reviewed exports into Xacro/URDF and separately implements behavior. Streams reunite through revisioned acceptance; simulation never certifies electrical safety and CAD appearance is not simulated behavior.

## Current Logical Sensors

One 4D/3D LiDAR, IMU, GNSS/RTK, wheel/track odometry, minimum one front RGB camera and one logical ground-detector head. Major sensor hardware is not present. Two onboard GNSS antenna mounting positions do not yet freeze a receiver/heading topology. No active surround/360/top-camera contract; extra camera positions require ADR before frames/topics.

## RGB–LiDAR Core and Advanced Boundary

Core minimum: calibrate the front RGB camera to LiDAR, synchronize, project visible points and publish `/perception/lidar/colorized_points`. Unseen/out-of-FOV points may remain uncolored. Additional/multi-camera coverage and semantic enrichment are advanced and must not silently expand the current contract.

## Future Vision

Drone Dock and autonomous drone may be studied in a later period. Beach cleaner and robot arm are not current SDP architecture. Mine-aware area survey is current core under the indication/suspected-hazard and simulation/inert-test safety boundary.
