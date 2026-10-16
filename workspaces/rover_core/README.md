# Rover Core Çalışma Alanı

Ana sorumlu: Oğuzhan

Ana alanlar:

- ROS2 mimarisi ve rover bringup.
- Gazebo digital twin ana entegrasyonu.
- LiDAR, IMU, GNSS/RTK, encoder ve sensor fusion.
- SLAM, mapping, localization, Nav2 ve waypoint autonomy.
- Core 3D mapping, 2.5D traversability, bounded coverage survey, ground-detector adapter and suspected-hazard keep-out/replanning.
- Vehicle control, motor/MCU adaptörleri ve donanım entegrasyonu.
- Rover Gateway'in ROS2 tarafı ve saha entegrasyonu.

İlgili belgeler:

- [../../docs/05_autonomy/README.md](../../docs/05_autonomy/README.md)
- [../../docs/08_simulation_gazebo/README.md](../../docs/08_simulation_gazebo/README.md)
- [../../docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md](../../docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md)
- [CONTRACT_USAGE.md](CONTRACT_USAGE.md)

Gazebo profili: `oguzhan`; ayrıntılar [../../docs/08_simulation_gazebo/multi_user_profiles.md](../../docs/08_simulation_gazebo/multi_user_profiles.md) içindedir.

AI araçları önce profile/contract registry’lerini doğrular. Görev sonunda `ACTIVE_TASK.md`, `STATUS.md`, `WORKLOG.md`, gerekiyorsa `HANDOFF.md` ve cross-cutting ise proje/ADR kayıtları zorunlu olarak güncellenir.
