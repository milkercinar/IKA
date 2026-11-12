# Simulation Smoke Test

Purpose: prove that the canonical Gazebo rover process graph starts and exposes
the basic simulation contract. This test does **not** prove velocity-command
authority or physical safety.

## Preconditions

- Ubuntu 24.04.4 host; Jammy/Humble/Fortress target container.
- Personal runtime tuple validated from `.env`.
- Canonical rover launch/model exists; until then this test remains pending.
- Physical state follows `docs/03_hardware/CURRENT_HARDWARE_STATE.md`: partial tracked platform is `reported_present_unverified`, while the canonical L1 geometry/behavior here remains `simulation-only` and is not an as-built twin.

## Checks

1. Gazebo world and exactly one `/clock` source run.
2. Exactly one canonical rover entity spawns.
3. `map -> odom -> base_link` and sensor frames are connected; every TF edge has one owner.
4. Canonical LiDAR point/scan, IMU, GNSS, wheel odometry and front RGB topics exist with the registered types/frame IDs.
5. All time-dependent simulation nodes use simulation time.
6. No environment-specific topic/frame alias is introduced.

Progress: R2 (2026-10-28) automates checks 1, 2 and 5 plus static sensor/track TF in `rover_bringup/test/test_sim_smoke.py`. R3 (2026-10-28) automates checks 4 (LiDAR points, IMU, GNSS, front camera image/info and ground detector; scan with R6), 5 and 6 in `test_sim_sensors.py`. R4 (2026-10-28) adds wheel odometry (`odom`/`base_link`, no TF) and drive/watchdog checks in `test_sim_drive.py`. R5 (2026-10-28) adds the `odom -> base_link` half of check 3 in `test_sim_localization.py` (local EKF sole publisher); the `map -> odom` owner completes it in R6.

R6 (2026-11-07): `test_sim_mapping.py` completes check 3 (`lio_map_bridge` sole `map -> odom` publisher, GLIM TF private on `/glim_ros/tf`) and the scan part of check 4 (`/sensors/lidar/scan` in `base_link`, no self-returns inside the rover envelope). **All six checks are automated**: `colcon test --packages-select rover_bringup` (smoke, sensors, drive, localization, mapping).

Record launch command, branch/commit/dirty state, image, world, profile, observed
topics/TF owners, result and failures in the Rover Core worklog. A headless empty
world test alone does not satisfy this smoke test.
