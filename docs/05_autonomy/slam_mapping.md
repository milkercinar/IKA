# SLAM and Mapping

Input boundary: the single canonical 4D/3D LiDAR, IMU and localization odometry. Output may be `/mapping/map` for a selected 2D stack and/or `/mapping/points` for selected 3D mapping; algorithm and primary output remain TBD.

Selection criteria: Humble support, tracked outdoor environment, compute load, map persistence, Nav2 integration and measurable consistency. Gazebo and physical drivers preserve the same point/frame/time contract. Experiments use `EXP_SLAM_###`.

