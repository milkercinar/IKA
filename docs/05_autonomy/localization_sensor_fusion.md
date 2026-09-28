# Localization and Sensor Fusion

## Amaç

Rover'ın sahada güvenilir konum tahmini üretmesi.

## Sensörler

- GNSS/RTK.
- IMU.
- LiDAR.
- Encoder/odometry.

## Yaklaşım

İlk geliştirme Gazebo ve fake data ile yapılır. Gerçek GNSS/RTK ve IMU geldiğinde aynı localization interface korunmalıdır.

## Açık Kararlar

- GNSS/RTK donanımı: TBD.
- IMU modeli: TBD.
- Sensor fusion paketi: TBD.
- Outdoor/indoor localization ayrımı: TBD.

