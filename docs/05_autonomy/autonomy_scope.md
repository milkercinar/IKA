# Autonomy Scope

Otonomi sistemi, rover'ın sensörlerden aldığı verilerle çevresini anlamasını, konumunu tahmin etmesini ve hedef noktalara güvenli şekilde hareket etmesini sağlar.

## Kapsam

- LiDAR entegrasyonu.
- SLAM.
- Mapping.
- Core 3D mapping and 2.5D traversability.
- Localization.
- GNSS/RTK + IMU + LiDAR + encoder entegrasyonu.
- Sensor fusion.
- Nav2.
- Path planning.
- Obstacle avoidance.
- Waypoint autonomy.
- Bounded area coverage planning and survey-state tracking.
- Suspected-hazard keep-out, autonomous replanning and unreachable-area reporting.
- Zorlu arazi: dağlık/taşlık eğime girip çıkma, merdiven çıkma/inme, negatif engellerden (çukur, hendek, uçurum, merdiven boşluğu) kaçınma, devrilme bekçisi ([ROUGH_TERRAIN_AUTONOMY.md](ROUGH_TERRAIN_AUTONOMY.md), MVP R16).
- Vehicle control.
- Gazebo ve saha testleri.

## Geliştirme Sırası

1. Gazebo üzerinde temel rover modeli.
2. Simüle LiDAR/IMU/odometry.
3. Incremental 2D map plus core 3D map and traversability output.
4. Localization.
5. Nav2 ile hedefe gitme.
6. Obstacle avoidance.
7. Synthetic ground detector, `SurveyArea`, coverage and anomaly keep-out/replan.
7a. Zorlu arazi simülasyonu: fiziksel eğimli dünya, negatif engel haritası, ileri harita kapısı, devrilme bekçisi, merdiven kipi (R16).
8. Gerçek sensör driver entegrasyonu.
9. Inert bench/controlled-ground test.
10. Yetkili kurum gerektiren gerçek şüpheli saha değerlendirmesi yalnız ayrı izin/SOP ile.

