# rover_bringup

Integrated launch/config composition for fake, Gazebo and physical modes.

Status: **R2 world/spawn, R3 sensors, R4 tracked drive and R5 local EKF implemented.** Implement only against the canonical Interface v1 and Architecture Freeze v0.1.

## Simulation (Gazebo Fortress)

```bash
# inside the Jammy/Humble sim container, with your .env profile loaded
cd /workspace/IKA/ros2_ws && colcon build && source install/setup.bash
ros2 launch rover_bringup sim.launch.py                 # GUI
ros2 launch rover_bringup sim.launch.py headless:=true  # server only
colcon test --packages-select rover_bringup && colcon test-result --verbose
```

`sim.launch.py` = `rover_simulation/world.launch.py` + `rover_description/description.launch.py` (`use_sim_time:=true`) + `ros_gz_sim create` + `rover_vehicle` (R4) + the sim IMU adapter and `rover_localization/local_ekf.launch.py` (R5) + the synthetic ground detector (`targets_file:=` selects the inert-target scenario). The entity name is `ROVER_ID` (launch fails if it is unset); spawn height comes from `config/simulation/sandbox_dimensions.yaml`. Optional `x`, `y`, `yaw`, `world` arguments.

R2 provides world, one rover, one advancing `/clock` and static TF on sim time. Since R5 the local EKF `local_ekf` is the sole `odom -> base_link` publisher and produces `/localization/odometry`; no other launch node publishes that edge. `test/test_sim_smoke.py` (launch_testing, headless, isolated random partition) checks clock, single entity, separate track links, resting height and static TF. `test/test_sim_sensors.py` checks every R3 sensor stream against the contract (name, type, frame, publisher QoS, sim-time stamps), the absence of published alias topics, sim time on time-dependent nodes and a high healthy detector signal over a target. `test/test_sim_drive.py` (R4) checks forward drive, watchdog stop, turning, wheel odometry, status/battery and that the drive side publishes no TF. `test/test_sim_localization.py` (R5) checks that `local_ekf` is the sole `odom -> base_link` publisher, the `/localization/odometry` contract and EKF-vs-ground-truth agreement after a scripted drive (`EXP_SLAM_002` thresholds).

`rviz:=true` opens `rviz/sim.rviz` (fixed frame `odom`: robot model, TF, LiDAR points, EKF/track odometry, front camera). `ros2 run rover_bringup localization_error_monitor.py` prints live EKF vs test-only ground-truth pose error (evaluation tool, never part of bringup). Manual checks: `docs/11_testing/SIM_MANUAL_CHECKLIST.md`.

GUI on hybrid-graphics laptops needs PRIME offload variables in a local override; see `docs/04_software/DOCKER_AND_DEVCONTAINER.md`.
 Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Bringup selects exactly one localization mode/TF owner and the complete velocity chain. Mapping/SLAM-localization uses `lio_map_bridge` (GLIM) `map -> odom` (ROS 1.4.0); future GNSS-global mode disables that TF and uses the global filter. No launch may bypass mux/smoother/Collision Monitor or create a second `/cmd_vel` publisher.
