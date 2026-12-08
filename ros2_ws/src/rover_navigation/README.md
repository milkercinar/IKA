# rover_navigation

SLAM/map integration, Nav2 actions and obstacle avoidance.

Status: R6 mapping and R8 Nav2 command chain implemented in simulation. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Core mapping (MVP R6, ROS 1.4.0): `launch/lio_mapping.launch.py` runs GLIM 1.2.2 (CPU; koide3, MIT) on `/sensors/lidar/points` + `/sensors/imu/data` with private `glim_*` frames and its TF remapped to `/glim_ros/tf`. `scripts/lio_map_bridge.py` alone publishes `map -> odom` (GLIM pose × inverse EKF `odom -> base_link`, with a jump health gate) and `/localization/pose`. The run-time GLIM config (`config/glim/`) gets the LiDAR-IMU extrinsic and ground-band crop from the rover description at launch; `lidar_timing:=frame` for Gazebo. GLIM starts with `initialization_mode: NAIVE` (gravity from the mean IMU acceleration, heading kept): the rover must stand still for the first `initialization_window_size` (3 s). The `LOOSE` mode left the `map` heading off by up to 0.03 rad per start on a standing rover (EXP_SLAM_004). `launch/scan_projection.launch.py` makes the level `base_link` `/sensors/lidar/scan`: `src/lidar_self_filter.cpp` (C++ component composed with `pointcloud_to_laserscan` in `lidar_scan_container`, intra-process: separate Python/C++ nodes lost clouds on the extra DDS hop under load) first drops the rover's own body and front-module box (from `sandbox_dimensions.yaml`, same box as `map_projection`) onto the private `/lidar_self_filter/points`, so the dome-forward LiDAR's view of the detector marker is not a permanent obstacle ahead; the scan keeps the LiDAR stamp, so a stopped filter is a stale scan for the `rover_vehicle` interlock (ADR 2026-11-07 R7). `scripts/map_projection.py` (same launch, `config/map_projection.yaml`) places raw `/sensors/lidar/points` in `map` with the GLIM-corrected TF, drops the rover's own body box and publishes at ~1 Hz the live 3D voxel map `/mapping/points`, `/mapping/map` (100 obstacle 0.15-1.2 m above local ground, 0 ground seen, -1 not observed incl. under canopy) and `/mapping/traversability` (smoothed slope + roughness cost, 100 lethal). Evidence is counted in scans: an obstacle needs its band returned in ≥ 3 scans and in ≥ 30 % of the scans that observed the cell, so transient errors are outvoted; range 20 m; local ground falls back over 5 m and 11 m windows under canopies and at the range edge. Vehicle limits are simulation placeholders. Evidence: `workspaces/rover_core/experiments/EXP_SLAM_003.md`, `rover_bringup/test/test_sim_mapping.py`.

