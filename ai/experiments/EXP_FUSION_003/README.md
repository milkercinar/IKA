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

---

*Everything below was added after the recordings. The sections above are unchanged since the pre-registration commit `a2e65a3` (2026-11-25 15:21 +03).*

## Ortam

- Experiment ID `EXP_FUSION_003`, 2026-11-25. Owner Mustafa İlker Çınar; executed by ekip.
- Branch `feature/ai-exp-fusion-003-motion` on `origin/develop` `8e36c84`.
- Images: `ika-dev-sim` `50cc5dcf9667`, `ika-dev-ai` `78d93752f309`.
- Hardware: none. Laptop CPU onnxruntime; Gazebo on the RTX 3050 Ti.
- Recordings: `$IKA_DATA_ROOT/experiments/EXP_FUSION_003/{V0,V1,V2,W1}` (not in Git).

## Prosedür

```bash
python3 ai/experiments/EXP_FUSION_003/run_exp.py            # host: fresh sim per run, spawn, nodes, drive, record
python3 ai/eval/eval_perception_motion.py /data/ika/experiments/EXP_FUSION_003 \
  --scenario ai/experiments/EXP_FUSION_003/scenario.yaml --out ai/experiments/EXP_FUSION_003/metrics.json   # ika-dev-ai
```

Recorded per run:

| Run | Detection scans | Colorized clouds |
| --- | --- | --- |
| V0 | 66 | 74 |
| V1 | 129 | 141 |
| V2 | 58 | 65 |
| W1 | 61 | 61 |

- About 25 % of scans in every run had no detection message within 50 ms (V0 22, V1 43, V2 20, W1 13). The share is the same static and moving.
- A few scans or clouds had no ground truth within 30 ms or no TF.

## Sonuç

Achieved motion, median from ground truth:
- V1: 0.27 m/s (command 0.25);
- V2: 0.54 m/s (command 0.5);
- W1: 0.17 m/s and 0.46 rad/s (command 0.15 and 0.4).

All runs count as achieved.

| Run | Class | Eligible scans | Recall (D1) | Support (P1) | Horizontal error median / p95 (P2) | Range median of eligible scans |
| --- | --- | --- | --- | --- | --- | --- |
| V0 static | person | 66 | 1.000 | 1.000 | 0.154 / 0.157 m | 8.5 m |
| V0 static | backpack | 66 | 1.000 | 1.000 | 0.158 / 0.161 m | 4.0 m |
| V1 0.25 m/s | person | 129 | **1.000** | **1.000** | **0.158 / 0.169 m** | 6.1 m |
| V1 0.25 m/s | backpack | 56 | **1.000** | **1.000** | **0.163 / 0.173 m** | 2.7 m |
| V2 0.5 m/s | person | 58 | **1.000** | **1.000** | **0.157 / 0.173 m** | 6.3 m |
| V2 0.5 m/s | backpack | 29 | **1.000** | **1.000** | **0.163 / 0.174 m** | 2.8 m |
| W1 turn | person | 3 | **1.000** | **1.000** | **0.168 / 0.175 m** | 8.4 m |
| W1 turn | backpack | 10 | **1.000** | **1.000** | **0.155 / 0.158 m** | 3.8 m |

| Run | Clouds | Red-box points | Box recall (C1) | Bleed (C1) | Result |
| --- | --- | --- | --- | --- | --- |
| V0 static | 74 | 196 154 | 0.997 | 0.029 | (control) |
| V1 0.25 m/s | 141 | 74 137 | **0.994** | **0.015** | pass |
| V2 0.5 m/s | 65 | 34 561 | **0.996** | **0.015** | pass |
| W1 turn | 61 | **0** | — | — | **fail**: the box was never in view |

**Pre-registered targets: 20 of 21 pass.**
- V1 and V2 pass everything (D1, P1, P2 for both classes and C1).
- W1 passes D1, P1 and P2 for both classes and fails C1.

**Why W1 failed C1.** It is a scenario design fault, not a colorization fault:
- The rover turned left (yaw +26° → about +210° in the recording window).
- The red box stood 28° to the right of the start heading, so it never came into the camera's view.
- A per-cloud check confirmed it: 0 coloured points within 1 m of the box in all 61 W1 clouds.
- Per the pre-registration, C1 "requires ≥ 100 box points", so W1-C1 is reported as failed, and colorization while turning is **not measured**. Nothing was re-run or re-selected.

**What the result means:**
- **Driving straight up to 0.5 m/s does not degrade detection, detection position or colorization in simulation.** The moving numbers equal the static control:
  - recall 100 %;
  - horizontal error about 0.16 m, the same constant front-surface offset as EXP_FUSION_002;
  - box recall 0.99 or more.
- The motion-compensated colorization path (lidar at scan time → map → camera at image time) is now measured while driving. Before this run it had been unit-tested only.
- Bleed was lower while moving (0.015) than static (0.029). Moving changes which box faces and ground points are seen, so this is not a quality gain.
- **Turning:** detection was 100 %, but on few eligible scans (3 person, 10 backpack), because the objects were in view only briefly.

## Limitations / Threats to Validity

- These are simulated sensors without motion blur, rolling shutter or LiDAR motion distortion (declared before running). On real hardware, motion could degrade detection; this result is an upper bound.
- Colorization while turning was not measured. Detection while turning rests on 13 eligible scans.
- There was one run per condition, a straight path on flat ground and one object per class, with no occlusion.
- The CPU laptop ran both nodes at once; the same 25 % of scans was dropped by the 50 ms policy in every run.

## Sonraki adım

- A W1 repeat with the box placed on the turning side would need a new pre-registered experiment (EXP_FUSION_004); it is optional.
- The W09 metrics report carries this table.
- On hardware (W12–W13), repeat the same runs with real sensors.
