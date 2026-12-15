# Visual perception: sim / real profile keys (input to P1 / P2)

**Status: proposal, 2026-12-03.** Owner Mustafa İlker Çınar; written with ekip.

**Context.**
- This is the AI side of the platform-profile design in [PLATFORM_PROFILES.md](../04_software/PLATFORM_PROFILES.md).
- Oğuzhan (2026-12-03): "algılama ayarları da aynı yapıya girsin … Bana algılama tarafında hangi düğümler olduğunu ve her birinin hangi anahtarları sim/real'de farklı alacağını bir liste olarak at."
- Rover Core builds the skeleton (`config/platform/` + `core.launch.py`) in P1. AI moves its values into it once the skeleton exists.
- Nothing here is implemented yet, and no contract changes (ROS 1.5.0, MQTT 1.1.0, payload 1.0.0).

## Rules agreed with Rover Core (2026-12-03)

- **Three layers:**
  - `common/` holds platform-independent algorithm settings;
  - `sim/` holds today's values;
  - `real/` holds the same keys.
- **Real profile values.** Every real value is a measurement with a source label (`measured:<experiment>`, `datasheet:<document>`, `cad:<revision>`) or `TBD`. A simulation value is never allowed in `real/`.
- **TBD gate.** If a threshold or a calibration is `TBD` on the real platform, the node publishes **no** detections or colored points and states why. This is the same rule as the vehicle's motion gate.
- **Model files stay out of config.** Config holds only the model card path and version. The ONNX file comes from an `ai-models-*` pre-release, checked against the card's sha256 (`ai/tools/fetch_models.sh`).

## Nodes and keys

### 1. `perception_detector` (`rover_perception/scripts/detection_node.py`)

| Key | Layer | sim | real | Note |
| --- | --- | --- | --- | --- |
| `model_card_file` | platform | `ai/models/rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml` (`measured:EXP_AI_009`) | `TBD`: a model trained and measured on real camera data (W12–W13) | The card carries `model_version`, `dataset_version`, ONNX sha256 and the logit → class map |
| `score_threshold` | platform | `0.40` (`measured:EXP_AI_009`, chosen on validation sets only) | `TBD` (`measured:<EXP on real data>`) | Today it defaults to the card's value; the profile states it explicitly |
| `execution_provider` (new) | platform | `CPUExecutionProvider` (laptop; `measured:EXP_AI_004`) | `TBD` (`measured:<I7 Jetson experiment>`: TensorRT or CUDA) | Today it is hard-coded to CPU in `rfdetr_onnx.py`. The TensorRT engine is built on the Jetson itself |
| `max_detections` | common | `100` | — | Output cap |
| `num_select` | common | `300` | — | RF-DETR post-processing; it belongs to the model architecture, not the platform |
| class list | common, via the card | `person`, `car`, `truck`, `backpack` | — | Published classes = the card's logit → class map; adding a class (I12) means a new card |

Unchanged and outside the profile:
- topic, frame and QoS (from `compatibility/topic_contract.yaml` and `qos_profiles.yaml`);
- the read-only `model_version`, `dataset_version` and `model_sha256` parameters (from the card).

### 2. `perception_colorizer` (`rover_perception/scripts/colorizer_node.py`)

| Key | Layer | sim | real | Note |
| --- | --- | --- | --- | --- |
| `max_time_offset_s` | platform | `0.05` (`sim_placeholder`; behaviour recorded in EXP_FUSION_001/003/004) | `TBD` (`measured:<sync experiment>`) | Depends on how the real camera and LiDAR are time-synchronised |
| `min_depth_m` | common | `0.1` | — | Projection guard |
| `occlusion_cell_px`, `occlusion_tolerance_m`, `occlusion_tolerance_rel` | common | `4`, `0.2`, `0.05` | — | Occlusion test. Move them to platform if the real LiDAR density differs from the Airy 96 simulation profile |
| `tf_timeout_s` | common | `0.1` | — | |
| **camera intrinsics** | platform, not a node parameter | from Gazebo `camera_info` | `config/calibration/camera_front_intrinsics.yaml` (all `TBD`; `measured:<W12 calibration>`) | The node reads `camera_info`. On the real platform the camera driver publishes it from the calibration file and must not publish it while that file is `TBD`. The colorizer already refuses a missing or unusable `camera_info` |
| **LiDAR ↔ camera extrinsics** | platform (`platform.yaml` sensor transforms, Rover Core) | URDF (`rover_description`, `sim_placeholder` / `cad:`) | `config/calibration/lidar_camera_extrinsics.yaml` (all `TBD`; `measured:<W12 calibration>`) | The node uses TF. Accuracy needed: below 1° and 5 cm (EXP_FUSION_001) |

### 3. R11 translation `rover_gateway/detections.py`

No platform keys. Image size comes from `camera_info` and versions from the detector's read-only parameters.

### 4. `perception_ground_anomaly` (Hat B, Baran; PR #47 open)

Keys such as `signal_threshold`, `min_signal_quality`, `eps_m`, `min_samples` and `min_uncertainty_m` depend on the real detector head (TBD in `docs/03_hardware/GROUND_DETECTOR_REQUIREMENTS.md`). **Baran lists them himself**; this note only flags that the node exists.

## TBD gate on the real platform: proposed behaviour

The contract has no diagnostics topic, so the reason is stated without a new topic:
- **The node starts.** A start failure would hide the reason.
- **It publishes nothing** on `/perception/detections` or `/perception/lidar/colorized_points`.
- **It logs the reason once at start** and then every 30 s, for example "score_threshold TBD in real profile".
- **It sets a read-only parameter `profile_status`.** The value is `ok`, or `blocked: <key> TBD`, in the same way as `model_version`, so the Gateway or an operator tool can read it.

To be implemented after P1, with unit tests: sim values pass; any `TBD` blocks.

## For the P2 validator (key parity)

`config/platform/sim/overrides/{perception_detector,perception_colorizer}.yaml` and their `real/` counterparts carry exactly the keys marked "platform" above:
- `perception_detector`: `model_card_file`, `score_threshold`, `execution_provider`;
- `perception_colorizer`: `max_time_offset_s`.

Camera intrinsics and extrinsics are checked through `config/calibration/*` and `platform.yaml`.
