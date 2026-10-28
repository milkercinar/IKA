# Synthetic Ground Detector

Status: **implemented in R3 (2026-10-28)** as `rover_simulation/scripts/synthetic_ground_detector.py`; launched by `rover_bringup/sim.launch.py`.

## R3 Implementation

- Scenario: `rover_simulation/config/synthetic_ground_targets.yaml` (`simulation_only_test_ground_truth`, seed, detector config, inert targets with id/x/y/sigma/peak). The launch spawns visual-only, collision-free orange markers for each target from the same file; `targets_file:=...` selects another scenario.
- Pose: detector head = `/sim/ground_truth/odometry` pose ∘ `sensor_mounts.ground_detector_link` from `sandbox_dimensions.yaml`. `/sim/*` is simulation-private and test-only (ADR 2026-10-28).
- Signal: `normalized_signal = clip(Σ peak·exp(-d²/2σ²) + N(0, noise), 0, 1)`; generic curve, not physics.
- Health: `HEALTH_OK` nominally; `HEALTH_DEGRADED` with reduced quality by injected degradation; `HEALTH_FAULT` with zero quality when the pose is stale or missing, so a missing pose is never reported as "no indication".
- Fault injection: dropout, false spike and degradation probabilities (all 0 by default) plus seeded noise.
- Status: `/sensors/ground_detector/status` (DiagnosticArray, 1 Hz) reports source mode, normalization version, scenario ID, seed and reading count.
- Tests: `rover_simulation/test/test_synthetic_detector.py` (model, mount offset, fault/degraded/dropout) and `rover_bringup/test/test_sim_sensors.py` (contract and high signal over a target in Gazebo).

## Purpose

Fake/Gazebo development must exercise the same normalized reading, anomaly, survey and Gateway contracts before hardware selection. The simulator validates software behavior, not real detector physics or mine-clearance performance.

## Gazebo Model

- One logical `ground_detector_link` on the current generic rover.
- World contains ordinary virtual/inert target entities with stable IDs and configurable influence fields.
- Plugin/adapter outputs `GroundDetectorReading` with ROS time and `ground_detector_link`.
- Seeded noise, missed/extra indications, quality degradation and sensor dropout are configurable and recorded.
- Ground-truth target coordinates stay on a test-only channel/artifact and never enter the production anomaly pipeline.

Hardware-specific depth, sensitivity, soil response, head geometry and EMI are `TBD`; generic curves are labeled simulation-only. Do not tune a mock until it looks like an unmeasured physical device.

## Fake Provider

`rover_mock` does not emulate ROS. It directly publishes schema-valid MQTT survey/anomaly/route/status messages for Ground Station tests, using the same scenario seeds and terminology.

## Acceptance

Repeatable seed, valid timestamps/frames, exact topic/type/QoS, anomaly clustering, keep-out/replan, degraded-scan handling, schema parity and audit logs. Passing this test does not validate detector performance or physical safety.
