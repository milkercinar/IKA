# AI / Perception metrics report — W09, frozen for W10 (visual line)

**Status: FROZEN for W10 on 2026-12-24 at `develop` `3fc827e` ([W10_FREEZE.md](W10_FREEZE.md)). W09 was delivered on 2026-12-03 (verified on `sim-v0.1` and `sim-v0.3`).** This draft covers the visual line (front-camera detection, colorized cloud, detection position) owned by Mustafa İlker Çınar. The ground-anomaly line (Baran Azabağaoğlu, `EXP_GROUND_*`) reports separately.

The W09 deliverable in `deadlines.pdf` is "deliver the EXP_AI and EXP_FUSION metrics together with the release candidate".
- **`sim-v0.1`.** Rover Core chose and promoted `sim-v0.1` = `c78ba95` (2026-11-25; tag `sim-v0.1`, `main`). The visual-line parts it contains were re-verified on that commit (§6).
- **`sim-v0.2` and `sim-v0.3`.** Rover Core then released `sim-v0.2` (`0cc7b78`, 2026-11-25) and `sim-v0.3` (`5832bf3`, 2026-11-30, now `main`). Both contain R11 and every visual-line change up to PR #45. The full check, including the W08 path, was repeated on `sim-v0.3` (§6).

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

**Edge-aware re-measurement** ([EXP_FUSION_005](../../ai/experiments/EXP_FUSION_005/README.md)).
- **Rule.** Fixed in advance: a detection is correct when ≥ 50 % of its box lies inside a same-class object's projected box, clipped to the image.
- **Data.** Fresh recordings of the same three conditions: straight 0.54 m/s, turning 0.46 and 0.92 rad/s.
- **Result.** **0 false alarms in 261 scans; the target ≤ 1 per 100 passed in all three runs.** The old reference-point rule counted 9 on the same recordings.

### 3.5 Known weakness (exploratory, not pre-registered)

- **Unknown objects.** A toy-dog model in Gazebo, alone in front of the rover, was reported as `person` in 228 of 228 frames (maximum score 0.60). The behaviour depends on the scene: placed 1.5 m in front of the test person on 2026-11-27, the same dog produced no detection at all (exploratory). Trees, rocks, boxes and walls produce no detections (also 0 in EXP_AI_005).
- **Effect.** This is wrong operator information, not a vehicle-safety issue.
- **How the Ground Station shows detections.** It displays the score and confirms a detection only after it appears in 2 of 3 frames.
- **Planned fix.** Animal classes (MVP I12), possibly using COCO animal photos; not started.

### 3.6 Rover Core's natural terrains ([EXP_AI_012](../../ai/experiments/EXP_AI_012/README.md), 2026-12-14)

The deployed detector was run on the textured natural worlds of 2026-12-12/13, with the rover static at each manifest start. Targets are those of EXP_FUSION_003/005, pre-registered.

| Terrain | Person recall | Backpack recall | False alarms |
| --- | --- | --- | --- |
| rocky | 1.000 | 1.000 | 0 |
| hills | 1.000 | **0.000** | 0 |
| forest | 1.000 | **0.000** | **97 in 60 scans** (`person` on tree trunks) |

- **Person stays robust:** recall 1.000 on every terrain, with the same position error of about 0.15 m.
- **Backpack is located but not confident.** On hills and forest the backpack box is in the right place, but its confidence is 0.21–0.23, below the 0.40 threshold. This is a domain-shift pattern.
- **Tree trunks.** In the forest, trunks are reported as `person`.
- **Next step.** The pre-registered decision is a separate retraining task (`dataset_v0.3` with natural-terrain renders and tree trunks as negatives). The threshold is not tuned.

### 3.7 Re-training on natural terrain was tried and not adopted ([EXP_AI_013](../../ai/experiments/EXP_AI_013/README.md), 2026-12-24)

- New simulation set `dataset_v0.3`: 1500 renders on Rover Core's textured natural terrains. Test terrains and test object models were never used in training.
- The re-trained candidate found more backpacks (v0.3 test backpack AP 0.668 → 0.710; recall at 0.40: 0.83 → 0.90) but raised `truck` false alarms (15 → 41) and fell below the fixed photo floor (v0.1 AP 0.381 < 0.384). Three of the five pre-registered rules failed, so **the deployed model stays**.
- Context: the deployed model already finds 83 % of backpacks on the 300 held-out natural-terrain images. EXP_AI_012's 0 % on hills and forest is one hard pose per terrain, not a general failure.

## 4. Engineering checks

| Check | Result |
| --- | --- |
| `rover_perception` tests | 33/33. An intermittent failure (about 1 in 10 runs) was traced to a node from the previous test lingering in the DDS graph, and fixed; afterwards 12/12 fresh builds passed (EXP_FUSION_004 record). |
| Bringup integration | `sim.launch.py detections:=true` started the detector and published in `camera_front_optical_frame`. `colorized_points:=true` passed Rover Core's `test_sim_colorized_points`. Both were run under `--symlink-install` (2026-11-26). |
| R11 translation | Tests 5/5. The 131 payloads of the Ground Station sample round-trip exactly and validate against schema 1.0.0 with the Gateway's loader. |
| Model distribution | `ai-models-v1`: sha256-checked download into an empty data root, about 40 s. |
| Processing time on the laptop CPU | Detector about 100 ms per frame (about 10 Hz output); colorizer about 150–180 ms per scan. About 25 % of scans have no image within 50 ms and are not coloured (unsynchronised simulated sensors). |

