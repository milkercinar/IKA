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
