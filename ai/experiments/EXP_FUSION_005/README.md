# EXP_FUSION_005 — Edge-aware false alarms while moving

Status: PRE-REGISTERED (2026-11-27). The method and targets below are committed and pushed before any recording, and are not edited afterwards. Results are added below them.

## Question

EXP_FUSION_004 counted false alarms for the first time, and its target F1 (≤ 1 per 100 scans) failed in both runs.
- A check made after the counts were seen found that all 18 counted alarms (EXP_FUSION_003 and 004) were real objects partly outside the image.
- The pre-registered rule needed the object's reference point inside the box, which cannot hold at the image edge.

Applying a better rule to those same recordings would be post-hoc. This experiment fixes the rule in advance and measures **fresh recordings**.

## Pre-registered method

**Scenes and runs** ([scenario.yaml](scenario.yaml)) repeat the conditions that produced the alarms:

| Run | Scene | Command | Recording window |
| --- | --- | --- | --- |
| E1 | EXP_FUSION_003 straight scene | 0.5 m/s | 2–15 s |
| E2 | EXP_FUSION_004 turning scene | 0.15 m/s + 0.4 rad/s | 2–38 s |
| E3 | EXP_FUSION_004 turning scene | 0.3 m/s + 0.8 rad/s | 2–18 s |

Everything else is the same as EXP_FUSION_003/004:
- same nodes and orchestrator, with a fresh simulation per run;
- same recorder;
- finetuned model, threshold 0.40.

**Edge-aware matching.** For each scan and each scenario object:
1. Take the 8 corners of an upright box at the object's ground-truth position. Its half width is `half_width_m` (person 0.35 m, backpack 0.25 m) and its height is `height_m` (1.7 / 0.45 m).
2. Project the corners that are in front of the camera into the image and clip their bounding box to the image. That is the object's projected box; there is none if no corner is in front.
3. A detection **matches** a same-class object when at least 50 % of the detection box area lies inside that object's projected box.
4. Each object takes at most one detection, the highest score.

**False alarm.** A detection is a false alarm when it:
- matches no object, for example a phantom, a wrong class, or something in the scenery; or
- is a second detection on an object that already has its match.

## Pre-registered target

| # | Target (each run E1, E2, E3) |
| --- | --- |
| F1e | Edge-aware false alarms ≤ 1 per 100 recorded scans |

**Also reported (not targets):**
- the EXP_FUSION_004 reference-point false-alarm count on the same recordings, for comparison;
- detection recall D1 with the EXP_FUSION_003 eligibility;
- for each edge-aware false alarm, its class, its score and whether its box touches the image edge.

## Known limits (declared before running)

- The box extents are approximations of the Fuel models, not measured meshes. A detection that covers much more than the object may fall below 50 % inside.
- These are simulated sensors: no blur or rolling shutter. One run per condition, one scene type each.
