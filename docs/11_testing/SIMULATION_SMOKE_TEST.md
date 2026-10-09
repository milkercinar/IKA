# Simulation Smoke Test

Purpose: prove that the canonical Gazebo rover process graph starts and exposes
the basic simulation contract. This test does **not** prove velocity-command
authority or physical safety.

## Preconditions

- Ubuntu 24.04.4 host; Jammy/Humble/Fortress target container.
- Personal runtime tuple validated from `.env`.
- Canonical rover launch/model exists; until then this test remains pending.
- Hardware state is `none`; any geometry/behavior used is `simulation-only`.

## Checks

1. Gazebo world and exactly one `/clock` source run.
2. Exactly one canonical rover entity spawns.
3. `map -> odom -> base_link` and sensor frames are connected; every TF edge has one owner.
4. Canonical LiDAR point/scan, IMU, GNSS, wheel odometry and front RGB topics exist with the registered types/frame IDs.
5. All time-dependent simulation nodes use simulation time.
6. No environment-specific topic/frame alias is introduced.

Record launch command, branch/commit/dirty state, image, world, profile, observed
topics/TF owners, result and failures in the Rover Core worklog. A headless empty
world test alone does not satisfy this smoke test.
