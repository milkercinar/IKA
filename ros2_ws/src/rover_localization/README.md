# rover_localization

GNSS/RTK, IMU and encoder odometry fusion boundary.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Local `robot_localization` EKF exclusively owns `odom -> base_link`. SLAM Toolbox owns `map -> odom` in mapping/SLAM-localization modes. A future GNSS-global filter may own that edge only in a mutually exclusive launch mode with SLAM TF disabled.