## 4b. W08 detection path ROS → Gateway → MQTT ([EXP_AI_010](../../ai/experiments/EXP_AI_010/README.md))

**Setup.**
- Real Gateway (R11, `c920a0e`) and a local broker.
- Probe `ai/tools/measure_detection_path.py` (newest-wins matching).
- 60 s per run; the pre-registered confirmation runs were S2 (static) and T2 (turning).

| Run | MQTT messages | Schema errors | MQTT rate (detector rate) | Detection → MQTT p50 / p95 | Camera → MQTT, wall-clock estimate p50 / p95 |
| --- | --- | --- | --- | --- | --- |
| S2 static | 300 | 0 | 4.83 Hz (5.87) | 72 / 147 ms | 0.33 / 0.46 s |
| T2 turning | 308 | 0 | 4.96 Hz (5.85) | 79 / 159 ms | 0.34 / 0.48 s |

**Verdicts.**
- T2 passed all four targets.
- S2 passed G2–G4 and failed G1: 1.33 % of MQTT messages had no matched source, against a 1 % limit. The post-hoc diagnosis is ambiguity between identical consecutive lists; no message without a source was found.
- The first two runs used the pre-registered earliest-match tool. It inflated the transit while turning (T failed G3/G4). This was diagnosed, the tool fixed and confirmation runs pre-registered; all of it is in the record.

**Meaning.**
- All 1 218 MQTT messages over four runs were schema-valid.
- The Gateway forwards at its designed 5 Hz (newest list wins), adding about 0.15 s at p95.
- Camera to MQTT is under 0.5 s at p95 on this laptop. Most of it is detector inference.
- This excludes the radio/Wi-Fi link and the Ground Station display.

## 5. What these results do not show

- **No real-world claim.** Simulated sensors have no blur, rolling shutter, exposure or LiDAR motion distortion, so the motion results are an upper bound. Real-camera performance is unknown until W12–W13, and retraining with real images is expected.
- **Photo results are COCO-domain.** On photos the model still misses about a third of objects (micro recall 0.66 at 0.40).
- **One laptop, no Jetson.** Timing is not a target-hardware result (W11).
- **Small scenes.** The simulated scenes have one object per class, flat ground and no occlusion. Car and truck results rest on very few 3D models.
- **No ground-truth calibration.** Simulation TF is exact; the physical intrinsics and extrinsics are TBD.

## 6. Release verification

### `sim-v0.1` = `c78ba95` (2026-11-27, clean worktree of the tag; images `ika-dev-sim` `3364dccd86d3`, `ika-dev-ai` `78d93752f309`; Docker files identical to `develop`)

**Contents of `sim-v0.1`.**
- It contains the detector and colorizer nodes, `sim.launch.py detections:=true` and `colorized_points:=true`, the `ai-models-v1` model cards and the symlink-safe scripts.
- It does **not** contain the R11 Gateway translation (`dece489`, `c920a0e`). In `sim-v0.1` detections therefore stay inside ROS and do not reach the Ground Station.

