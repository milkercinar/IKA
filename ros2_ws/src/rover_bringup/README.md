# rover_bringup

Integrated launch/config composition for fake, Gazebo and physical modes.

Status: **R2 world/spawn and R3 sensors implemented.** Implement only against the canonical Interface v1 and Architecture Freeze v0.1.

## Simulation (Gazebo Fortress)

```bash
# inside the Jammy/Humble sim container, with your .env profile loaded
cd /workspace/IKA/ros2_ws && colcon build && source install/setup.bash
ros2 launch rover_bringup sim.launch.py                 # GUI
ros2 launch rover_bringup sim.launch.py headless:=true  # server only
colcon test --packages-select rover_bringup && colcon test-result --verbose
```

`sim.launch.py` = `rover_simulation/world.launch.py` + `rover_description/description.launch.py` (`use_sim_time:=true`) + `ros_gz_sim create` + the synthetic ground detector (`targets_file:=` selects the inert-target scenario). The entity name is `ROVER_ID` (launch fails if it is unset); spawn height comes from `config/simulation/sandbox_dimensions.yaml`. Optional `x`, `y`, `yaw`, `world` arguments.

R2 provides world, one rover, one advancing `/clock` and static TF on sim time. There is **no `odom -> base_link` yet**: its only owner is the R5 EKF, so no temporary publisher is added. `test/test_sim_smoke.py` (launch_testing, headless, isolated random partition) checks clock, single entity, separate track links, resting height and static TF. `test/test_sim_sensors.py` checks every R3 sensor stream against the contract (name, type, frame, publisher QoS, sim-time stamps), the absence of published alias topics, sim time on time-dependent nodes and a high healthy detector signal over a target.

GUI on hybrid-graphics laptops needs PRIME offload variables in a local override; see `docs/04_software/DOCKER_AND_DEVCONTAINER.md`.
 Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Bringup selects exactly one localization mode/TF owner and the complete velocity chain. Mapping/SLAM-localization uses SLAM Toolbox `map -> odom`; future GNSS-global mode disables that TF and uses the global filter. No launch may bypass mux/smoother/Collision Monitor or create a second `/cmd_vel` publisher.
