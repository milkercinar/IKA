# EXP_FUSION_002 — Detections and LiDAR points in one 3D scene: support and object position

Status: PRE-REGISTERED. The method and targets below were committed before any recording. Results will be appended below them; the targets will not be edited.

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