Rough terrain (MVP R16, ADR 2026-11-24 "R16 Zorlu Arazide Konum ve Harita Düzeltmeleri", EXP_TERRAIN_002):
- `lio_map_bridge` `level_correction` (default true): `map -> odom` is yaw + translation only; roll and pitch come from the EKF (absolute IMU attitude). Its z is held at its first value; `level_z_time_constant_s` > 0 (default 0) would make it follow GLIM's height, frozen while turning. Off: GLIM's height jumped ~0.3 m after a LiDAR outage and, followed, became permanent map obstacles. The EKF height drifts on slopes (track slip: +0.22 m on a 1 m ramp); `map_projection`'s ground-contact correction keeps the map consistent with it (ADR 2026-11-25, EXP_TERRAIN_003).
- The GLIM crop also drops everything below the ground band (a lower plane past a cliff suppressed yaw).
- `map_projection` (`scripts/terrain_hazards.py`, unit-tested in `test/test_terrain_hazards.py`):
  - voted ground (`ground_min_share`);
  - canopy fallback only `overhead_above_base_m` above the rover;
  - single-cell LiDAR ring gaps filled (`gap_fill_*`);
  - ground steps above `max_step_m` from returns within `step_range_m` (drop-offs and walls, both sides 100);
  - near-view shadows (`shadow_*`: never-returned ground the LiDAR should have seen, a drop or hole, 100);
  - the past body footprint as drivable ground;
  - slopes (R16 slopes slice, ADR 2026-11-25): `/mapping/traversability` measures the obstacle band from a slope-limited ground (`ground_max_slope_deg`), so a ramp or hillside is judged by slope cost (`slope_cost_scale`) and step hazards; a `/mapping/map` obstacle is cleared there (and in `/mapping/map`) only as climbable slope: smooth, planar at footprint scale (`climb_plane_window`, `climb_max_residual_m`), nothing standing in the cell, connected to seen ground;
  - ground-contact height correction (`contact_*`, `ground_band_m`): every scan is shifted in z so the ground mapped under the body (mean near ground returns per cell) matches the track contact plane (median over the footprint).
  - climb and flank band (ADR 2026-12-03, EXP_TERRAIN_005): lethal slope `max_slope_deg` 27 (the owner's 25 deg design climb + 2 deg estimate margin; not measured on the tank); from `flank_slope_deg` 18 up to it the cost is 99 (passable, highest) with the steep halo, so the planner climbs a ramp straight when no gentler route exists but does not cross hillsides;
  - mountain readiness (ADR 2026-11-26; lethal slope since raised, see above): `slope_steep_cost` above `slope_comfort_deg`; `lio_map_bridge` accepts a persistent correction only when consistent and kinematically plausible (`plausible_correction_*`); the global costmap has no 2D scan layer, a wider inflation (1.5 m) and NavFn `tolerance` 1.0 m; the BT backs up 1.0 m.
- Operator goals (`behavior_trees/navigate_to_pose.xml`, EXP_NAV_002): when `GridBased` finds no path, `GridBasedApproach` (NavFn, 5 m tolerance) plans to the reachable cell nearest the goal; `GoalReached` (0.4 m) keeps that from counting as success, so the recovery round and retries follow, then Nav2 aborts with the rover as close as it got and `rover_gateway` names the reason. Survey goals keep their own tree.
- `MAP_PROJECTION_DEBUG_DIR` (environment, diagnostics only) saves the rule layers on every publish. Nav2 `/cmd_vel_nav` and local `/cmd_vel_teleop` pass through `twist_mux`, Velocity Smoother and Collision Monitor; only Collision Monitor publishes final `/cmd_vel`.

Mine-aware survey adds a `SurveyArea` orchestrator, `/mapping/survey_state`, `/mapping/hazard_zones` and `/navigation/survey_route`. Suspected zones become keep-outs and trigger replanning; no-indication is not safe/cleared evidence.

## Canonical Humble launch

Use `launch/safe_navigation.launch.py` with an explicit project-owned
`params_file`; do not include Humble
`nav2_bringup/launch/navigation_launch.py` directly. The upstream launch remaps only
the controller and allows recovery behaviors and the default Velocity Smoother
output to publish on `/cmd_vel`. The project launch instead enforces:

```text
controller_server + behavior_server -> /cmd_vel_nav
authorized teleop                   -> /cmd_vel_teleop
twist_mux                            -> /cmd_vel_selected
velocity_smoother                    -> /cmd_vel_smoothed
collision_monitor                    -> /cmd_vel
```

The default `config/safe_control_simulation.yaml` contains explicit sandbox-only
geometry and timing. It must never be reused as physical rover calibration or a
safety-certified footprint. Replace it with an accepted CAD/as-built and tested
physical profile when hardware exists.

While the stack is running, verify authority with:

```bash
ros2 run rover_navigation check_velocity_authority.py --full-chain
```

Acceptance requires exactly one final `/cmd_vel` publisher named
`collision_monitor`. A physical E-stop remains independent of ROS.

All canonical topic remaps are global absolute names. This launch intentionally
has no ROS namespace argument; use the registered `ROS_DOMAIN_ID` and
`GZ_PARTITION` profiles for developer isolation.

Important Humble boundary: stale Collision Monitor observations are ignored,
not guaranteed to produce zero velocity. The mandatory downstream
`rover_vehicle` command/LiDAR freshness interlocks are implemented and accepted
in simulation (MVP R7, `rover_bringup/test/test_freshness_interlock.py`); do not
enable physical actuation before bench values and physical acceptance exist.

In an isolated Humble container/domain, reproduce that boundary with:

```bash
ros2 run rover_navigation demonstrate_humble_stale_scan_fail_open.sh
```

`PASS` means the expected Humble fail-open behavior was observed; it does not
mean the rover safety gate passed.

Project parameters (MVP R8, ADR 2026-11-11): `config/nav2_simulation.yaml`,
simulation only. Regulated Pure Pursuit (turns in place towards the path, never
reverses on its own), NavFn planning on `/mapping/traversability` in `map`
(the local costmap carries the same grid, trinary, so the controller and the
spin/backup collision checks see mapped obstacles behind the blind LiDAR)
(unobserved cells may be planned through and are replanned once seen), local
obstacles from `/sensors/lidar/scan` in `odom` (inf rays never clear: the
LiDAR is blind behind its mount plane), footprint = hull + front module from
`sandbox_dimensions.yaml` (`navigation_footprint_xy_m`, CI checks the copy),
behaviors spin/backup/drive_on_heading/wait (no `assisted_teleop`: teleop only
enters `/cmd_vel_teleop`). `scripts/navigation_status_relay.py` publishes the
contract `/navigation/status` from the NavigateToPose action status. Collision
Monitor zones must reach past the scan self-filter box, or they can never see
a point. Collision Monitor only slows (`SandboxSlowdown`): Humble's stop zone
also blocks turning or backing away and its approach zone never triggered, so
the hard stop is `rover_vehicle`'s direction-aware front gate (ADR 2026-11-11
"R8 ek").

```bash
ros2 launch rover_bringup sim.launch.py navigation:=true   # whole sim + Nav2
ros2 launch rover_navigation safe_navigation.launch.py \
  params_file:=$(ros2 pkg prefix rover_navigation)/share/rover_navigation/config/nav2_simulation.yaml
```

Evidence: `rover_bringup/test/test_sim_navigation.py`,
`workspaces/rover_core/experiments/EXP_NAV_001.md`. Never substitute Nav2's
TurtleBot/example parameter file as project tuning, and never use these values
as physical tuning.

Behavior trees (`behavior_trees/`, ADR 2026-11-22 R13 dilim 2b): copies of the Humble default NavigateToPose/NavigateThroughPoses trees whose only change is `goal_checker_id="general_goal_checker"`; `controller_server` loads a second, `precise_goal_checker`, used by SurveyArea goals through rover_survey's own tree.
