# W10 freeze — visual perception line (AI / Perception, Hat I)

Frozen on 2026-12-24 for the `deadlines.pdf` W10 item "31 Aralık'a kadar model, dataset sürümü, demo ve ölçüm raporunu dondur". Owner Mustafa İlker Çınar; checks run by ekip. MVP I19.

Freezing means this is the state the visual line is presented and judged on. Later work (natural-terrain retraining, terrain classes, animal classes) goes into new versions and does not change what is written here.

Simulation only. No real camera, field data or Jetson is involved (`docs/03_hardware/CURRENT_HARDWARE_STATE.md`). Detections are operator information. They never command the vehicle: obstacle avoidance and stopping use the LiDAR through Nav2 and the safety layer.

## 1. Frozen point

| Item | Value |
| --- | --- |
| Code | `develop` `3fc827e` (2026-12-24, merge of PR #83). The checks in §4 ran on this commit. |
| Simulation release at the time | `sim-v0.6` = `af44364` (Rover Core, 2026-12-21, `main`) |
| Contracts | ROS `compatibility/topic_contract.yaml` 1.6.0; MQTT `compatibility/mqtt_contract.yaml` 1.2.0; detection payload `perception/detections` 1.0.0. Unchanged by the visual line since W08. |
| Images | `ika-dev-sim` `sha256:b17dede2ccf3…` (rebuilt 2026-12-24 from `docker/Dockerfile.sim` at `3fc827e`; onnxruntime 1.23.2); `ika-dev-ai` `sha256:78d93752f309…` |

## 2. Frozen model

| Item | Value |
| --- | --- |
| Model card | [`ai/models/rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml`](../../ai/models/rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml) |
| `model_version` | `rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2` (RF-DETR-Nano, fine-tuned, ONNX FP32) |
| `dataset_version` | `dataset_v0.2+dataset_v0.1` (training mix: [EXP_AI_008 mix_manifest.json](../../ai/experiments/EXP_AI_008/mix_manifest.json)) |
| ONNX sha256 | `3d5ab2c911571fc2b7cfddfdc96571fc8b064ed51944a3a93f2e6727504488dd` |
| Classes | `person`, `car`, `truck`, `backpack` (backpack = harmless marker object; there is no mine or explosive class) |
| Score threshold | 0.40 (validation sets only, [EXP_AI_009](../../ai/experiments/EXP_AI_009/README.md)) |
| Distribution | GitHub pre-release [`ai-models-v1`](https://github.com/oguzhanelmas0/IKA/releases/tag/ai-models-v1); `bash ai/tools/fetch_models.sh` checks the sha256 against the card |
| Rollback | `rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1`, sha256 `06b14d3e39b1…`, threshold 0.5 (`model:=zeroshot`) |

Not adopted: the natural-terrain candidate of [EXP_AI_013](../../ai/experiments/EXP_AI_013/README.md). It failed 3 of 5 pre-registered rules (more backpacks found, but more truck false alarms), so it is not part of the freeze.

## 3. Frozen data versions

Definitions, splits, provenance and checksums are in Git; images are outside Git under `${IKA_DATA_ROOT}/datasets/`.

| Dataset | Content | Splits (train / val / test) | Used for | `metadata/checksums.sha256` sha256 |
| --- | --- | --- | --- | --- |
| [`dataset_v0.1`](../../ai/datasets/dataset_v0.1/README.md) | COCO 2017 photos, licence-filtered | 8000 / 1000 / 1994 | training (2000 subset), photo test | `50a364f9761ba9b6…` |
| [`dataset_v0.2`](../../ai/datasets/dataset_v0.2/README.md) | Gazebo renders, canonical field | 1000 / 200 / 300 | training, sim test | `a42478a2eb5bc07b…` |
| [`dataset_v0.3`](../../ai/datasets/dataset_v0.3/README.md) | Gazebo renders, natural terrains | 1000 / 200 / 300 | natural-terrain test (EXP_AI_013); not in the frozen model's training | `7c17257c247637d2…` |

## 4. Checks on the frozen point (2026-12-24)

| Check | Result |
| --- | --- |
| Model download on a clean folder (`IKA_DATA_ROOT=<empty> bash ai/tools/fetch_models.sh all`) | Both ONNX files installed with the card sha256. The first try of the fine-tuned file failed with a GitHub stream error (`PROTOCOL_ERROR`); a second try succeeded. |
| Clean `colcon build --symlink-install`, all of `ros2_ws/src` | 13 packages, exit 0 |
| `colcon test` `rover_perception` | 33 tests, 0 errors, 0 failures |
| `colcon test` `rover_gateway` (includes the R11 detection mapping) | 72 tests, 0 errors, 0 failures |
| W08 path, real Gateway, 60 s (`BRIDGE=gateway bash ai/tools/run_detection_path_check.sh w10_freeze_static`) | 311 MQTT messages, 0 schema errors, 5.01 Hz; Gateway transit p95 127 ms; camera → MQTT p95 302 ms sim time, about 403 ms wall clock (real-time factor 0.65); versions on every message as in §2 ([w10_freeze_path_static.json](w10_freeze_path_static.json)) |
| Ground Station screen (Zeynep's TURAN Ground at `3fc827e`: Gazebo headless + test objects + Gateway + backend + frontend, opened in headless Chromium / Playwright 1.49) | "Ön kamera ve tespitler" panel: İnsan %95 and Sırt çantası (test işaret nesnesi) %91 with boxes, `GAZEBO · sim` badge, "reddedilen: 0"; both detections also drawn as bearing lines on the map. Screenshot: [`8_turan_ground_w10_canli_tespit.png`](../../people/mustafa_ilker_cinar/sunum_gorselleri/8_turan_ground_w10_canli_tespit.png) |

Same measurement in W08 ([EXP_AI_010](../../ai/experiments/EXP_AI_010/README.md)): 0 schema errors, 5 Hz, camera → MQTT p95 < 0.5 s. The freeze run is consistent with it.

## 5. Demo commands

From the repository root on a laptop prepared as in [DOCKER_AND_DEVCONTAINER.md](../04_software/DOCKER_AND_DEVCONTAINER.md) (`.env`, images, local compose override):

```bash
bash ai/tools/fetch_models.sh all                # models, sha256-checked (retry once on a network error)
bash ai/tools/demo_perception.sh start           # Gazebo + test objects + RViz + detector + colorizer + viewer
bash ai/tools/demo_ground_station.sh start       # MQTT broker + Gateway (detections) + Ground Station; open the printed address
bash ai/tools/demo_ground_station.sh stop
bash ai/tools/demo_perception.sh stop
```

On 2026-12-24 the same chain was run headless (§4: `run_detection_path_check.sh` and the Ground Station steps of `demo_ground_station.sh` with a headless browser). The windowed `demo_perception.sh` (Gazebo GUI, RViz) was not re-run at the freeze; it was last run by hand in November (OGRENME_REHBERI 7.5).

Without windows, the rover bringup alone: `ros2 launch rover_bringup sim.launch.py detections:=true colorized_points:=true`. The step-by-step manual test is in `people/mustafa_ilker_cinar/OGRENME_REHBERI.md` (lessons 7.5–7.8).

## 6. Measurement report

The frozen report is [AI_METRICS_REPORT_W09.md](AI_METRICS_REPORT_W09.md) (all EXP_AI / EXP_FUSION results, presentation table, limits). Main numbers:

| Claim | Number | Record |
| --- | --- | --- |
| Own simulated data fixed the weak class | backpack recall 0.18 → 0.90 (flat field) | EXP_AI_008 |
| Robot-ready model, same accuracy | ONNX AP 0.6803 vs PyTorch 0.6808 | EXP_AI_009 |
| Detection + LiDAR → position | about 15 cm error | EXP_FUSION_002 |
| Works while driving and turning | 100 % detection up to 0.54 m/s and 0.93 rad/s | EXP_FUSION_003/004 |
| Ground Station link | schema-valid, 5 Hz, camera → MQTT < 0.5 s | EXP_AI_010, §4 |
| Natural terrain | person 100 % on three terrains; backpack 83 % on 300 held-out natural-terrain images at 0.40 | EXP_AI_012, EXP_AI_013 |

## 7. Known limits at the freeze

- Simulation and internet photos only; one laptop; no Jetson timing (I7 is gated).
- Only four classes. An unknown upright object can be reported as `person`: a toy dog model was reported as `person` in Gazebo (exploratory, AI-PROBE-001). Animal classes are not planned (owner decision 2026-12-24); the Ground Station's `Köpek` label is asked to be removed.
- Natural terrain: one backpack pose per terrain was missed in EXP_AI_012; tree trunks gave `person` false alarms in the forest. EXP_AI_013 tried retraining and was not adopted.
- Colorized cloud transport to the Ground Station is not defined (TBD).

## 8. After the freeze

Open, by owner decision: terrain classes from the camera (I20, GOOSE, January), a new natural-terrain training attempt. Each one gets a new pre-registered experiment and, if adopted, a new model card and `ai-models-v2`.
