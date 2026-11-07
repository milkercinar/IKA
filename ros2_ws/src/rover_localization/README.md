# rover_localization

GNSS/RTK, IMU and encoder odometry fusion boundary.

Status: **R5 local EKF implemented** (`odom -> base_link`). GNSS global filter and `navsat_transform` are not implemented. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Local `robot_localization` EKF exclusively owns `odom -> base_link`. `lio_map_bridge` (GLIM, `rover_navigation`) owns `map -> odom` in mapping/SLAM-localization modes (ROS 1.4.0). A future GNSS-global filter may own that edge only in a mutually exclusive launch mode with that TF disabled.

## Local EKF (`launch/local_ekf.launch.py`)

Node `local_ekf` (`robot_localization/ekf_node`), parameters in `config/local_ekf.yaml` (revision `local_ekf_v0.1`, ADR 2026-10-28).

| Direction | Topic / TF | Type | Notes |
| --- | --- | --- | --- |
| in | `/sensors/odometry/wheel` | `nav_msgs/msg/Odometry` | body velocities `vx vy vz vyaw` only; integrated pose is not fused |
| in | `/sensors/imu/data` | `sensor_msgs/msg/Imu` | `roll pitch` + body rates; absolute yaw is not fused (IMU model TBD) |
| out | `/localization/odometry` | `nav_msgs/msg/Odometry` | `odom` -> `base_link`, `state_reliable` (remap of `odometry/filtered`) |
| out | TF `odom -> base_link` | | sole publisher in every mode |

3D mode (ramps, core 3D mapping); 30 Hz; `print_diagnostics: false` because `/diagnostics` is not a contract topic. The same file serves Fake/Gazebo/Physical: measurement trust comes from each input's covariance, so inputs must report real covariance (in Gazebo, `rover_simulation`'s sim IMU adapter fills it). Process noise is the robot_localization default until hardware experiments.

Launch arguments: `use_sim_time` (default `false`), `params_file`. `rover_bringup/sim.launch.py` includes it with sim time.

Tests: `test/test_local_ekf_config.py` (ownership/inputs vs contract) and `rover_bringup/test/test_sim_localization.py` (sole TF publisher, `/localization/odometry` contract, Gazebo comparison with `EXP_SLAM_002` thresholds).
