# AI / Perception metrics report — W09 draft (visual line)

**Status: DRAFT, 2026-11-26.** This draft covers the visual line (front-camera detection, colorized cloud, detection position) owned by Mustafa İlker Çınar. The ground-anomaly line (Baran Azabağaoğlu, `EXP_GROUND_*`) reports separately.

The W09 deliverable in `deadlines.pdf` is "deliver the EXP_AI and EXP_FUSION metrics together with the release candidate". **No release-candidate commit has been chosen yet**: choosing it and promoting it to `main` is Oğuzhan Elmas's decision (`docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`). When the candidate is chosen, this report gets its commit and the re-runs listed in [What is still needed for W09](#what-is-still-needed-for-w09).

**Limits that apply to every number below:**
- All results come from simulation (Gazebo) or internet photos (COCO 2017), measured on one laptop (RTX 3050 Ti GPU, i7-11800H CPU).
- No real camera, no field data, no Jetson.
- Detections are operator information. They never command the vehicle: obstacle avoidance and stopping use the LiDAR, through Nav2 and the safety layer.

## 1. What the visual line delivers

| Output | Type / frame | Producer | Consumer |
| --- | --- | --- | --- |
| `/perception/detections` | `vision_msgs/Detection2DArray`, `camera_front_optical_frame` | `perception_detector` (RF-DETR-Nano, ONNX) | Gateway → MQTT `perception/detections` 1.0.0 → Ground Station panel |
| `/perception/lidar/colorized_points` | `PointCloud2` `x,y,z,rgb`, `map` | `perception_colorizer` | Ground Station 3D view (transport TBD), RViz |
| Detection → MQTT translation | `rover_gateway/detections.py` | AI part of R11 (PR #36) | Gateway (wiring by Rover Core) |

The rover bringup starts both nodes on request (`sim.launch.py detections:=true colorized_points:=true`).

## 2. Deployed model and data versions

| Item | Value | Source |
| --- | --- | --- |
| Model | RF-DETR-Nano, fine-tuned, ONNX FP32 | [model card](../../ai/models/rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml) |
| `model_version` | `rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2` | read-only node parameter |
| `dataset_version` | `dataset_v0.2+dataset_v0.1` (Gazebo renders + licence-filtered COCO 2017 subset) | [EXP_AI_008](../../ai/experiments/EXP_AI_008/README.md) |
| ONNX sha256 | `3d5ab2c911571fc2…` | pre-release [`ai-models-v1`](https://github.com/oguzhanelmas0/IKA/releases/tag/ai-models-v1) |
| Classes | `person`, `car`, `truck`, `backpack` (backpack = harmless marker object; no mine or explosive class) | model card |
| Score threshold | 0.40, chosen on validation sets only | [EXP_AI_009](../../ai/experiments/EXP_AI_009/README.md) |
| Rollback | zero-shot COCO model, `model:=zeroshot`, threshold 0.5 | [EXP_AI_004](../../ai/experiments/EXP_AI_004/README.md) |

## 3. Results

### 3.1 Choosing and preparing the detector

| Question | Result | Record |
| --- | --- | --- |
| Which detector? (4 classes, `dataset_v0.1` photo test) | Faster R-CNN AP 0.273, YOLOX-S 0.363, **RF-DETR-N 0.404** (selected; also the best on backpack: 0.223) | [EXP_AI_001](../../ai/experiments/EXP_AI_001/README.md), [EXP_AI_002](../../ai/experiments/EXP_AI_002/README.md) |
| Does fine-tuning on photos help? | **No**: AP 0.404 → 0.391; the validation curve shows over-fitting. Recorded as a negative result. | [EXP_AI_003](../../ai/experiments/EXP_AI_003/README.md) |
| Is the ONNX export equivalent? | **Yes**: AP 0.4044 both ways; all 1037 detections matched (IoU ≥ 0.9997) | [EXP_AI_004](../../ai/experiments/EXP_AI_004/README.md) |
| Inference time (laptop, per image) | GPU PyTorch 17 ms; CPU onnxruntime 77–90 ms. Not a Jetson figure. | EXP_AI_004 |

### 3.2 From photos to the simulated rover camera

| Question | Result | Record |
| --- | --- | --- |
| Does the node run on the live Gazebo camera? | Yes. With the newest-frame policy, mean image age fell from ≈ 410 ms to ≈ 137 ms at about 10 Hz output. | [EXP_AI_005](../../ai/experiments/EXP_AI_005/README.md) |
| How good is the photo model on rover-view renders (`dataset_v0.2`, held-out models)? | AP 0.608, but **backpack recall only 0.18** at 0.5 | [EXP_AI_007](../../ai/experiments/EXP_AI_007/README.md) |
| Does fine-tuning on our renders fix it? (3 criteria fixed before training) | **3/3 pass**: v0.2 test AP 0.607 → 0.681; backpack AP 0.392 → 0.712; photo AP 0.404 → 0.391 (within the −0.02 allowance). Backpack recall 0.18 → 0.90. Cost: vehicle precision fell (truck 0.97 → 0.67). | [EXP_AI_008](../../ai/experiments/EXP_AI_008/README.md) |
| Is the deployed model equivalent, and which threshold? (4 rules fixed before) | **4/4 pass**: ONNX AP 0.6803 vs 0.6808; threshold 0.40 chosen on validation sets only; live Gazebo 436/436 frames with person and backpack | [EXP_AI_009](../../ai/experiments/EXP_AI_009/README.md) |
| Test precision/recall at 0.40 (ONNX) | Simulated test: micro P/R/F1 0.833/0.833/0.833 (person 0.930/0.859, backpack 1.000/0.918). Photo test: 0.849/0.659/0.742. | EXP_AI_009 |

### 3.3 Detections and LiDAR in one 3D scene

| Question | Result | Record |
| --- | --- | --- |
| Do coloured LiDAR points land on the right pixels? | Red reference box recall **0.993**, mean reprojection 0.009 px with simulation TF | [EXP_FUSION_001](../../ai/experiments/EXP_FUSION_001/README.md) |
| What calibration accuracy does the real rover need? | 1° or 5 cm of error → about 97 % recall and up to 14 px shift; 2° or 10 cm → about 94.5 %. Requirement for hardware: **below 1° and 5 cm**. | EXP_FUSION_001 |
| Can a detection be given a 3D position from the LiDAR? (3 targets fixed before) | **3/3 pass**: 283/283 detections supported. Horizontal error median 0.154 m, p95 0.175 m. The error is a constant front-surface offset. Not published yet; this needs an ADR (deferred by Rover Core until after R11). | [EXP_FUSION_002](../../ai/experiments/EXP_FUSION_002/README.md) |

### 3.4 While the rover moves (all targets fixed before recording)

| Condition (ground truth) | Detection recall | Position error median | Red-box colour recall | Record |
| --- | --- | --- | --- | --- |
| Static control | 1.000 | 0.15–0.16 m | 0.997 | [EXP_FUSION_003](../../ai/experiments/EXP_FUSION_003/README.md) V0 |
| Straight 0.27 m/s | 1.000 | 0.16 m | 0.994 | EXP_FUSION_003 V1 |
| Straight 0.54 m/s | 1.000 | 0.16 m | 0.996 | EXP_FUSION_003 V2 |
| Turning 0.46 rad/s | 1.000 | 0.13–0.16 m | 0.995 | [EXP_FUSION_004](../../ai/experiments/EXP_FUSION_004/README.md) T1 |
| Turning 0.93 rad/s | 1.000 (*not enough data*: 13 and 18 eligible scans, < 20) | 0.13–0.16 m | 0.996 | EXP_FUSION_004 T2 |

**Pre-registered targets.**
- EXP_FUSION_003: 20 of 21 pass. The failure was a scenario fault: the red box was never in view while turning. EXP_FUSION_004 then measured colorization while turning, and it passed.
- EXP_FUSION_004: T1 7 of 8 pass. T2: 5 pass and 2 "not enough data".
- The false-alarm target (≤ 1 per 100 scans) **failed in both runs** under its pre-registered definition (2.9 and 2.6 per 100 scans).

**What the false alarms were.** A check made after the counts were seen found that all 18 counted false alarms were real people or backpacks partly outside the image at its edge. Across 560 scans there was **no detection of an object that was not there**. The definition, not the detector, failed; the result stays "failed".

### 3.5 Known weakness (exploratory, not pre-registered)

- **Unknown objects.** A toy-dog model in Gazebo was reported as `person` in 228 of 228 frames (maximum score 0.60). Trees, rocks, boxes and walls produce no detections (also 0 in EXP_AI_005).
- **Effect.** This is wrong operator information, not a vehicle-safety issue.
- **How the Ground Station shows detections.** It displays the score and confirms a detection only after it appears in 2 of 3 frames.
- **Planned fix.** Animal classes (MVP I12), possibly using COCO animal photos; not started.

## 4. Engineering checks

| Check | Result |
| --- | --- |
| `rover_perception` tests | 33/33. An intermittent failure (about 1 in 10 runs) was traced to a node from the previous test lingering in the DDS graph, and fixed; afterwards 12/12 fresh builds passed (EXP_FUSION_004 record). |
| Bringup integration | `sim.launch.py detections:=true` started the detector and published in `camera_front_optical_frame`. `colorized_points:=true` passed Rover Core's `test_sim_colorized_points`. Both were run under `--symlink-install` (2026-11-26). |
| R11 translation | Tests 5/5. The 131 payloads of the Ground Station sample round-trip exactly and validate against schema 1.0.0 with the Gateway's loader. |
| Model distribution | `ai-models-v1`: sha256-checked download into an empty data root, about 40 s. |
| Processing time on the laptop CPU | Detector about 100 ms per frame (about 10 Hz output); colorizer about 150–180 ms per scan. About 25 % of scans have no image within 50 ms and are not coloured (unsynchronised simulated sensors). |

## 4b. W08 detection path: tool ready, real measurement pending

The W08 target is "measure the ROS → Gateway → GCS conversion of the AI outputs end to end". The real measurement waits for Rover Core to wire the R11 translation into the Gateway (PR #36). The tool is ready.

**Tool.** `ai/tools/run_detection_path_check.sh` and `measure_detection_path.py` listen to `/perception/detections` and to MQTT `perception/detections` on the same machine and match the messages by content and order (`detection_path.py`, 9 unit tests). They report:
- messages not forwarded;
- MQTT messages with no ROS source;
- schema errors;
- Gateway transit;
- detector image age;
- a wall-clock end-to-end estimate.

**Tool check with a test stand-in bridge, not the Gateway** (`stand_in_detection_bridge.py`: the R11 translation plus a bare MQTT publish, with no rate limit). 60 s each, 2026-11-26:

| Run | Matched / ROS messages | Not forwarded | Schema errors | Transit p50 / max | Wall-clock end-to-end p50 / p95 | Simulation speed |
| --- | --- | --- | --- | --- | --- | --- |
| Static | 379 / 379 | 0 | 0 | 1.1 / 12.5 ms | ≈ 0.25 / 0.33 s | 0.60 × real time |
| Turning 0.4 rad/s | 275 / 275 | 0 | 0 | 1.2 / 22.9 ms | ≈ 0.34 / 0.49 s | 0.48 × real time |

**Reading these numbers:**
- Almost all of the delay is the detector on the laptop CPU. The MQTT hop adds about 1 ms.
- The wall-clock estimate divides the image age (simulation time) by the measured simulation speed. That speed changes with laptop load: a repeat static run gave 0.48 × real time and about 0.36 s.
- The probe's transit resolution is a few milliseconds: about 6 % of pairs show a small negative transit, because the bridge can receive a ROS message before the probe does.
- These are **not** the W08 result: the real Gateway adds a rate limit and its own threading.

## 5. What these results do not show

- **No real-world claim.** Simulated sensors have no blur, rolling shutter, exposure or LiDAR motion distortion, so the motion results are an upper bound. Real-camera performance is unknown until W12–W13, and retraining with real images is expected.
- **Photo results are COCO-domain.** On photos the model still misses about a third of objects (micro recall 0.66 at 0.40).
- **One laptop, no Jetson.** Timing is not a target-hardware result (W11).
- **Small scenes.** The simulated scenes have one object per class, flat ground and no occlusion. Car and truck results rest on very few 3D models.
- **No ground-truth calibration.** Simulation TF is exact; the physical intrinsics and extrinsics are TBD.

## What is still needed for W09

1. **Release candidate.** When Rover Core chooses the candidate commit, re-run on it and record the commit here:
   - `rover_perception` tests;
   - `test_sim_detections`;
   - `test_sim_colorized_points`;
   - the R11 tests.
2. **W08 end-to-end measurement.** Once Rover Core wires R11 into the Gateway (PR #36):
   - run `BRIDGE=none SIM_ARGS="<Gateway launch argument>" bash ai/tools/run_detection_path_check.sh static` (and a turning run);
   - replace the tool-check table in §4b with the result.

   The Ground Station display delay is Zeynep's side and is not in this measurement.
3. **Freeze (W10, 31 December).** Freeze the model card, `dataset_version`, this report and the demo commands.

## Presentation table (short)

| Claim | Number | Record |
| --- | --- | --- |
| Model chosen by measurement | RF-DETR-N AP 0.404 vs 0.363 / 0.273 | EXP_AI_002 |
| Own simulated data fixed the weak class | Backpack recall 0.18 → 0.90 | EXP_AI_008 |
| Robot-ready, identical accuracy | ONNX AP 0.6803 vs 0.6808 | EXP_AI_009 |
| Colours land on the right pixels | 99.3 % (calibration must stay below 1° / 5 cm) | EXP_FUSION_001 |
| Detection + LiDAR → position | about 15 cm error | EXP_FUSION_002 |
| Works while driving and turning | 100 % detection, about 99.5 % colour, up to 0.54 m/s and 0.93 rad/s | EXP_FUSION_003/004 |
| Honest limits | Simulation only; dog seen as person; false-alarm definition failed | §3.5, §5 |
