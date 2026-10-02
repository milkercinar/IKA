# TF Frame Convention

Status: Frozen under Interface v1.

## Axes

ROS REP-103 body convention: +X forward, +Y left, +Z up. Optical frame follows ROS optical convention (+Z forward, +X right, +Y down).

## Tree

```text
map
└── odom
    └── base_link
        ├── lidar_link
        ├── imu_link
        ├── gnss_link
        └── camera_front_link
            └── camera_front_optical_frame
```

- SLAM/localization owns `map -> odom`.
- State estimator/odometry owns `odom -> base_link`.
- `robot_state_publisher`/URDF owns fixed sensor transforms.
- A transform has exactly one publisher.
- Timestamp and frame IDs must be valid; static transforms are not guessed.
- Surround/top camera frames are not current architecture.
- Real mount translations/rotations remain TBD until CAD/measurement; use explicit simulation-only values in simulation config and never present them as physical calibration.

