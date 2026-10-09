# AI / Perception Contract Usage

## Inputs

| Topic | Type | Frame | QoS |
| --- | --- | --- | --- |
| `/sensors/camera/front/image_raw` | `sensor_msgs/msg/Image` | `camera_front_optical_frame` | `sensor_stream` |
| `/sensors/camera/front/camera_info` | `sensor_msgs/msg/CameraInfo` | `camera_front_optical_frame` | `sensor_stream` |

## Output

| Topic | Type | QoS | Owner after publication |
| --- | --- | --- | --- |
| `/perception/detections` | `vision_msgs/msg/Detection2DArray` | `state_reliable` | Rover Gateway translates to MQTT |

Do not publish legacy `/ai/*`, MQTT from the model node or custom boxes. Model/dataset/config versions are required in experiment records and the external detections representation. The optional colorized-cloud topic is inactive until the advanced-goal gate.

## Packages and Files

Work in `rover_perception`; dataset definitions follow `docs/06_ai_perception/DATASET_STANDARD.md`. Read topic/QoS/frame registries rather than copying names into new constants. Target deployment uses a JetPack-compatible ARM64 image, not the laptop AI image.

## Memory Update

Every task identifies İlker or Baran, then closes with `ACTIVE_TASK`, `STATUS`, appended `WORKLOG`, applicable `HANDOFF`, dataset/model/config/metric evidence, unresolved TBD and one next step. The feature is not team-shared until tested, merged and pushed to `origin/develop`; record that commit and never target `main` for daily AI work.
