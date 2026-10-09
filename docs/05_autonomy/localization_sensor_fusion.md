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
- Mapping and SLAM-localization launch modes give SLAM Toolbox sole `map -> odom` ownership.
- A future outdoor GNSS global mode may use `navsat_transform` + a global filter for `map -> odom`; SLAM Toolbox TF publication must then be disabled.
- Wheel odometry never publishes a competing TF in integrated bringup.

İlk geliştirme Gazebo ve fake data ile yapılır. Gerçek GNSS/RTK ve IMU geldiğinde aynı localization interface korunmalıdır. GNSS may be logged/telemetried during SLAM without becoming a second TF owner.

## Açık Kararlar

- GNSS/RTK donanımı: TBD.
- IMU modeli: TBD.
- Exact filter parameters/covariances: TBD until selected hardware and experiments.
- GNSS quality/georeference and outdoor-global activation criteria: TBD.
