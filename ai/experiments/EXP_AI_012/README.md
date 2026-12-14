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
