# rover_perception

Front RGB detection and (later) core minimum LiDAR point-cloud colorization.

Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

## Detection node (MVP I4)

`scripts/detection_node.py` (node name `perception_detector`):

| Direction | Topic | Type | QoS | Frame |
| --- | --- | --- | --- | --- |
| in | `/sensors/camera/front/image_raw` | `sensor_msgs/msg/Image` | `sensor_stream` | `camera_front_optical_frame` |
| out | `/perception/detections` | `vision_msgs/msg/Detection2DArray` | `state_reliable` | copied from the image header |

- Topic names, frame and QoS are read at start-up from the installed contract copies (`share/rover_perception/contract/`, installed from `compatibility/`); the dataset class map from `ai/datasets/dataset_v0.1/metadata/classes.yaml`. Nothing is copied into the code.
- Model: RF-DETR-Nano COCO, ONNX FP32 via onnxruntime (CPU provider in the laptop image). Pre/post-processing lives in `rover_perception/rfdetr_onnx.py`, shared with `ai/eval/eval_rfdetr_onnx.py`; equivalence with PyTorch is recorded in `ai/experiments/EXP_AI_004`.
- The ONNX file is not in Git. `model_path` defaults to `$IKA_DATA_ROOT/experiments/EXP_AI_004/onnx/rfdetr-nano.onnx`; start-up fails if its sha256 differs from `expected_model_sha256` in `config/detection_node.yaml`.
- Version metadata for the Gateway: read-only parameters `model_version`, `dataset_version`, `model_sha256` on `/perception_detector` (no new topic or custom message).
- Only `person`, `car`, `truck`, `backpack` are published, with score ≥ `score_threshold` (0.5). On `dataset_v0.1` test this gives micro precision 0.93 / recall 0.59 ([EXP_AI_006](../../../ai/experiments/EXP_AI_006/README.md)); that is an internet-photo operating point, not a field one. The node never publishes MQTT and never commands the vehicle.

```bash
# inside ika-dev-ai, after colcon build of rover_perception
ros2 launch rover_perception detections.launch.py model_path:=/data/ika/experiments/EXP_AI_004/onnx/rfdetr-nano.onnx
ros2 param get /perception_detector model_version
```

Stale-frame policy (MVP I5): the subscription callback keeps only the newest image (`rover_perception/latest_frame.py`) and a worker thread runs inference on it; a frame replaced before processing is dropped and counted in the periodic log line. When the camera is faster than inference, detections therefore describe the newest available image instead of a queued one. Laptop observation (EXP_AI_005, CPU onnxruntime, 15 Hz 1280×720 replay): mean image age at publish ≈ 137 ms vs ≈ 410 ms for the queued I4 node, ≈ 10 Hz output. Live Gazebo run with `use_sim_time:=true`: [EXP_AI_005](../../../ai/experiments/EXP_AI_005/README.md). Not a Jetson figure.

## Tests

`colcon test --packages-select rover_perception`: unit tests of the shared pre/post-processing, plus an in-process ROS test that publishes a dataset image and checks topic/type/frame/QoS, class ids and the read-only version parameters. The ROS test is skipped when the ONNX model or `dataset_v0.1` is absent under `$IKA_DATA_ROOT`.

## Build note

The Python module is installed next to the script instead of with `ament_python_install_package()`, because the laptop AI image currently has pip `setuptools` 84 (pulled by torch) with Jammy `packaging` 21.3, which breaks setuptools-based builds (`canonicalize_version() got an unexpected keyword argument 'strip_trailing_zero'`).
