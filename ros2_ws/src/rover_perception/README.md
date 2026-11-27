# rover_perception

Front RGB detection and core minimum front-camera LiDAR point-cloud colorization.

Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

## Detection node (MVP I4)

`scripts/detection_node.py` (node name `perception_detector`):

| Direction | Topic | Type | QoS | Frame |
| --- | --- | --- | --- | --- |
| in | `/sensors/camera/front/image_raw` | `sensor_msgs/msg/Image` | `sensor_stream` | `camera_front_optical_frame` |
| out | `/perception/detections` | `vision_msgs/msg/Detection2DArray` | `state_reliable` | copied from the image header |

- Topic names, frame and QoS are read at start-up from the installed contract copies (`share/rover_perception/contract/`, installed from `compatibility/`); the logit → class map from the model card. Nothing is copied into the code.
- Model: RF-DETR-Nano, ONNX FP32 via onnxruntime (CPU provider in the laptop image), chosen by a **model card** (`ai/models/*.yaml`, installed to `share/rover_perception/models`). The card holds the ONNX sha256, the `model_version` / `dataset_version` labels, the ONNX logit index → `class_id` map and the measured `score_threshold`. Default `model:=finetuned` is the EXP_AI_008 fine-tune (EXP_AI_009: threshold 0.40); `model:=zeroshot` is the EXP_AI_004 COCO model (threshold 0.5) for rollback. Pre/post-processing lives in `rover_perception/rfdetr_onnx.py`, shared with `ai/eval/eval_rfdetr_onnx.py`.
- ONNX files are not in Git; get them with `bash ai/tools/fetch_models.sh` from the `ai-models-v1` pre-release (sha256-checked, see `ai/models/README.md`). The rover bringup starts this node with `sim.launch.py detections:=true` (ADR 2026-11-24). Defaults: `$IKA_DATA_ROOT/experiments/EXP_AI_009/onnx/rfdetr-nano.onnx` (finetuned) and `.../EXP_AI_004/onnx/rfdetr-nano.onnx` (zeroshot); `model_path:=` / `model_card:=` override. Start-up fails if the file's sha256 differs from the card.
- Version metadata for the Gateway: read-only parameters `model_version`, `dataset_version`, `model_sha256` on `/perception_detector` (no new topic or custom message).
- Only `person`, `car`, `truck`, `backpack` are published, with score ≥ `score_threshold` (from the card; a `score_threshold` parameter overrides it). Measured operating points: [EXP_AI_006](../../../ai/experiments/EXP_AI_006/README.md), [EXP_AI_007](../../../ai/experiments/EXP_AI_007/README.md), [EXP_AI_009](../../../ai/experiments/EXP_AI_009/README.md); internet-photo and simulation operating points, not field ones. The node never publishes MQTT and never commands the vehicle.

```bash
# inside ika-dev-ai, after colcon build of rover_perception
ros2 launch rover_perception detections.launch.py            # model:=finetuned (default) | zeroshot
ros2 param get /perception_detector model_version
```

Stale-frame policy (MVP I5): the subscription callback keeps only the newest image (`rover_perception/latest_frame.py`) and a worker thread runs inference on it; a frame replaced before processing is dropped and counted in the periodic log line. When the camera is faster than inference, detections therefore describe the newest available image instead of a queued one. Laptop observation (EXP_AI_005, CPU onnxruntime, 15 Hz 1280×720 replay): mean image age at publish ≈ 137 ms vs ≈ 410 ms for the queued I4 node, ≈ 10 Hz output. Live Gazebo run with `use_sim_time:=true`: [EXP_AI_005](../../../ai/experiments/EXP_AI_005/README.md). Not a Jetson figure.

## Colorization node (MVP I6)

`scripts/colorizer_node.py` (node name `perception_colorizer`), `ros2 launch rover_perception colorized_points.launch.py [use_sim_time:=true]`:

| Direction | Topic | Type | QoS | Frame |
| --- | --- | --- | --- | --- |
| in | `/sensors/lidar/points` | `sensor_msgs/msg/PointCloud2` | `sensor_stream` | `lidar_link` |
| in | `/sensors/camera/front/image_raw`, `/sensors/camera/front/camera_info` | `sensor_msgs/msg/Image`, `CameraInfo` | `sensor_stream` | `camera_front_optical_frame` |
| in | TF `map` ↔ `lidar_link` / `camera_front_optical_frame` | | | |
| out | `/perception/lidar/colorized_points` | `sensor_msgs/msg/PointCloud2` | `sensor_stream` | `map` |

- **Output content.** This is the owner's decision of 2026-11-07, raised with Zeynep and Oğuzhan in a HANDOFF.
  - Only the points of a scan that are visible in the front camera are published. Fields: `x, y, z` (float32, `map`) and `rgb` (float32 holding packed `0x00RRGGBB`, PCL `PointXYZRGB` layout, 16 bytes per point).
  - Points outside the field of view, occluded points and points that cannot be coloured are omitted. Full geometry is on `/mapping/points`.
- **Explicit policy.** A scan is not published, and the reason is counted in the log, when:
  - there is no `camera_info`, or it is unusable (no size, focal length ≤ 0, or a distortion model other than plumb_bob/rational_polynomial);
  - no image lies within `max_time_offset_s` (0.05 s);
  - TF is missing (`tf_unavailable`);
  - no point is visible.
- **Geometry.**
  - Each point goes lidar (scan time) → `map` → camera (image time). Rover motion between scan and image therefore does not move the colours.
  - Projection uses pinhole + `camera_info` distortion (OpenCV for non-zero coefficients).
  - Occlusion uses a 4 px cell depth test.
  - The colour is the nearest pixel.
  - The math is in `rover_perception/colorize.py`, shared with `ai/eval/eval_colorization.py`.
- **Not calibration.** In simulation the TF/intrinsics come from the URDF and Gazebo. Physical intrinsics and extrinsics are TBD (`config/calibration/*`). Measurements: [EXP_FUSION_001](../../../ai/experiments/EXP_FUSION_001/README.md).

## Tests

`colcon test --packages-select rover_perception`: unit tests of the shared pre/post-processing, the newest-frame slot, every model card and the colorization math, an in-process ROS test of the colorizer (synthetic camera/cloud/TF: frame, fields, colours, QoS and the time-offset policy), plus an in-process ROS test of the detector (once per deployed card) that publishes a dataset image and checks topic/type/frame/QoS, class ids and the read-only version parameters. A ROS test case is skipped when its ONNX model or `dataset_v0.1` is absent under `$IKA_DATA_ROOT`.

## Build note

The Python module is installed next to the script instead of with `ament_python_install_package()`, because the laptop AI image currently has pip `setuptools` 84 (pulled by torch) with Jammy `packaging` 21.3, which breaks setuptools-based builds (`canonicalize_version() got an unexpected keyword argument 'strip_trailing_zero'`).

**`--symlink-install`.** Under that option the installed scripts are symlinks into `src/`. Both scripts therefore put their own installed directory (`os.path.abspath`, which does not resolve the link) on `sys.path` before importing `rover_perception`. Without this they fail with `ModuleNotFoundError` (handoff 2026-11-23, EXP_COLOR_001). Plain `colcon build` is unaffected.
