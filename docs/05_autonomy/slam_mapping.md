# SLAM and Mapping

Core input boundary: raw single 4D/3D LiDAR on `/sensors/lidar/points`, canonical derived/native `/sensors/lidar/scan`, IMU and `/localization/odometry`. Core project output now includes a 3D `map`-frame product on `/mapping/points`. Since ROS 1.4.0 the 3D mapper is GLIM LiDAR-inertial mapping and `/mapping/map` is a projection of its map; a 2.5D `/mapping/traversability` product feeds Nav2 while preserving terrain evidence outside the occupancy raster.

`/sensors/lidar/scan` is a level `base_link` slice for Collision Monitor and the vehicle freshness interlock (`rover_navigation/config/scan_projection.yaml`, simulation values). Mapping and SLAM-localization modes give `lio_map_bridge` sole `map -> odom` ownership. A future outdoor GNSS global mode must disable that TF before a global filter owns it.

The 3D SLAM package is GLIM 1.2.2 (ADR 2026-11-04, `EXP_SLAM_003`); with the dome-forward Airy candidate mount the ground band is excluded from LiDAR odometry registration. Jetson performance and field behaviour remain to be measured. Selection/tuning criteria: Humble support, tracked outdoor environment, compute load, loop closure, map persistence, 2.5D/Nav2 integration and measurable consistency. Gazebo and physical drivers preserve the same point/frame/time contract. Experiments use `EXP_SLAM_###`; survey coverage uses `EXP_SURVEY_###`.
