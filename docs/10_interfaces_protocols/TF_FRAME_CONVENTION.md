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
        │   ├── camera_left_link  → camera_left_optical_frame   (ROS 1.6.0, from calibration file)
        │   └── camera_right_link → camera_right_optical_frame  (ROS 1.6.0, from calibration file)
        ├── imu_link
        ├── gnss_link
        ├── camera_front_link
        │   └── camera_front_optical_frame
        ├── ground_detector_link
        ├── left_track
        ├── right_track
        └── base_footprint   (ROS 1.5.0: derived, level, on the ground)
```

- In `mapping` and `slam_localization` modes, `lio_map_bridge` (GLIM LiDAR-inertial pose × inverse EKF `odom -> base_link`) is the only `map -> odom` publisher (ROS 1.4.0). GLIM's own `map -> odom -> imu` TF is remapped to the private `/glim_ros/tf` with `glim_*` frame names and never reaches `/tf`.
- In the future `outdoor_gnss_global` mode, the `robot_localization` global filter may be the only `map -> odom` publisher and `lio_map_bridge` TF publication must be disabled. These modes are mutually exclusive.
- The `robot_localization` local EKF is the only `odom -> base_link` publisher in all integrated modes. Wheel/sim odometry is an input and must not publish a competing TF.
- `robot_state_publisher`/URDF owns fixed sensor transforms.
- R17 hemisphere cameras (ROS 1.6.0, ADR 2026-12-06): `camera_left_link` and `camera_right_link` hang from `lidar_link`; their transform `T_lidar_cam` comes from the platform calibration file (`ika_hemisphere_calibration_v0`), not the URDF, and `rover_colorization`'s `hemisphere_tf.py` publishes it as static TF (parameter `calibration_file`; any camera id other than `left`/`right` is refused). The optical frames follow the optical convention above. A mount change needs a new calibration, not a rebuild.
- `base_footprint` (ROS 1.5.0, ADR 2026-12-01, REP-120): `base_link`'s ground point (`base_link_height_above_ground_m` down along gravity) with roll and pitch removed; x along the heading, z up. Owner `base_footprint_publisher` (rover_localization, launched with the local EKF in every mode), from the EKF orientation; never a second `odom`/`base_link` publisher. Nav2's `robot_base_frame` (costmaps, controller, behaviors, BT navigator): plans and goals live at z = 0 in `map`, and measured in a tilted `base_link` high on a hill their horizontal distances came out 0.15-0.6 m short (EXP_ROBUST_002). Sensor data keep their own frames; the footprint polygon is the same horizontal shape.
- GNSS (ROS 1.5.0): in `mapping` and `slam_localization` `lio_map_bridge` uses `/sensors/gnss/fix` to bound GLIM's drift (an east/north -> map alignment, then a map-frame offset added to `map -> odom`); it remains the only `map -> odom` publisher and no WGS84 georeference is claimed.
- `left_track`/`right_track` are structural rigid track links for Gazebo `TrackedVehicle` (ADR 2026-10-09). They are static, owned by `robot_state_publisher`, and are not sensor or consumer-facing frames.
- A transform has exactly one publisher.
- Timestamp and frame IDs must be valid; static transforms are not guessed.
- Surround/top camera frames are not current architecture.
- Real mount translations/rotations remain TBD until CAD/measurement; use explicit simulation-only values in simulation config and never present them as physical calibration.
- `ground_detector_link` is the single logical v1 head origin. Its simulation transform is a generic placeholder; physical transform, scan footprint and head count require accepted hardware/CAD/measurement. Additional head frames require an ADR and synchronized contract update.

Every `nav_msgs/msg/Odometry` contract also sets `header.frame_id=odom` and `child_frame_id=base_link` unless an accepted ADR creates a different explicit frame. Mode launch tests must fail when a TF edge has zero or multiple active publishers.
