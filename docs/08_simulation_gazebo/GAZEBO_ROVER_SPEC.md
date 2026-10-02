# Canonical Gazebo Rover Specification

Status: Architecture Freeze v0.1.

There is one digital twin: the `rover_description` Xacro consumed by `rover_simulation` and physical bringup. No personal rover forks become authoritative.

## Platform

ROS 2 Humble on Jammy, Gazebo Fortress, CycloneDDS and ros_gz bridge. Use `use_sim_time=true`; one `/clock` per ROS domain.

## Required Model

- Tracked base with `base_link`; simplified collision geometry is acceptable.
- One 4D/3D LiDAR -> `lidar_link`.
- IMU -> `imu_link`.
- GNSS -> `gnss_link`.
- Wheel/track odometry/encoders.
- One front RGB camera -> `camera_front_link` and optical frame.
- No surround/360/top camera in current model.

Mass, inertia, track geometry, friction, sensor rates/noise/FOV/resolution and physical sensor transforms are TBD until measured or selected. Simulation assumptions must be labeled as simulation-only parameters.

## Required Outputs

The simulator adapter publishes the same names/types/frames as physical drivers, defined by Interface v1. Ground Station only sees the Gateway contract; changing Fake/Gazebo/Real mode must not rename outward interfaces.

## Minimum Acceptance

Model spawns; TF tree is connected; one clock; each core sensor publishes with valid frame/time; velocity path is watchdog-protected; basic obstacle world supports repeatable navigate-and-report scenario.

## Package Ownership

Description/Xacro is centralized in `rover_description`; worlds/plugins in `rover_simulation`; integrated launches in `rover_bringup`. Experimental personal assets remain outside the canonical package until reviewed.

