# EXP_FUSION_004 — Perception while turning, and false alarms while moving

Status: PRE-REGISTERED (2026-11-25). The method and targets below are committed and pushed before any recording, and are not edited afterwards. Results are added below them.

## Question

EXP_FUSION_003 measured perception while driving straight and passed. Its turning run (W1) left two gaps:
1. **Colorization while turning was not measured.** The red box stood on the side the rover did not turn towards, so it never came into view; target C1 failed for lack of data.
2. **Detection while turning rested on only 13 eligible scans.**

Neither experiment counted **false alarms**: detections of objects that are not there. The Ground Station sample (I11) contained one `truck` false alarm (0.51) seen during a turn.

This experiment closes these gaps.

## Pre-registered method

The method is the same as [EXP_FUSION_003](../EXP_FUSION_003/README.md): same nodes, recorders, eligibility, hit definition, position estimator and colorization measures. The scene and runs are in [scenario.yaml](scenario.yaml).

**Scene.** The rover turns left on a small circle near its spawn pose. The objects are placed around the start, so each comes into view once per turn:
- person at 4.5 m, bearing −153°;
- backpack at 3.5 m, bearing 45°;
- red box at 3.5 m, bearing 90°.

**Runs.**
- T1: 0.15 m/s + 0.4 rad/s for 40 s. This is the W1 command; recording runs 36 s, more than one turn.
- T2: 0.3 m/s + 0.8 rad/s for 20 s. This is the velocity smoother's maximum yaw rate; recording runs 16 s, about two turns.

A fresh simulation is started for each run. A run whose median achieved yaw rate is below 50 % of the command is reported as not achieved.

**False alarms (F).** A false alarm is any published detection that is not a hit for a scenario object. That covers:
- a detection of a class with no scenario object (car, truck);
- a detection of a scenario class whose box does not contain that object's projected reference point;
- a second detection on the same object.

Reported per run as a count and per 100 recorded scans, with class and score, for T1 and T2 and, using the same definition and evaluator, for the existing EXP_FUSION_003 recordings (V0, V1, V2, W1). Scans where an object is partly in view are included, because a false alarm is wrong wherever it occurs.

## Pre-registered targets

Per run (T1, T2):

| # | Target |
| --- | --- |
| D1 | Detection recall on eligible scans ≥ 0.90, person and backpack, each with ≥ 20 eligible scans; fewer is reported as "not enough data", not as pass |
| P1 | ≥ 90 % of hits supported (≥ 5 LiDAR points) |
| P2 | Horizontal position error: median ≤ 0.30 m and p95 ≤ 0.60 m |
| C1 | Red-box recall ≥ 0.95 and bleed ≤ 0.10, with ≥ 100 box points |
| F1 | ≤ 1 false alarm per 100 recorded scans |

F1 is new. Its threshold is set before looking at any false-alarm count, including EXP_FUSION_003's. It applies to T1 and T2; for EXP_FUSION_003 the rate is reported only.

## Known limits (declared before running)

- These are simulated sensors without motion blur, rolling shutter or LiDAR motion distortion. A pass is an upper bound for hardware.
- There is one run per condition, flat ground and no occlusion.
- The false-alarm rate is for this one scene: grass, trees, rocks, boxes and a wall. It is not a field rate.

---

*Everything below was added after the recordings. The sections above are unchanged since the pre-registration commit `ca6ccca` (2026-11-25 15:42 +03).*

## Ortam

- Experiment ID `EXP_FUSION_004`, 2026-11-25. Owner Mustafa İlker Çınar; executed by ekip.
- Branch `feature/ai-exp-fusion-004-turning` on `origin/develop` `06ab6b1`.
- Images: `ika-dev-sim` `50cc5dcf9667`, `ika-dev-ai` `78d93752f309`.
- Hardware: none (laptop CPU onnxruntime).
- Recordings: `$IKA_DATA_ROOT/experiments/EXP_FUSION_004/{T1,T2}` (not in Git).

## Prosedür

```bash
python3 ai/experiments/EXP_FUSION_004/run_exp.py      # host; reuses the EXP_FUSION_003 orchestrator
# ika-dev-ai:
python3 ai/eval/eval_perception_motion.py /data/ika/experiments/EXP_FUSION_004 --scenario ai/experiments/EXP_FUSION_004/scenario.yaml \
  --out ai/experiments/EXP_FUSION_004/metrics.json --experiment EXP_FUSION_004 --min-eligible 20 --false-alarm-target 1
python3 ai/eval/eval_perception_motion.py /data/ika/experiments/EXP_FUSION_003 --scenario ai/experiments/EXP_FUSION_003/scenario.yaml \
  --out ai/experiments/EXP_FUSION_004/metrics_exp003_false_alarms.json --experiment EXP_FUSION_004-on-EXP_FUSION_003
```

