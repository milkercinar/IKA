# Control Chain Acceptance

Purpose: prove ROS contract `1.1.0` command authority independently of Gazebo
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
5. Exercise normal navigation and at least `spin`/`backup` recovery behavior;
   neither may create a direct `/cmd_vel` publisher.
6. Verify authorized teleop enters only `/cmd_vel_teleop`, obeys configured mux
   policy and still passes smoothing/Collision Monitor.
7. Verify stale input and node-failure behavior records a zero/stop outcome;
   exact physical limits remain TBD until hardware/electrical review.

The current `safe_control_simulation.yaml` footprint, timeout and priority values
are sandbox-only. They cannot be used as physical acceptance evidence.
