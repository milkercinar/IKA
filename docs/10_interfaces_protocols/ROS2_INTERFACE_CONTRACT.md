# ROS 2 Interface Contract

ROS contract version: **1.6.0**. MQTT registry version is **1.2.0**; JSON payload schema version remains **1.0.0**.

The authoritative names and types are in [ROVER_COMMUNICATION_INTERFACE_V1.md](ROVER_COMMUNICATION_INTERFACE_V1.md) and machine-readable [topic_contract.yaml](../../compatibility/topic_contract.yaml).

Rules:

- Topics: continuous sensor/state/detection streams.
- Services: bounded request/response such as save-map or fault reset.
- Actions: navigation and other long-running goals.
- Nav2 actions are preferred over invented navigation topics.
- `/cmd_vel_nav`, `/cmd_vel_teleop`, `/cmd_vel_selected`, `/cmd_vel_smoothed` and final `/cmd_vel` are exactly `geometry_msgs/msg/Twist` in Humble v1.
- Nav2 `controller_server` and `behavior_server` both publish autonomous candidate commands only on `/cmd_vel_nav`; recovery behaviors may not publish final `/cmd_vel`.
- `twist_mux` is the only `/cmd_vel_selected` publisher; Nav2 Velocity Smoother consumes that topic and alone produces `/cmd_vel_smoothed`; Nav2 Collision Monitor consumes it and is the only software publisher of final `/cmd_vel` consumed by `rover_vehicle`.
- The canonical Humble path is `rover_navigation/launch/safe_navigation.launch.py`. Direct use of upstream `nav2_bringup/navigation_launch.py` is non-compliant because its default remaps bypass this project chain.
- Canonical topic names are global absolute names. `safe_navigation.launch.py` intentionally has no `namespace` argument; developer isolation is `ROS_DOMAIN_ID` + `GZ_PARTITION`.
- In Humble, stale Collision Monitor observation data is ignored rather than guaranteed to stop the rover. `rover_vehicle` must independently gate private actuation on fresh `/cmd_vel` and `/sensors/lidar/scan`; physical motion remains blocked until that behavior is implemented and tested.
- Physical E-stop is outside ROS and must not depend on this topic chain.
- `/navigation/status` is `action_msgs/msg/GoalStatusArray`; `/vehicle/status` is `diagnostic_msgs/msg/DiagnosticArray` in v1.
- Core mapping includes 3D `/mapping/points`; `/mapping/map` and `/mapping/traversability` are 2D/2.5D Nav2 products. Raw `/sensors/lidar/points` remains authoritative sensor data and `/sensors/lidar/scan` remains the derived/native incremental 2D input. The 3D SLAM stack is GLIM 1.2.2 LiDAR-inertial mapping (ADR 2026-11-04, ROS 1.4.0; sim evidence `EXP_SLAM_003`), with Jetson and field performance still to be measured. `/glim_ros/*` is a private implementation namespace; only `lio_map_bridge` consumes it and alone publishes `map -> odom` and `/localization/pose`; `map_projection` publishes the live `/mapping/points`, `/mapping/map` and `/mapping/traversability`. `/sensors/lidar/scan` is a level `base_link` slice of the cloud after `lidar_self_filter` removes the rover's own body and front module (private `/lidar_self_filter/*`, consumed only by `pointcloud_to_laserscan`; ADR 2026-11-07 R7).
- Core minimum RGB–LiDAR output is `/perception/lidar/colorized_points` in `map`, produced from the front camera with calibrated TF/time. Out-of-FOV points may remain uncolored; additional camera frames/topics require ADR.
- ROS 1.6.0 (ADR 2026-12-06): the R17 hemisphere cameras publish `/sensors/camera/{left,right}/{image_raw,camera_info}` (`sensor_stream`) in `camera_{left,right}_optical_frame`, children of `lidar_link` through the calibration-file transform. Only the physical driver publishes them; Gazebo keeps the private `/sim/r17/cam/*` cube faces and parity comes from the colorizer reading both inputs. Any further camera id still needs an ADR.
- Mine-aware survey uses `/sensors/ground_detector/reading`, `/perception/ground_anomalies`, `/mapping/survey_state`, `/mapping/hazard_zones`, `/navigation/survey_route`, `/mission/survey_status` and `rover_interfaces/action/SurveyArea` exactly as registered. `rover_hazard` turns `/mapping/hazard_zones` into the Nav2 KeepoutFilter mask and filter info under the private `/rover_hazard/*` namespace (only the Nav2 costmaps consume it; ADR 2026-11-22 R14 Dilim 1, no version change). The custom messages are justified because standard messages do not represent the required evidence states/uncertainty without semantic abuse.
- `scanned_no_indication` is not safe/cleared; `suspected_hazard` is not a confirmed mine. Fake/Gazebo/Physical adapters keep these semantics.
- Standard ROS messages are preferred; custom messages require ADR.
- Gazebo Fortress plugins and physical drivers normalize their sources to the same canonical ROS 2 topics. The Ground Station Fake Rover emulates the MQTT/Gateway boundary and does not require ROS; all three modes still share the outward MQTT/schema contract.
- Sensor Data QoS is used for high-rate sensor streams; reliable/transient choices must follow [qos_profiles.yaml](../../compatibility/qos_profiles.yaml).
- No node may publish an alternate alias as a second de facto contract without an ADR and deprecation plan.
- Gateway v1 is a Python 3.10 `rclpy` + MQTT/JSON-Schema adapter because only bounded state/events cross the boundary; LiDAR/video never traverse it. Reimplementation requires parity tests, not schema changes.
