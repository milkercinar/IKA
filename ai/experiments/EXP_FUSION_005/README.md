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

---

*Results, added after the recordings. The sections above are unchanged since `b98b115` (2026-11-27 15:11 +03).*

## Ortam

- Experiment ID `EXP_FUSION_005`, 2026-11-27. Owner Mustafa İlker Çınar; executed by ekip.
- Branch `feature/ai-exp-fusion-005-edge-fa`.
- Images: `ika-dev-sim` `3364dccd86d3`, `ika-dev-ai` `78d93752f309`.
- Hardware: laptop (CPU onnxruntime).
- Recordings: `$IKA_DATA_ROOT/experiments/EXP_FUSION_005/{E1,E2,E3}` (not in Git).

## Prosedür

```bash
python3 ai/experiments/EXP_FUSION_005/run_exp.py        # host; EXP_FUSION_003 orchestrator with per-run scenes
python3 ai/eval/eval_perception_motion.py /data/ika/experiments/EXP_FUSION_005 \
  --scenario ai/experiments/EXP_FUSION_005/scenario.yaml --out ai/experiments/EXP_FUSION_005/metrics.json \
  --experiment EXP_FUSION_005 --edge-false-alarm-target 1     # ika-dev-ai
```

**Tooling.**
- The orchestrator accepts per-run `objects` and `red_box`; earlier runs are unaffected.
- The evaluator adds the edge-aware rule (`projected_box`, `inside_share`, `edge_false_alarms`), covered by unit tests in `ai/eval/test_edge_false_alarms.py` (3/3).
- The `metrics.json` target block also lists the EXP_FUSION_003 targets (D1/P1/P2/C1), because the evaluator computes them by default. Here they are **reported only**; F1e is this experiment's only target.

**Recorded scans** (dropped scans had no detection within 50 ms):

| Run | Detection scans | Dropped scans |
| --- | --- | --- |
| E1 | 48 | 34 (41 %, higher than the about 25 % of earlier runs) |
| E2 | 149 | not printed; see the note below |
| E3 | 64 | 31 |

- **E2 recorder exit.** The detection recorder printed `terminate called without an active exception` at shutdown, after saving. Its 149 scans load and are evaluated; its skip counter was not printed.

## Sonuç

| Run | Achieved motion | Scans | **Edge-aware false alarms (F1e)** | Reference-point count (EXP_FUSION_004 rule, reported) | Recall person / backpack (reported) |
| --- | --- | --- | --- | --- | --- |
| E1 straight | 0.54 m/s | 48 | **0 → pass** | 3 (6.3 per 100) | 1.00 / 1.00 (48 / 23 eligible) |
| E2 turning | 0.17 m/s, 0.46 rad/s | 149 | **0 → pass** | 4 (2.7 per 100) | 1.00 / 1.00 (25 / 39) |
| E3 turning | 0.23 m/s, 0.92 rad/s | 64 | **0 → pass** | 2 (3.1 per 100) | 1.00 / 1.00 (14 / 16) |

**Pre-registered target F1e: pass in all three runs.**
- Across 261 scans there was no detection of something that was not there: no phantom, no wrong class, no duplicate on one object.
- The 9 detections the old reference-point rule counts are, under the edge-aware rule, the real person or backpack partly outside the image.
- This confirms on fresh data what the post-hoc check of EXP_FUSION_004 suggested.

## Limitations / Threats to Validity

- **Approximate object extents** (half width 0.35 / 0.25 m). They were fixed in advance, but a looser extent would also make a real false alarm near an object pass.
- **Simple scenes.** The scenes have only two test objects and the same scenery (trees, rocks, boxes, a wall). This is not a field false-alarm rate; the dog probe (`person` 228/228) shows that unknown objects outside the class list are a separate risk.
- **E1 has few scans** (48), because many scans had no detection within 50 ms. One run per condition.

## Sonraki adım

- The W09 report uses F1e in place of the failed reference-point F1.
- A field false-alarm rate needs real camera data (W13).
