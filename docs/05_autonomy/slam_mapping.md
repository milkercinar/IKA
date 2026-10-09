# SLAM and Mapping

Core input boundary: raw single 4D/3D LiDAR on `/sensors/lidar/points`, canonical derived/native `/sensors/lidar/scan`, IMU and `/localization/odometry`. The frozen first navigation stack is 2D SLAM Toolbox producing `/mapping/map` for Nav2. Raw point cloud remains available; optional 3D mapping may later produce `/mapping/points` without replacing the core 2D map.

The exact PointCloud2-to-LaserScan projection/filter parameters remain TBD until the LiDAR model, mount and terrain requirements are selected. Mapping and SLAM-localization modes give SLAM Toolbox sole `map -> odom` ownership. A future outdoor GNSS global mode must disable that TF before a global filter owns it.

Selection/tuning criteria: Humble support, tracked outdoor environment, compute load, map persistence, Nav2 integration and measurable consistency. Gazebo and physical drivers preserve the same point/frame/time contract. Experiments use `EXP_SLAM_###`.
