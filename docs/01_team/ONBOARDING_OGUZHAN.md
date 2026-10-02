# Oğuzhan Elmas — Rover Core Onboarding

Role: captain; Autonomous Robotics + Embedded/Hardware Integration.

## Mandatory Read Order

1. Root `AI_CONTEXT.md`, `AGENTS.md`, `PROJECT_STATUS.md`.
2. `docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`.
3. Canonical uppercase Interface v1, TF convention and ROS 2 interface contract.
4. `compatibility/versions.yaml`, `host_profiles.yaml`, `runtime_profiles.yaml`, `frames.yaml`, `topic_contract.yaml`, `qos_profiles.yaml`, `hardware_interfaces.yaml`.
5. `docs/08_simulation_gazebo/GAZEBO_ROVER_SPEC.md`.
6. `workspaces/rover_core/README.md`, `CONTRACT_USAGE.md`, `STATUS.md`, `ACTIVE_TASK.md`, `HANDOFF.md`.

## Environment

- Host: Ubuntu 24.04.4 LTS amd64.
- Runtime: Ubuntu 22.04 Jammy container, ROS 2 Humble, Fortress, CycloneDDS.
- Personal profile: `oguzhan` = domain 41, partition `ika_oguzhan`, rover ID `ika-dev-oguzhan`.
- Never use host Jazzy artifacts as Humble acceptance evidence.

## Owned Boundaries

- `rover_description`, `rover_simulation`, `rover_bringup`, `rover_localization`, `rover_navigation`, `rover_vehicle`.
- ROS side of `rover_gateway`; MQTT/schema changes remain shared-contract work.
- Physical driver adapters and safe hardware bring-up.

## Contract Use

- Sensor/Gazebo/physical adapters publish the exact topics/types/frames in `compatibility/topic_contract.yaml`.
- Localization consumes LiDAR/IMU/GNSS/wheel odometry and owns only the transforms assigned in `frames.yaml`.
- Nav2 owns long-running navigation actions and publishes only canonical `/cmd_vel` (`geometry_msgs/msg/Twist`) into the vehicle safety boundary.
- Vehicle layer consumes `/cmd_vel`, enforces watchdog/limits/E-stop state, and publishes exact vehicle status/battery messages.
- Gateway translates Nav2/action/status and ROS telemetry to `compatibility/mqtt_contract.yaml`; it does not invent a second schema.

Fake, Gazebo and physical implementations may replace drivers/adapters only. Topic, type, frame, QoS and Gateway semantics remain identical.

## First Implementation Tasks

1. Copy `compatibility/env/oguzhan.env.example` to `.env` and run `bash compatibility/validate_runtime_env.sh .env`.
2. Build the Humble container; record host and container versions separately.
3. Create minimal canonical Xacro and connected TF tree with physical transforms marked TBD.
4. Spawn one Fortress rover; validate `/clock`, TF and every current sensor contract.
5. Add localization/Nav2/vehicle adapters without aliases.
6. Run `EXP_SLAM_###` and `EXP_NAV_###` using the canonical scenario.

## Forbidden

Do not choose sensor models, calibration, covariance, motor protocol/limits or electrical values without real data. Do not rename topics/frames, publish a second command path, drive motors outside safety, or expose DDS remotely.

## Mandatory End-of-Task Record

Before the AI chat ends: update `ACTIVE_TASK.md` checkpoint/result, `STATUS.md`, append `WORKLOG.md`, create/update `HANDOFF.md` for dependencies, and update `PROJECT_STATUS.md`/`DECISIONS.md` when cross-cutting. Record changed files, exact tests, host/container, unresolved TBDs and one concrete next step.
