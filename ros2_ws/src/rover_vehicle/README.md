# rover_vehicle

Safe velocity command adapter, watchdog and physical/simulated driver boundary.

Status: **R4 Gazebo adapter + R7 freshness interlock implemented in simulation** (command watchdog, `/sensors/lidar/scan` freshness interlock, limits, resume ramp, track odometry relay, status/battery). The physical driver adapter is not implemented and is rejected at startup until exact hardware and Nisa's electrical acceptance exist. Implement only against the canonical Interface v1 and Architecture Freeze v0.1.

Consumes only final `/cmd_vel` from Collision Monitor, monitors canonical `/sensors/lidar/scan` freshness (R7), applies fail-safe command/LiDAR interlocks and selected-hardware limits, then calls a private simulation or motor/MCU adapter. Humble Collision Monitor ignores stale sources, so this downstream interlock is mandatory before any nonzero physical actuation. Exact timeouts and driver output remain TBD until hardware selection and controlled tests. Physical E-stop is independent of ROS.

## Node `rover_vehicle` (`scripts/rover_vehicle_node.py`)

| Direction | Topic | Type | Notes |
| --- | --- | --- | --- |
| in | `/cmd_vel` | `geometry_msgs/msg/Twist` | final software-safe command (`state_reliable`) |
| in | `/sensors/lidar/scan` | `sensor_msgs/msg/LaserScan` | freshness only (header stamp age), `sensor_stream` |
| out | `/sensors/odometry/wheel` | `nav_msgs/msg/Odometry` | `odom` -> `base_link`, configured covariance, `sensor_stream`; **never TF** |
| out | `/vehicle/status` | `diagnostic_msgs/msg/DiagnosticArray` | OK driving / WARN LiDAR interlock or watchdog stop / ERROR no adapter odometry |
| out | `/vehicle/battery` | `sensor_msgs/msg/BatteryState` | simulated pack state in Gazebo mode |
| private (Gazebo) | `/sim/vehicle/cmd_vel`, `/sim/vehicle/odometry` | Twist / Odometry | simulation-private adapter channel (ADR 2026-10-28); bridged to Gazebo, never consumed by other nodes |

Behaviour: the actuator command is clamped to `limits` and sent at `watchdog.output_rate_hz`. A zero command is sent and status turns WARN when the last `/cmd_vel` is older than `watchdog.command_timeout_s`, or when the newest `/sensors/lidar/scan` header stamp is older than `interlocks.scan_timeout_s` (or more than that in the future, i.e. a clock mismatch, or no scan has arrived). Stopping is immediate; after a stop the output may only grow at `limits.max_*_accel` (no jump on resume). Status keys `scan_age_s` and `lidar_interlock_stopped` show the LiDAR gate (ADR 2026-11-07 R7). Gazebo's `TrackController` `max_command_age` is a second, simulator-internal stop layer. In-place turn deadband compensation (`drive.min_turn_rps`, ADR 2026-11-22 R13 dilim 2b): when no forward/backward motion is left after the gates, a turn command between `drive.turn_intent_threshold_rps` and `drive.min_turn_rps` is raised to `min_turn_rps` (sign kept) because the simulated tracks do not turn below ~0.1 rad/s; the map gate then checks that turn. Physical deadband: bench measurement (H line).

Parameters: `vehicle_model_file` (`config/simulation/vehicle_model.yaml`, installed by `rover_description`, simulation-only) and `adapter` (`gazebo`; anything else fails). Every number is a placeholder, not a measured limit.

Tests: `test/test_rover_vehicle.py` (watchdog, LiDAR interlock incl. old-stamped scans, resume ramp, limits, odometry frames/covariance, status, adapter rejection), `rover_bringup/test/test_freshness_interlock.py` (real Humble Collision Monitor fail-open vs `rover_vehicle` gate, stop latencies) and `rover_bringup/test/test_sim_drive.py` (Gazebo drive, watchdog stop, turn, no odom TF).
