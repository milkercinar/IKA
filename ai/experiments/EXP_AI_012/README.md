# EXP_AI_012 — The deployed detector on Rover Core's natural terrains

Status: PRE-REGISTERED (2026-12-14). The method and targets below are committed and pushed before the recordings, and are not edited afterwards. Results are added below them.

## Question

Every earlier detector measurement in Gazebo used the flat canonical world `ika_survey_field`. That world has a clearing with trees, rocks and boxes:
- EXP_AI_009 and EXP_FUSION_002–005 found recall 1.000;
- EXP_FUSION_005 found no detection of a non-existent object.

Since then Rover Core added natural terrains (`natural_terrain*_textured.sdf`, 2026-12-12/13): uneven heightfield ground, slopes, boulders, forest, and textured surfaces.

Question: **does the deployed detector keep its recall and stay free of false alarms there?** If it does not, a retraining with natural-terrain renders becomes a candidate task; that retraining is not part of this experiment.

## Pre-registered method

**Model.** Deployed `model:=finetuned` (`rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2`, threshold 0.40), started with `sim.launch.py detections:=true` in `ika-dev-sim`. Headless.

**Terrains** ([scenario.yaml](scenario.yaml), made by [plan_scene.py](plan_scene.py)):

| Terrain | World | Start (from the manifest) |
| --- | --- | --- |
| `hills` | `natural_terrain_textured.sdf` | x −22.0, y 0.0, z 2.657, yaw 0.233 |
| `rocky` | `natural_terrain_textured.sdf` | x 278.0, y 0.0, z 3.048, yaw −0.555 |
| `forest` | `natural_terrain_2_textured.sdf` | x −22.0, y 0.0, z 1.371, yaw 0.347 |

The rover stays static at each manifest start.

**Objects.** The test-pool person ("Casual female") and backpack ("JanSport Backpack Red"), the same models as before.
- Each is placed 3.5–10 m ahead of the rover and on the ground, using the terrain height grid.
- Each is at least 1 m from manifest rocks and trees, with a clear straight line of sight over the terrain, and inside the camera's view.
- The first candidate that passes is used.

**Recording.** `ai/tools/record_detection_scans.py`, 60 scans per terrain: LiDAR scan, nearest detections, transforms and the rover's ground-truth pose at the scan time.

**Metrics.** These use the EXP_FUSION_003/005 definitions in `ai/eval/eval_perception_motion.py`, with the object's ground z taken from the scenario instead of 0.
- **D1 recall:** hits divided by eligible scans. An object is eligible when its bottom and top project inside the image with a 10 px margin, and its range is person 2–10.5 m or backpack 2–7 m. A hit is a same-class box that contains the object's reference point.
- **F1e edge-aware false alarms:** a detection with less than 50 % of its box inside a same-class object's projected box, or a duplicate. The count is per 100 scans.
- **Reported only:** detection position error (`localize.py`), scores, and every false alarm with class and score.

## Pre-registered targets (each terrain)

| # | Target |
| --- | --- |
| D1 | Recall ≥ 0.90 for person and for backpack (each with ≥ 20 eligible scans; fewer is "not enough data") |
| F1e | ≤ 1 edge-aware false alarm per 100 scans |

**Decision rule** (written before the runs): if D1 or F1e fails on any terrain, record the failing case and propose `dataset_v0.3` (natural-terrain renders) plus a re-fine-tune as a separate pre-registered task. Do not tune the threshold here.

## Disclosure: setup check before this pre-registration

