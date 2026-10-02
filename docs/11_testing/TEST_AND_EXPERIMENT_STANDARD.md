# Test and Experiment Standard

## IDs

Use `EXP_NAV_###`, `EXP_SLAM_###`, `EXP_AI_###`, `EXP_GCS_###`, `EXP_FUSION_###`. IDs are never reused.

## Required Record

Date/time, researcher, hypothesis/question, Git commit, branch/dirty state, hardware/host, mode (Fake/Gazebo/Bench/Field), world/environment, dataset version, software/container image, parameters/config, procedure, raw artifact locations, metrics, result, failures, notes and next action.

## Metrics

- SLAM/localization: map consistency, continuity, pose error where reference exists.
- Navigation: waypoint completion, interventions, collisions, path completion, mission time.
- AI: precision, recall, mAP, FPS/latency, RAM/VRAM, Jetson power mode.
- Ground Station: command delivery success, telemetry continuity, end-to-end latency/reconnect.
- Advanced fusion: calibration reprojection error, visible-point coverage and colorization/visual consistency.

## Reproducibility

Use versioned configs/worlds/datasets; preserve logs/rosbags outside Git per storage policy; record seeds when applicable. A screenshot alone is not an experiment result. “Passed” requires a predefined threshold; otherwise report observation.

## Canonical Integration Scenario

Every 1–2 weeks: Ground Station target -> validated MQTT command -> Gateway/Nav2 -> autonomous navigation and mapping -> perception observation -> status/report return. Run first with Fake, then Gazebo, then controlled physical rover.

