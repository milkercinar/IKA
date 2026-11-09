# Control Chain Acceptance

Purpose: prove ROS contract `1.1.1` command authority independently of Gazebo
spawn/sensor smoke. This is software acceptance, not physical safety
certification.

## Canonical Chain

```text
controller_server + behavior_server -> /cmd_vel_nav --\
authorized teleop ------------------> /cmd_vel_teleop -- twist_mux
                                                        -> /cmd_vel_selected
                                                        -> velocity_smoother
                                                        -> /cmd_vel_smoothed
                                                        -> collision_monitor
                                                        -> /cmd_vel
```

Use `rover_navigation/launch/safe_navigation.launch.py` with an explicit
project-owned `params_file`. Direct inclusion of
Humble's upstream `nav2_bringup/navigation_launch.py` fails this project gate.
Upstream example/TurtleBot parameters may be used only as a labeled graph-test
fixture; they are not project navigation tuning or physical acceptance evidence.

## Required Checks

1. Build the `rover_navigation` package in the Jammy/Humble target container.
2. Start the canonical navigation stack with valid map/TF/scan prerequisites.
3. Run:

   ```bash
   ros2 run rover_navigation check_velocity_authority.py --full-chain
   ros2 topic info /cmd_vel --verbose
   ```

4. Require exact publisher ownership:
   - `/cmd_vel_nav`: `controller_server`, `behavior_server`
   - `/cmd_vel_selected`: `twist_mux`
   - `/cmd_vel_smoothed`: `velocity_smoother`
   - `/cmd_vel`: exactly one publisher, `collision_monitor`
   - every listed publisher has node namespace `/`; passing `namespace:=...` to the canonical launch must be rejected as an unused argument
5. Exercise normal navigation and at least `spin`/`backup` recovery behavior;
   neither may create a direct `/cmd_vel` publisher.
6. Verify authorized teleop enters only `/cmd_vel_teleop`, obeys configured mux
   policy and still passes smoothing/Collision Monitor.
7. Verify Humble Collision Monitor alone can ignore stale scan data; do not record this as fail-safe behavior.
   In an isolated Humble domain run `ros2 run rover_navigation demonstrate_humble_stale_scan_fail_open.sh`; its expected `PASS` is evidence that the downstream gate is required, not that safety acceptance passed.
8. Verify the downstream `rover_vehicle` gate rejects nonzero private actuation when either final command or `/sensors/lidar/scan` freshness is invalid. Exact timeout and physical limits remain TBD until hardware/electrical review.
   Simulation evidence (MVP R7, ADR 2026-11-07): `colcon test --packages-select rover_bringup --ctest-args -R test_freshness_interlock` runs the real Humble Collision Monitor with an old-stamped scan and requires zero actuator output while `/cmd_vel` is nonzero, a ramped resume on fresh scans, and stops within `scan_timeout_s` / `command_timeout_s` plus 0.2 s. Physical/bench acceptance is still open.

## Simulation Evidence (MVP R8, ADR 2026-11-11)

`colcon test --packages-select rover_bringup --ctest-args -R test_sim_navigation`
runs checks 2-6 in headless Gazebo with the whole stack
(`sim.launch.py navigation:=true`: GLIM map, EKF, scan, `rover_vehicle`,
`safe_navigation.launch.py` + `config/nav2_simulation.yaml`): exact publisher
ownership; NavigateToPose around `obstacle_box_large`; `spin` and `backup`
through `/cmd_vel_nav`; teleop priority at the mux with smoother limits; no
direct `/cmd_vel` publisher sampled during any of them. Check 8 is
`test_freshness_interlock` (R7). Results: `workspaces/rover_core/experiments/EXP_NAV_001.md`.

Humble Collision Monitor zones are not direction-aware: a `stop` zone halts
every command while a point is inside it, including turning or backing away
(the rover locked up in front of a box), and the `approach` zone never
triggered in Nav2 1.1.20 (measured). Since ADR 2026-11-11 "R8 ek" Collision
Monitor only slows (`SandboxSlowdown`, CI forbids stop zones) and the hard stop
is `rover_vehicle`'s direction-aware front gate: forward motion is zeroed while
scan returns lie in `front_stop_zone_xy_m`; reversing and turning in place stay
allowed. Evidence: `test_freshness_interlock` `test_2` (real Collision Monitor)
and `rover_vehicle` unit tests. Behind the LiDAR mount plane the scan is blind,
so reversing and turning in place are checked against the remembered
`/mapping/traversability` (ADR 2026-11-11 "R8 Harita Kapısı"): a mapped
obstacle blocks that motion, unobserved ground blocks reversing; the local
costmap carries the same grid for the spin/backup collision checks. Evidence:
`test_freshness_interlock` `test_3` and `rover_vehicle` unit tests.

The current `safe_control_simulation.yaml` footprint, timeout and priority values
are sandbox-only. They cannot be used as physical acceptance evidence.
The graph-only test proves topology and publisher authority, not navigation,
obstacle avoidance, recovery motion or stale-sensor stopping behavior.