To verify the scene, one camera frame per terrain was captured with the same nodes running (`run_exp.py snapshot`):
- **First planner version.** It read the height grid in the wrong index order for `hills`, so the objects floated about 0.4 m. Fixed: the order is now chosen by matching the manifest start height within 5 cm. A view check (whole object inside the camera's field of view) was added.
- **What the frames showed:**
  - `hills`: person detected (0.94), backpack not detected in that frame;
  - `rocky`: person (0.94) and backpack (0.73) detected;
  - `forest`: person (0.89) and a second `person` box (0.60), with the person standing in front of a tree trunk.
- **Effect on this experiment.** These single frames were seen before the targets were written. The targets above are the same as in the earlier experiments and were not changed because of them.

## Known limits (declared before running)

- Simulated camera: no blur, exposure or weather. Textured terrain is still synthetic.
- Static rover, one placement per terrain, two objects.
- The Fuel person and backpack are the same models as in `dataset_v0.2`'s test pool.

---

*Results, added after the recordings. The sections above are unchanged since `aca649b` (2026-12-14 20:17 +03).*

## Ortam

- Experiment ID `EXP_AI_012`, 2026-12-14. Owner Mustafa İlker Çınar; executed by ekip.
- Branch `feature/ai-exp-ai-012-natural-terrain` on `origin/develop` `8b6ed48`.
- Images: `ika-dev-sim` `3364dccd86d3`, `ika-dev-ai` `78d93752f309`; laptop CPU onnxruntime.
- Recordings: `$IKA_DATA_ROOT/experiments/EXP_AI_012/{hills,rocky,forest}` (not in Git).
- Evaluator change made before evaluation: `eval_perception_motion.py` accepts an optional ground z per object (a 3-element position). Scenes with 2-element positions are evaluated exactly as before.

## Prosedür

```bash
python3 ai/experiments/EXP_AI_012/run_exp.py record                                  # host
python3 ai/experiments/EXP_AI_012/evaluate.py /data/ika/experiments/EXP_AI_012 \
  --out ai/experiments/EXP_AI_012/metrics.json                                       # ika-dev-ai
```

Recorded 61 / 60 / 60 scans. Skipped: 4 / 1 / 7 with no detection message within 50 ms, and 2 with no TF.

## Sonuç

| Terrain | Person recall (D1) | Backpack recall (D1) | Edge-aware false alarms (F1e) | Person position error, median |
| --- | --- | --- | --- | --- |
| rocky | **1.000** (60/60) → pass | **1.000** (60/60) → pass | **0** → pass | 0.154 m |
| hills | **1.000** (61/61) → pass | **0.000** (0/61) → **fail** | **0** → pass | 0.148 m |
| forest | **1.000** (60/60) → pass | **0.000** (0/60) → **fail** | **97 in 60 scans** → **fail** | 0.168 m |

**Pre-registered targets: 6 of 9 pass.**
- **Person:** found in every eligible scan on every terrain, with the same about 0.15 m position error as on flat ground (EXP_FUSION_002).
- **Backpack:** missed on hills and forest.
- **Forest:** many false `person` boxes.

### Post-hoc diagnosis (after the counts were seen; changes no verdict)

- **Backpack.** On the setup-check frames, run offline with no threshold, the deployed model puts a backpack box **in the right place** but with low confidence: hills 0.205, forest 0.227, against 0.749 on rocky. All three are below the 0.40 threshold.
  - The model sees the object but is not confident on these textured natural surfaces.
  - On the flat canonical world the same backpack scored about 0.9 (EXP_AI_009).
  - This is a domain-shift pattern; the cause was not isolated (background texture, slope, viewing angle).
- **Forest false alarms.** These are `person` boxes, scores 0.40–0.63, on **tree trunks**: thin, vertical, about person-height. See [forest_overlay.jpg](forest_overlay.jpg), where the right-hand box is on a trunk. `dataset_v0.2` had no trees in its training scenes.
- **Person.** Robust; never missed.

### Decision (pre-registered rule)

- Do not tune the threshold.
- Propose, as a separate pre-registered task, `dataset_v0.3` from natural-terrain renders, then re-fine-tune and re-measure. The renders would include backpacks on textured slopes and tree trunks as negatives (no box).
- Until then the limits are recorded: the detector is reliable for **person** on these terrains; **backpack** detection and tree false alarms are known weaknesses off the flat world.

## Limitations / Threats to Validity

- One static placement per terrain. The backpack result may depend on its viewing angle; rocky saw it from the side.
- Synthetic textures. Real terrain differs again, so real camera data is still needed (W12–W13).
- The setup check showed single frames before the targets were written (disclosed above). The targets were not changed.
