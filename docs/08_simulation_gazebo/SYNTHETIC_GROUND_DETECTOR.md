# Synthetic Ground Detector

Status: required simulation-first component; not yet implemented.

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