| Check | Result |
| --- | --- |
| `rover_perception` unit and ROS tests (`colcon test`, 3 runs) | 33/33, 33/33, 33/33 |
| Build `colcon build --symlink-install` (the release checklist's form), full workspace | OK |
| `test_sim_detections.py`, with the model file present | OK. "onnxruntime True, model True; expect detector True": the detector ran and published in `camera_front_optical_frame`. |
| `test_sim_colorized_points.py` | OK (108 s) |

### `sim-v0.3` = `5832bf3` (2026-12-03, clean worktree of the tag; its Docker files are identical to those the images were built from)

| Check | Result |
| --- | --- |
| `rover_perception` unit and ROS tests (3 runs) | 33/33, 33/33, 33/33 |
| `colcon build --symlink-install`, full workspace | OK |
| R11 translation tests (`rover_gateway/test/test_detections.py`) | 5/5 |
| `test_sim_detections.py`, with the model file present | OK. "onnxruntime True, model True; expect detector True" |
| `test_sim_colorized_points.py` | OK (47 s) |
| W08 path with the real Gateway, static (EXP_AI_010 method, `newest`) | 275 of 277 MQTT messages matched; **0 schema errors**; 4.46 Hz (detector 4.58 Hz); detection → MQTT p50 / p95 81 / 146 ms; camera → MQTT, wall-clock estimate, p50 / p95 0.41 / 0.55 s |
| Model distribution with the release's own script | `fetch_models.sh all` into an empty data root: 2/2 files from `ai-models-v1`, sha256 ok |
| **Ground Station screen**, the release's own frontend and backend | Full chain on `sim-v0.3`, in a headless browser: "Kamera tespitleri" shows İnsan (doğrulandı, %95) and İşaret nesnesi (doğrulandı, %91); Backend and Broker green; "reddedilen: 0". Screenshot: `people/mustafa_ilker_cinar/sunum_gorselleri/7_ground_station_sim_v0_3.png` |
| W08 path, turning 0.4 rad/s | 267 of 273 matched; **0 schema errors**; 4.40 Hz (detector 4.41 Hz); 72 / 151 ms; 0.40 / 0.55 s |

**Against the EXP_AI_010 targets** (for reference: release verification, not a new pre-registered experiment):
- Static meets G1–G4.
- Turning meets G2–G4. G1 is above its 1 % line: 6 MQTT messages (2.2 %) had no matched source.
  - All 6 were **empty lists**, each with an identical empty ROS list 182–256 ms earlier that the neighbouring pair had taken. This is the identical-list ambiguity already diagnosed in EXP_AI_010, not a message without a source.
- **Why the end-to-end time is a little higher than in EXP_AI_010** (about 0.55 s against 0.46–0.48 s at p95): the detector ran at about 4.5 Hz on the laptop instead of about 5.9 Hz, so each image waits longer for inference.
- Records: `ai/experiments/EXP_AI_010/release_sim_v0.3_{S,T}.json`.

### `develop` after R11 (2026-11-27; the input to `sim-v0.2`)

| Check | Result |
| --- | --- |
| Detection path ROS → Gateway → MQTT | EXP_AI_010 (§4b): 0 schema errors in 1 218 messages, 5 Hz, camera → MQTT p95 < 0.5 s |
| **Ground Station backend receives live detections** | Live chain: simulation + detector → Gateway → broker → `gs_backend` (Zeynep, `uv run --locked gs-backend`, Python 3.10 container). Results: `/api/health` reports the broker connected; `/api/rover` holds the latest `perception_detections` (person 0.948, backpack 0.91…, model and dataset versions); every rejection counter is 0 (invalid JSON, schema, rover id, duplicate, stale). The browser UI was checked separately (next row). |


| **Ground Station screen shows live detections** | Same chain plus Zeynep's frontend (`npm ci && npm run dev`, Node 22 container), opened in a headless Chromium (Playwright 1.49). The "Kamera tespitleri" panel shows İnsan (doğrulandı, %95) and İşaret nesnesi (doğrulandı, %91) with boxes, the `simulated` badge and the model/dataset versions; "reddedilen: 0". Screenshot: `people/mustafa_ilker_cinar/sunum_gorselleri/6_ground_station_canli_tespit.png` (2026-11-27). |

## What is still needed for W09

1. **Release candidate.** Done: `sim-v0.1` and `sim-v0.3` (§6), the latter including the W08 path. The original list:
   - `rover_perception` tests;
   - `test_sim_detections`;
   - `test_sim_colorized_points`;
   - the R11 tests.
2. **W08 end-to-end measurement.** Done in EXP_AI_010 (§4b). Repeat it on the release candidate. The original instructions follow; once Rover Core wired R11 into the Gateway (PR #36):
   - run `BRIDGE=none SIM_ARGS="<Gateway launch argument>" bash ai/tools/run_detection_path_check.sh static` (and a turning run);
   - replace the tool-check table in §4b with the result.

   The Ground Station display delay is Zeynep's side and is not in this measurement.
3. **Freeze (W10, 31 December).** Done on 2026-12-24: [W10_FREEZE.md](W10_FREEZE.md) (model card and sha256, data versions, checks on `3fc827e`, demo commands, this report).

## Presentation table (short)

| Claim | Number | Record |
| --- | --- | --- |
| Model chosen by measurement | RF-DETR-N AP 0.404 vs 0.363 / 0.273 | EXP_AI_002 |
| Own simulated data fixed the weak class | Backpack recall 0.18 → 0.90 | EXP_AI_008 |
| Robot-ready, identical accuracy | ONNX AP 0.6803 vs 0.6808 | EXP_AI_009 |
| Colours land on the right pixels | 99.3 % (calibration must stay below 1° / 5 cm) | EXP_FUSION_001 |
| Detection + LiDAR → position | about 15 cm error | EXP_FUSION_002 |
| Works while driving and turning | 100 % detection, about 99.5 % colour, up to 0.54 m/s and 0.93 rad/s | EXP_FUSION_003/004 |
| Reaches the Ground Station link quickly | All MQTT messages schema-valid, 5 Hz, camera → MQTT < 0.5 s (p95, laptop) | EXP_AI_010 |
| No phantom detections while moving | 0 false alarms in 261 scans (edge-aware rule) | EXP_FUSION_005 |
| Person found on natural terrain too | 100 % on hills, rocky and forest; the backpack and tree trunks are the known weak spots | EXP_AI_012 |
| Natural-terrain re-training | Tried with a pre-registered test, not adopted (more backpacks found, but more truck false alarms); the deployed model stays | EXP_AI_013 |
| Honest limits | Simulation only; dog seen as person; backpack and tree trunks on natural terrain; the first false-alarm definition failed and was replaced in advance | §3.5, §3.6, §5 |
