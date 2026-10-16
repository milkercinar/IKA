# SLAM and Mapping

Core input boundary: raw single 4D/3D LiDAR on `/sensors/lidar/points`, canonical derived/native `/sensors/lidar/scan`, IMU and `/localization/odometry`. Core project output now includes a 3D `map`-frame product on `/mapping/points`. The first incremental navigation stack may still use 2D SLAM Toolbox `/mapping/map`; a 2.5D `/mapping/traversability` product feeds Nav2 while preserving terrain evidence outside the occupancy raster.

The exact PointCloud2-to-LaserScan projection/filter parameters remain TBD until the LiDAR model, mount and terrain requirements are selected. Mapping and SLAM-localization modes give SLAM Toolbox sole `map -> odom` ownership. A future outdoor GNSS global mode must disable that TF before a global filter owns it.

The exact 3D SLAM package is deliberately TBD until LiDAR/compute benchmarks. Selection/tuning criteria: Humble support, tracked outdoor environment, compute load, loop closure, map persistence, 2.5D/Nav2 integration and measurable consistency. Gazebo and physical drivers preserve the same point/frame/time contract. Experiments use `EXP_SLAM_###`; survey coverage uses `EXP_SURVEY_###`.
