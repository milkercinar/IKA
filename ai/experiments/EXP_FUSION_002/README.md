# EXP_FUSION_002 — Detections and LiDAR points in one 3D scene: support and object position

Status: COMPLETED. **All three pre-registered targets passed.** The method and targets were committed and pushed in `8dbf114` (2026-11-25 13:29 +03), before any recording, and were not edited afterwards.

## Question

`deadlines.pdf` AI W05 asks: are the colorized cloud and the visual detections consistent in the same 3D scene? Concretely:
1. Does each camera detection have LiDAR points behind it (support)?
2. Do those points place the object where it really is (position and range)?

If the answers are yes, a detection can be given a 3D position and range (for example "person, 5.1 m ahead") without a new sensor.

Scope: this is a measurement only. The current ROS contract and the MQTT `perception/detections` schema have no position or range field, so nothing new is published. Carrying a position to the Ground Station would need an ADR and a schema change; that is proposed in a HANDOFF, not implemented.

## Pre-registered method

- Scene: Gazebo, canonical world (`rover_bringup sim.launch.py headless:=true`), rover static at its spawn pose. Test-only objects come from [scenario.yaml](scenario.yaml): five configurations; person ("Casual female") at 3.5–10.3 m and backpack ("JanSport Backpack Red") at 2.6–6.8 m. Both are test-pool models from dataset_v0.2, never trained on.
- Detector: the deployed node, `model:=finetuned` (threshold 0.40 from its model card).
- Recording: per configuration, 30 scans. Each scan is stored with the detection array nearest in time, its image stamp, `camera_info`, the transforms lidar → camera (via `map`, at the image time) and lidar → base_link, and the rover ground-truth pose (`/sim/ground_truth/odometry`; evaluation only, never consumed by production code).
- Association: a detection matches the scenario object of the same class whose ground-truth position, projected into the image (0.8 m above ground for the person, 0.2 m for the backpack), falls inside the box. Detections without a match are counted as unmatched and not localized.
- Estimator (`rover_perception/localize.py`):
  1. Take the scan points that project inside the box, shrunk by 25 % per side, and pass the same occlusion test as the colorizer.
  2. Keep the points whose camera depth is within 1.0 m of the 5th-percentile depth (the nearest surface).
  3. The object position is the median of those points in base_link. The range is their horizontal distance from the camera.
  4. A detection is "supported" with at least 5 points.
- Error: horizontal (x, y) distance between the estimate and the model origin in base_link, and |estimated range − true range| measured from the camera. The model origin is at the feet/bottom centre, so a surface bias of about 0.1–0.2 m is expected.

## Pre-registered targets

Over all matched person and backpack detections:

| # | Target |
| --- | --- |
| T1 | ≥ 90 % of matched detections are supported (≥ 5 LiDAR points) |
| T2 | Horizontal position error: median ≤ 0.30 m and p95 ≤ 0.60 m |
| T3 | Range error: median ≤ 0.30 m |

Each target is reported as pass or fail, per class and per configuration, with no re-selection of scans.

## Ortam

- Experiment ID: `EXP_FUSION_002`, 2026-11-25. Owner Mustafa İlker Çınar; executed by ekip.
- Branch: `feature/ai-i10-detection-localization`. Pre-registration `8dbf114`; recorder, orchestrator, estimator and evaluator are committed with this record.
- Simulation: `ika-dev-sim`, `rover_bringup sim.launch.py headless:=true`, built from the branch (which includes `origin/develop` up to R13 slice 1 via `3bec7f6`); workspace built outside the repository (`$IKA_DATA_ROOT/demo_ws`).
- Detector: `ika-dev-ai`, `detections.launch.py model:=finetuned`, threshold 0.40.
- Hardware: none. Laptop CPU onnxruntime; Gazebo rendered on the RTX 3050 Ti.
- Scenario: [scenario.yaml](scenario.yaml), sha256 `8b334d83c0f16876…`.
- Recordings: `$IKA_DATA_ROOT/experiments/EXP_FUSION_002/C1…C5` (not in Git).

