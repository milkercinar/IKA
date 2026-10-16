# Canonical Gazebo Rover Specification

Status: Architecture Freeze v0.1.

There is one digital twin: the `rover_description` Xacro consumed by `rover_simulation` and physical bringup. No personal rover forks become authoritative.

There is currently no physical hardware or selected BOM. The one shared rover used now is an L1 **simulation-only integration model** with generic placeholders from the single sandbox registry; it is canonical for software interfaces/tests but not a canonical mechanical/fabrication twin. In the future, after Oğuzhan records exact hardware and Ahmet supplies reviewed CAD, that same shared model is revised toward the mechanical twin. Fidelity levels and hardware correlation follow [DIGITAL_TWIN_FIDELITY_PLAN.md](DIGITAL_TWIN_FIDELITY_PLAN.md).

## Platform

ROS 2 Humble on Jammy, Gazebo Fortress, CycloneDDS and ros_gz bridge. Use `use_sim_time=true`; one `/clock` per ROS domain.

## Required Model

- Tracked base with `base_link` and rigid `left_track`/`right_track` links (stadium-shaped collision). Locomotion uses Gazebo Fortress `TrackedVehicle` + `TrackController` (track surface velocity); no wheeled/skid-steer approximation (ADR 2026-10-09). Generic sandbox dimensions are simulation-only.
- One 4D/3D LiDAR -> `lidar_link`.
- IMU -> `imu_link`.
- GNSS -> `gnss_link`.
- Wheel/track odometry/encoders.
- One front RGB camera -> `camera_front_link` and optical frame.
- One generic simulation-only ground detector -> `ground_detector_link`; exact physical head geometry/count/response TBD.
- No surround/360/top camera in current model.

Mass, inertia, track geometry, friction, sensor rates/noise/FOV/resolution, ground-detector response/swath/height and physical sensor transforms are TBD until selected, supplied by CAD/datasheet and later measured. Simulation assumptions must identify whether their source is placeholder, datasheet, CAD estimate or measurement.

Before the BOM/CAD handoff, all shared L1 envelope assumptions come from `config/simulation/sandbox_dimensions.yaml`. Its current 1.0 m × 0.70 m footprint is explicitly generic and simulation-only. Nav2 configuration may copy the polygon only where the consumer cannot import the common YAML; repository validation must detect drift. No personal Xacro, world or safety config may introduce a second temporary dimension source.

## CAD and Behavior Import

Mechanical owns native CAD/production drawings. Rover Core owns Xacro/URDF conversion, link/frame origins, simplified collision assets and Gazebo behavior. Each selected part maps to a BOM ID, CAD occurrence, Xacro link or non-geometric component record and a plugin/adapter/fault model where applicable. High-detail visual meshes are never assumed to be stable collision meshes.

## Required Outputs

The simulator adapter publishes the same names/types/frames as physical drivers, defined by Interface v1. Ground Station only sees the Gateway contract; changing Fake/Gazebo/Real mode must not rename outward interfaces.

## Minimum Acceptance

Model spawns; TF tree is connected; one clock; each core sensor including normalized synthetic ground-detector reading publishes with valid frame/time; 3D map and survey products are available; the Nav2/teleop command chain passes through selection/smoothing/collision monitoring before canonical `/cmd_vel`; vehicle watchdog is active; basic inert-target world supports repeatable survey-anomaly-replan-report scenario. Acceptance records BOM/CAD/simulation revision and fidelity level.

## Package Ownership

Description/Xacro is centralized in `rover_description`; worlds/plugins in `rover_simulation`; integrated launches in `rover_bringup`. Experimental personal assets remain outside the canonical package until reviewed.
