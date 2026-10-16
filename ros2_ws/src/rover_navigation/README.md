# rover_navigation

SLAM/map integration, Nav2 actions and obstacle avoidance.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Incremental Nav2 baseline: `/sensors/lidar/scan` -> 2D SLAM Toolbox `/mapping/map` -> Nav2. Final project core also requires `/mapping/points` 3D output and `/mapping/traversability`; the exact 3D stack is TBD. Nav2 `/cmd_vel_nav` and local `/cmd_vel_teleop` pass through `twist_mux`, Velocity Smoother and Collision Monitor; only Collision Monitor publishes final `/cmd_vel`.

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
`rover_vehicle` command/LiDAR freshness interlocks remain pending; do not enable
physical actuation before they are implemented and accepted.

In an isolated Humble container/domain, reproduce that boundary with:

```bash
ros2 run rover_navigation demonstrate_humble_stale_scan_fail_open.sh
```

`PASS` means the expected Humble fail-open behavior was observed; it does not
mean the rover safety gate passed.

Example syntax (the real project params path remains TBD until the canonical
digital twin supplies its geometry and limits):

```bash
ros2 launch rover_navigation safe_navigation.launch.py \
  params_file:=/absolute/path/to/project_nav2_params.yaml
```

Never substitute Nav2's TurtleBot/example parameter file as project tuning.
