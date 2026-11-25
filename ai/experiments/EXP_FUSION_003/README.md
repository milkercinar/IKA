# EXP_FUSION_003 — Detection, position and colorization while the rover moves

Status: PRE-REGISTERED (2026-11-25). The method and targets below are committed and pushed before any recording, and are not edited afterwards. Results are added below them.

## Question

Every earlier perception measurement had a static rover:
- detection: EXP_AI_005, EXP_AI_009;
- position: EXP_FUSION_002;
- colorization: EXP_FUSION_001.

The rover is normally moving. While it moves:
- the image and the LiDAR scan are taken at different rover poses;
- objects move across the image;
- the detector (CPU, about 10 Hz) and the colorizer share the laptop.

Question: **do detection, detection position and colorization stay as good as when static?** If not, the result says what to improve before the software freeze (W10) and what to state in the W09 metrics report.

Scope: measurement only, in simulation. No code path, topic or schema changes.

## Pre-registered method

### Scene

- Gazebo canonical world, `rover_bringup sim.launch.py headless:=true`, with a fresh simulation per run.
- The rover starts at its spawn pose (origin, yaw 0).
- Test-only objects from [scenario.yaml](scenario.yaml), all beside a 9 m straight path that was checked to be clear:
  - person ("Casual female") at (9.0, −1.3);
  - backpack ("JanSport Backpack Red") at (4.5, 1.1);
  - a 1 m red box with collision at (3.0, −1.6).

  Both Fuel models are dataset_v0.2 test-pool models, never trained on.

### Runs

Each run commands `/cmd_vel` directly; the Nav2 chain is not started. Recording runs only during the `record` window of each run.

| Run | Command | Purpose |
| --- | --- | --- |
| V0 | 0 m/s | static control in the same scene |
| V1 | 0.25 m/s straight, 32 s | slow drive |
| V2 | 0.5 m/s straight, 16 s | the velocity smoother's maximum |
| W1 | 0.15 m/s + 0.4 rad/s, 16 s | turning |

The achieved speed and yaw rate are measured from ground truth and reported. A run whose median achieved speed (or yaw rate, for W1) is below 50 % of the command is reported as **not achieved**, not as pass or fail.

### Nodes

- Detector: `model:=finetuned`, threshold 0.40.
- Colorizer: `colorized_points.launch.py`.

Both nodes run together in `ika-dev-ai` with `use_sim_time:=true`, as deployed.

### Recording

**Detections** ([record_detection_scans.py](../../tools/record_detection_scans.py), as in EXP_FUSION_002, with one change):
- the ground-truth rover pose is the `/sim/ground_truth/odometry` message nearest the scan stamp, no more than 30 ms away, instead of the latest message;
- this matters only when moving; ground truth is used for evaluation only.

**Colorized output** (new read-only `ai/tools/record_colorized_clouds.py`):
- every `/perception/lidar/colorized_points` message;
- the `map → base_link` transform at its stamp;
- the ground-truth pose nearest its stamp (≤ 30 ms).

### Detection metric (D)

**Eligible scan.** A scan is eligible for an object when all of the following hold:
- the object's bottom-centre and top-centre (height from scenario) both project inside the image, at least 10 px from every edge;
- the horizontal range from the camera is within the statically tested range: person 2.0–10.5 m, backpack 2.0–7.0 m.

**Hit and recall.** A hit is a same-class detection whose box contains the object's reference point (0.8 m / 0.2 m above ground, as EXP_FUSION_002). Recall is hits divided by eligible scans.

### Position metric (P)

- The EXP_FUSION_002 estimator (`rover_perception/localize.py`) is used unchanged on every hit.
- Error is measured in `base_link` at the scan time, from the ground-truth pose at the scan time:
  - horizontal error;
  - range error;
  - signed range bias.

### Colorization metric (C)

For each colorized cloud:
- **Box frame.** The box is put into `map` with world←map = world←base_link(ground truth) · (map←base_link)⁻¹ at the cloud stamp. This keeps the LiDAR odometry drift out of the metric.
- **Box points and surround points.** Box points are coloured points within 0.05 m of a side or top face of the box, ground band excluded. Surround points are the other coloured points within 1.0 m of the box horizontally and between 0.2 m below its bottom and 1.0 m above its top.
- **Red test.** The same test as `eval_colorization.py`: r > 120, r > 2g, r > 2b.
- **Measures:**
  - box recall = share of box points that are red;
  - bleed = share of surround points that are red.

## Pre-registered targets

Each target is evaluated per moving run (V1, V2, W1) and per class, over all recorded scans in the window. There is no re-selection. V0 is reported for comparison and is not a target.

| # | Target |
| --- | --- |
| D1 | Detection recall on eligible scans ≥ 0.90 (person and backpack, each run) |
| P1 | ≥ 90 % of hits supported (≥ 5 LiDAR points) |
| P2 | Horizontal position error: median ≤ 0.30 m and p95 ≤ 0.60 m |
| C1 | Red-box recall ≥ 0.95 and bleed ≤ 0.10 (pooled over the run's clouds; requires ≥ 100 box points) |

Static references:
- EXP_FUSION_002: recall 100 %, support 100 %, horizontal median 0.154 m and p95 0.175 m;
- EXP_FUSION_001: box recall 0.993, bleed 0.057.

**Reading the result.** A failed target is a finding, not something to tune away. It goes to the W09 report and to the next-step plan, for example training on motion-blurred frames or changing the time-offset policy.

## Known limits (declared before running)

- Simulated sensors have no motion blur, rolling shutter or LiDAR motion distortion. Gazebo's LiDAR scan is instantaneous. A pass here is therefore an upper bound for real hardware.
- The path is straight on flat ground with one object per class. There is no occlusion and no pitch or roll from rough terrain.
- There is one run per condition.
