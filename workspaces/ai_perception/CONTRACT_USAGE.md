# AI / Perception Contract Usage

## Current Input Reality

Current mode is `SIMULATION_ONLY`. There is no project camera, Jetson, LiDAR or other physical hardware and no accepted exact BOM. The topics below are supplied by Gazebo/replay/test adapters for now. Target hardware classes are future requirements, not Oğuzhan-completed selections or inventory. This state changes only through `docs/03_hardware/CURRENT_HARDWARE_STATE.md`.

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

Work in `rover_perception`; dataset definitions follow `docs/06_ai_perception/DATASET_STANDARD.md`. Read topic/QoS/frame registries rather than copying names into new constants. Future target deployment uses a JetPack-compatible ARM64 image, not the laptop AI image; until a board is received and verified, all results are generic laptop/container or simulation/replay results.

## Memory Update

Every task identifies İlker or Muhammed Ali as the actual human owner, then closes with `ACTIVE_TASK`, `STATUS`, appended `WORKLOG`, applicable `HANDOFF`, and a newest-first entry resolved through `people/registry.yaml`: `people/mustafa_ilker_cinar/AI_WORKLOG.md` or `people/muhammed_ali_tastan/AI_WORKLOG.md`. Use the logs separately; update both only for real joint ownership. Baran is a Ground Station owner and does not receive new AI/Perception task records. Include AI tool vs owner, dataset/model/config/metric evidence, files, tests/not-run tests, unresolved TBD and one next step. The feature is not team-shared until tested, merged and pushed to `origin/develop`; record that commit and never target `main` for daily AI work.
