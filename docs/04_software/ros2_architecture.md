# ROS2 Architecture

## Ana Prensip

ROS2 rover içi robotik dildir. Sensörler, otonomi, AI ve kontrol node'ları ROS2 graph üzerinde çalışır.

## Taslak Node Grupları

- Sensor drivers.
- State estimation.
- SLAM/mapping.
- Localization.
- Navigation/Nav2.
- Vehicle control.
- AI/perception.
- Rover Gateway.
- Diagnostics.

## Taslak Topic Alanları

Kesin isimler [../10_interfaces_protocols/rover_communication_interface_v1.md](../10_interfaces_protocols/rover_communication_interface_v1.md) içinde tutulmalıdır.

Örnek alanlar:

- `/sensors/...`
- `/localization/...`
- `/mapping/...`
- `/navigation/...`
- `/vehicle/...`
- `/ai/...`
- `/system/...`

## Transform Tree

Kesin frame ağacı TBD.

Beklenen frame'ler:

- `map`
- `odom`
- `base_link`
- `lidar_link`
- `camera_link`
- `imu_link`
- `gnss_link`