## Prosedür

```bash
python3 ai/experiments/EXP_FUSION_002/run_exp.py          # host: headless sim + detector, per configuration spawn -> record -> remove
python3 ai/eval/eval_detection_localization.py /data/ika/experiments/EXP_FUSION_002 \
  --scenario ai/experiments/EXP_FUSION_002/scenario.yaml --out ai/experiments/EXP_FUSION_002/metrics.json   # ika-dev-ai
```

- Recorder ([record_detection_scans.py](../../tools/record_detection_scans.py)): it pairs each scan with the detection message nearest in time and keeps the pair only if they are at most 50 ms apart.
  - Skipped scans: C1 6, C2 8, C3 7, C4 6, C5 2 had no detection within 50 ms; 3 had a TF lookup failure.
  - The recorder writes in batches, so three configurations got 32–33 scans instead of 30. Per the pre-registration (no re-selection), every recorded scan is used.
- Deviation from the pre-registered wording: none in method or targets. A signed range bias (estimate minus truth) was added to the report after the first evaluation run, to explain the error. It changes no target.

## Sonuç

| Target | Required | Result | |
| --- | --- | --- | --- |
| T1 support | ≥ 90 % | **100 %** (283/283) | pass |
| T2 horizontal error | median ≤ 0.30 m, p95 ≤ 0.60 m | **median 0.154 m, p95 0.175 m** | pass |
| T3 range error | median ≤ 0.30 m | **median 0.151 m** | pass |

Per configuration (true range: person 3.5–10.3 m, backpack 2.6–6.8 m):

| Config | Class | Matched | Supported | Horizontal error median (m) | Range error median (m) | Signed range bias median (m) |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | person | 30 | 30 | 0.153 | 0.143 | -0.143 |
| C1 | backpack | 30 | 30 | 0.153 | 0.153 | -0.153 |
| C2 | person | 30 | 30 | 0.132 | 0.122 | -0.122 |
| C2 | backpack | 30 | 30 | 0.151 | 0.151 | -0.151 |
| C3 | person | 32 | 32 | 0.153 | 0.150 | -0.150 |
| C3 | backpack | 32 | 32 | 0.156 | 0.153 | -0.153 |
| C4 | person | 33 | 33 | 0.174 | 0.162 | -0.162 |
| C4 | backpack | 33 | 33 | 0.155 | 0.155 | -0.155 |
| C5 | person | 33 | 33 | 0.153 | 0.146 | -0.146 |

- Both objects were detected in every recorded scan: 0 misses and 0 unmatched detections.
- **The error is a constant offset, not noise.** The estimated range is always nearer than the model origin, by 0.12–0.16 m (signed bias median -0.151 m, all 283 values negative). The scatter around that offset is about ±0.02 m.
- The offset is expected: the LiDAR returns are on the object's front surface, while the ground truth is the model origin (feet or bottom centre).
- So "where the object is" can be read from the camera detection plus LiDAR to about 0.15 m in simulation. That is enough for an operator message such as "person 6.6 m ahead".

## Ölçümler

[metrics.json](metrics.json)

## Limitations / Threats to Validity

- Simulation: exact simulation TF and intrinsics, static rover, one model per class (both test-pool models), open ground, no occluders between camera and object, ranges up to 10.3 m (person) and 6.8 m (backpack).
- With real calibration error the position error grows. EXP_FUSION_001 indicates that 1°/5 cm of extrinsic error is roughly 0.1–0.2 m at these ranges.
- Reference points are model origins, not the true surface or centroid, so the absolute error includes the 0.12–0.16 m surface offset by construction.
- Vehicles were not evaluated: their front surface lies metres from the model origin, so this reference would not be meaningful.
- Measurement only. No ROS topic or MQTT field carries the position; see the HANDOFF of 2026-11-25.

## Sonraki Aksiyon

- Decision with Oğuzhan and Zeynep (HANDOFF): whether and how a detection position/range is carried to the Ground Station (ADR + schema).
- Repeat while driving and with partial occlusion when needed (W08 end-to-end measurement).
