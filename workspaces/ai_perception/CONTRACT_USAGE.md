# AI / Perception Contract Usage

TURAN çoklu RGB/panorama hedefi [sensör tasarımı](../../docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md) içindedir. Aşağıdaki tek ön kamera topic'leri aktif sözleşmedir; ek kamera frame/topic'leri, stitching ve semantic fusion henüz implementasyon değildir. İlker/Baran ölçülen FoV/örtüşme, calibration ve Jetson yük gereksinimini Oğuzhan/Mechanical/Ground'a handoff eder; ROS contract değişimini tek başına yapmaz.

## Current Input Reality

Authority: `docs/03_hardware/CURRENT_HARDWARE_STATE.md`.

Current mode is simulation-primary physical pre-integration. Jetson Orin NX 16 GB is reported present but deployment state is unverified; camera, LiDAR and detector are absent. Inputs below are supplied by Gazebo/replay/test adapters until accepted sensor hardware exists.

## Inputs

| Topic | Type | Frame | QoS |
| --- | --- | --- | --- |
| `/sensors/camera/front/image_raw` | `sensor_msgs/msg/Image` | `camera_front_optical_frame` | `sensor_stream` |
| `/sensors/camera/front/camera_info` | `sensor_msgs/msg/CameraInfo` | `camera_front_optical_frame` | `sensor_stream` |
| `/sensors/lidar/points` | `sensor_msgs/msg/PointCloud2` | `lidar_link` | `sensor_stream` |
| `/sensors/ground_detector/reading` | `rover_interfaces/msg/GroundDetectorReading` | `ground_detector_link` | `sensor_stream` |
| `/localization/pose` + TF | canonical pose/TF | `map` | `state_reliable` |

## Output

| Topic | Type | QoS | Owner after publication |
| --- | --- | --- | --- |
| `/perception/detections` | `vision_msgs/msg/Detection2DArray` | `state_reliable` | Rover Gateway translates to MQTT |
| `/perception/ground_anomalies` | `rover_interfaces/msg/GroundAnomalyArray` | `state_reliable` | Rover Core applies keep-out; Gateway translates bounded events |
| `/perception/lidar/colorized_points` | `sensor_msgs/msg/PointCloud2` | `sensor_stream` | Ground/Rover Core consume through selected non-MQTT transport |

Do not publish legacy `/ai/*`, MQTT from the model node or custom boxes. Model/dataset/config/normalization versions are required. Preserve evidence; do not call anomalies confirmed mines, declare no-signal ground safe/cleared, assign authority-confirmed states or command the vehicle. Minimum front-camera colorization is core; extra camera coverage/semantic enrichment is ADR-gated.

## Packages and Files

Work in `rover_perception`; dataset definitions follow `docs/06_ai_perception/DATASET_STANDARD.md`. Read registries rather than copying names. Target Jetson deployment uses a JetPack-compatible ARM64 image, not the laptop AI image; no Jetson result is claimed until carrier/image/power/cooling and benchmark conditions are verified.

## Memory Update

Every task identifies İlker or Baran as the actual human owner, then closes with `ACTIVE_TASK`, `STATUS`, appended `WORKLOG`, applicable `HANDOFF`, and a newest-first entry resolved through `people/registry.yaml`: `people/mustafa_ilker_cinar/AI_WORKLOG.md` or `people/baran_azabagaoglu/AI_WORKLOG.md`. Use the logs separately; update both only for real joint ownership. Include AI tool vs owner, dataset/model/config/metric evidence, files, tests/not-run tests, unresolved TBD and one next step. The feature is not team-shared until tested, merged and pushed to `origin/develop`; record that commit and never target `main` for daily AI work.