- Recorded: T1 170 detection scans and 183 colorized clouds; T2 76 scans and 75 clouds.
- Recordings dropped: T1 55, T2 21 scans had no detection within 50 ms; 2 had no TF and 1 had no ground truth.
- Evaluator change (before evaluation): false-alarm counting, `--min-eligible`, `--experiment`. Its EXP_FUSION_003 results are unchanged.

## Sonuç

Achieved motion (median):
- T1: 0.17 m/s and 0.46 rad/s;
- T2: 0.35 m/s and 0.93 rad/s.

Both runs count as achieved.

| Run | Class | Eligible scans | Recall (D1) | Support (P1) | Horizontal error median / p95 (P2) |
| --- | --- | --- | --- | --- | --- |
| T1 0.46 rad/s | person | 39 | **1.000** | 1.000 | 0.131 / 0.144 m |
| T1 | backpack | 43 | **1.000** | 1.000 | 0.158 / 0.173 m |
| T2 0.93 rad/s | person | 13 | 1.000 (*not enough data*, < 20) | 1.000 | 0.125 / 0.160 m |
| T2 | backpack | 18 | 1.000 (*not enough data*, < 20) | 1.000 | 0.158 / 0.173 m |

| Run | Clouds | Red-box points | Box recall (C1) | Bleed | False alarms (F1) |
| --- | --- | --- | --- | --- | --- |
| T1 | 183 | 351 351 | **0.995** | 0.032 | 5 = 2.9 per 100 scans → **fail** |
| T2 | 75 | 134 301 | **0.996** | 0.031 | 2 = 2.6 per 100 scans → **fail** |

**Pre-registered targets.**
- **T1:** 7 of 8 pass (D1, P1, P2 for both classes and C1); F1 fails.
- **T2:** P1, P2 and C1 pass; D1 is "not enough data" for both classes; F1 fails.

**Colorization while turning is now measured and passes.** It does so even at 0.93 rad/s, above the 0.8 rad/s command limit of the velocity smoother, which this run bypasses. This closes the EXP_FUSION_003 W1-C1 gap.

**False alarms on the EXP_FUSION_003 recordings** (reported only):

| Run | Count | Per 100 scans |
| --- | --- | --- |
| V0 static | 0 | 0.0 |
| V1 | 6 | 4.7 |
| V2 | 4 | 6.9 |
| W1 | 1 | 1.6 |

### Post-hoc diagnosis of the false alarms

This diagnosis was added after the counts were seen. It does not change F1.

Every one of the 18 counted false alarms (7 here, 11 in EXP_FUSION_003) was checked:
- Each is a detection of a **real scenario object that is partly outside the image**. The box touches the left or right image edge (x = 0 or 1280), and the object's projected centre lies 6–160 px outside the image.
- In EXP_FUSION_003 V1 and V2 they are the backpack passing at 1.4–1.6 m on the left. In EXP_FUSION_004 they are the person or backpack entering or leaving the view while turning.
- In each case it is the only detection of that class in the scan.

**No detection of a non-existent object occurred in 6 runs (560 scans).** No `car` or `truck` appeared at all; the `truck` false alarm seen once in the I11 sample did not recur.

So F1 failed because of the pre-registered definition, not because of the detector. "The box must contain the object's projected reference point" cannot hold when the reference point is just outside the image. A future false-alarm metric should match edge-truncated objects, for example by the projected object extent clipped to the image. That would be a new pre-registered experiment.

**Meaning for the operator:** in these simulated runs the detector did not report anything that was not there; it reports partly visible objects at the image edge with the right class.

## Limitations / Threats to Validity

- These are simulated sensors without motion blur or rolling shutter, which matter most when turning. On hardware, turning is the condition most likely to degrade; this is an upper bound.
- T2 had too few eligible scans for D1: the objects are in view only briefly at 0.93 rad/s.
- There is one run per condition and one scene; the false-alarm rate is not a field rate.

## Sonraki adım

- The W09 metrics report carries EXP_FUSION_003 and 004 together.
- Optional: a new pre-registered experiment with an edge-aware false-alarm match and a longer T2.
