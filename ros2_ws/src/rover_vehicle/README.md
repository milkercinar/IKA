# rover_vehicle

Safe velocity command adapter, watchdog and physical/simulated driver boundary.

Status: **R4 Gazebo adapter implemented** (command watchdog, limits, track odometry relay, status/battery). The `/sensors/lidar/scan` freshness interlock is R7. The physical driver adapter is not implemented and is rejected at startup until exact hardware and Nisa's electrical acceptance exist. Implement only against the canonical Interface v1 and Architecture Freeze v0.1.

Consumes only final `/cmd_vel` from Collision Monitor, monitors canonical `/sensors/lidar/scan` freshness (R7), applies fail-safe command/LiDAR interlocks and selected-hardware limits, then calls a private simulation or motor/MCU adapter. Humble Collision Monitor ignores stale sources, so this downstream interlock is mandatory before any nonzero physical actuation. Exact timeouts and driver output remain TBD until hardware selection and controlled tests. Physical E-stop is independent of ROS.

## Node `rover_vehicle` (`scripts/rover_vehicle_node.py`)

| Direction | Topic | Type | Notes |
| --- | --- | --- | --- |
| in | `/cmd_vel` | `geometry_msgs/msg/Twist` | final software-safe command (`state_reliable`) |
| out | `/sensors/odometry/wheel` | `nav_msgs/msg/Odometry` | `odom` -> `base_link`, configured covariance, `sensor_stream`; **never TF** |
| out | `/vehicle/status` | `diagnostic_msgs/msg/DiagnosticArray` | OK driving / WARN watchdog stop / ERROR no adapter odometry |
| out | `/vehicle/battery` | `sensor_msgs/msg/BatteryState` | simulated pack state in Gazebo mode |
| private (Gazebo) | `/sim/vehicle/cmd_vel`, `/sim/vehicle/odometry` | Twist / Odometry | simulation-private adapter channel (ADR 2026-10-28); bridged to Gazebo, never consumed by other nodes |

Behaviour: the actuator command is clamped to `limits` and sent at `watchdog.output_rate_hz`; when the last `/cmd_vel` is older than `watchdog.command_timeout_s` a zero command is sent and status turns WARN. Gazebo's `TrackController` `max_command_age` is a second, simulator-internal stop layer.

Parameters: `vehicle_model_file` (`config/simulation/vehicle_model.yaml`, installed by `rover_description`, simulation-only) and `adapter` (`gazebo`; anything else fails). Every number is a placeholder, not a measured limit.

Tests: `test/test_rover_vehicle.py` (watchdog, limits, odometry frames/covariance, status, adapter rejection) and `rover_bringup/test/test_sim_drive.py` (Gazebo drive, watchdog stop, turn, no odom TF).
