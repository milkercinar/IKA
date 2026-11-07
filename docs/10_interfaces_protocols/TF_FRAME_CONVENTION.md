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
        ├── camera_front_link
        │   └── camera_front_optical_frame
        ├── ground_detector_link
        ├── left_track
        └── right_track
```

- In `mapping` and `slam_localization` modes, `lio_map_bridge` (GLIM LiDAR-inertial pose × inverse EKF `odom -> base_link`) is the only `map -> odom` publisher (ROS 1.4.0). GLIM's own `map -> odom -> imu` TF is remapped to the private `/glim_ros/tf` with `glim_*` frame names and never reaches `/tf`.
- In the future `outdoor_gnss_global` mode, the `robot_localization` global filter may be the only `map -> odom` publisher and `lio_map_bridge` TF publication must be disabled. These modes are mutually exclusive.
- The `robot_localization` local EKF is the only `odom -> base_link` publisher in all integrated modes. Wheel/sim odometry is an input and must not publish a competing TF.
- `robot_state_publisher`/URDF owns fixed sensor transforms.
- `left_track`/`right_track` are structural rigid track links for Gazebo `TrackedVehicle` (ADR 2026-10-09). They are static, owned by `robot_state_publisher`, and are not sensor or consumer-facing frames.
- A transform has exactly one publisher.
- Timestamp and frame IDs must be valid; static transforms are not guessed.
- Surround/top camera frames are not current architecture.
- Real mount translations/rotations remain TBD until CAD/measurement; use explicit simulation-only values in simulation config and never present them as physical calibration.
- `ground_detector_link` is the single logical v1 head origin. Its simulation transform is a generic placeholder; physical transform, scan footprint and head count require accepted hardware/CAD/measurement. Additional head frames require an ADR and synchronized contract update.

Every `nav_msgs/msg/Odometry` contract also sets `header.frame_id=odom` and `child_frame_id=base_link` unless an accepted ADR creates a different explicit frame. Mode launch tests must fail when a TF edge has zero or multiple active publishers.
