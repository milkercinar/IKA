# Localization and Sensor Fusion

## Amaç

Rover'ın sahada güvenilir konum tahmini üretmesi.

## Sensörler

- GNSS/RTK.
- IMU.
- LiDAR.
- Encoder/odometry.

## Frozen Frame Ownership

- Local `robot_localization` EKF consumes wheel/sim odometry and IMU and is the sole `odom -> base_link` publisher.
- Mapping and SLAM-localization launch modes give `lio_map_bridge` (GLIM) sole `map -> odom` ownership (ROS 1.4.0).
- A future outdoor GNSS global mode may use `navsat_transform` + a global filter for `map -> odom`; `lio_map_bridge` TF publication must then be disabled.
- ROS 1.5.0 (ADR 2026-12-01): in mapping/SLAM-localization modes `lio_map_bridge` consumes `/sensors/gnss/fix` to bound GLIM drift (`GnssAnchor`: east/north -> map rigid alignment once the fixes span 10 m, then a random-walk Kalman offset with a chi-square gate); still the only `map -> odom` owner, no georeference. Without fixes nothing changes.
- `base_footprint_publisher` derives `base_link -> base_footprint` (level ground point) from the EKF orientation in every mode; Nav2 uses it as its base frame.
- Wheel odometry never publishes a competing TF in integrated bringup.

## Implementation Status (R5, 2026-10-28)

`rover_localization/launch/local_ekf.launch.py` runs node `local_ekf` with `config/local_ekf.yaml` (ADR 2026-10-28): 3D mode, 30 Hz; track odometry body velocities `vx vy vz vyaw` plus IMU `roll pitch` and body rates. Integrated odometry pose and absolute IMU yaw are not fused, so yaw drifts slowly until `map -> odom` (R6) exists. Output `/localization/odometry` (`odom` -> `base_link`) and TF. `sim.launch.py` includes it; the Gazebo comparison and thresholds are in `workspaces/rover_core/experiments/EXP_SLAM_002.md`. Gazebo ground truth (`/sim/ground_truth/odometry`) is used only by tests, never by the filter.

İlk geliştirme Gazebo ve fake data ile yapılır. Gerçek GNSS/RTK ve IMU geldiğinde aynı localization interface korunmalıdır. GNSS may be logged/telemetried during SLAM without becoming a second TF owner.

## Açık Kararlar

- GNSS/RTK donanımı: TBD.
- IMU modeli: TBD.
- Exact filter parameters/covariances: TBD until selected hardware and experiments.
- GNSS quality/georeference and outdoor-global activation criteria: TBD.
