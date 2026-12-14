# EXP_AI_013 — RF-DETR-N re-fine-tune with dataset_v0.3 (natural terrain): backpack and tree trunks

Status: PRE-REGISTERED. The rules below are committed and pushed before the full dataset render, the baseline measurement on dataset_v0.3 and training. Results are appended below them; the rules are not edited afterwards.

## Question

EXP_AI_012 (MVP I21) measured the deployed detector (`rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2`, threshold 0.40) on Rover Core's textured natural terrains:

- person recall was 1.000 on all three terrains;
- the backpack (inert marker) was found on rocky (1.000) but not on hills or forest (0.000; offline scores 0.205 / 0.227, under the 0.40 threshold);
- in the forest, tree trunks gave 97 edge-aware false alarms in 60 scans (person boxes, scores 0.40–0.63).

Its decision rule sends this to new training data, not to a threshold change. The question: does adding natural-terrain renders (`dataset_v0.3`: backpacks and the other classes on textured slopes, trees and rocks unlabelled in view) to the EXP_AI_008 training mix fix the backpack and trunk failures, without losing what the current model does on dataset_v0.2 and dataset_v0.1?

## Data

- `dataset_v0.3`: [definition](../../datasets/dataset_v0.3/README.md), built by `ai/datasets/tools/build_natural_dataset.py`.
  - train 1000 / val 200 from train regions (mountain, gullies, scree, saddle, ridge, basin, benches, forest east half) with `sim_pool_train` models;
  - test 300 from test regions (hills, rocky, forest west half) with `sim_pool_test` models only.
  - The test regions contain the three EXP_AI_012 scenes. No test region and no test model is rendered for train/val.
- Training mix `mix.yaml` (built by `ai/datasets/tools/export_rfdetr_mix.py`):
  - train: v0.3 train (all) + v0.2 train (all) + the EXP_AI_008 seeded v0.1 train subset (2000);
  - valid: v0.3 val + v0.2 val + v0.1 val subset (200);
  - no test split of any version is used in training or checkpoint selection.

## Pre-registered setup

- Candidate: RF-DETR-N from COCO weights with the EXP_AI_008 recipe, unchanged (`train_rfdetr.py`, 10 epochs, batch 4 × grad-accum 4, lr 1e-4, lr_encoder 1.5e-4, seed 20261021, env `exp_ai_003`, `rfdetr[train]==1.11.2`). One run. Only the training data changes.
- Checkpoint: `checkpoint_best_total.pth` chosen by RF-DETR on the mixed valid set. No test-based selection.
- Baseline: the deployed EXP_AI_008 checkpoint (`checkpoint_best_total.pth`, sha256 `1b21e3a6…`), evaluated in the same env with the same tool.
- Offline evaluation: `eval_candidates_coco.py --backend rfdetr` on the v0.3, v0.2 and v0.1 test splits, candidate and baseline.

## Pre-registered rules

Offline (candidate vs baseline, same env):

1. v0.3 test `backpack` AP ≥ baseline + 0.10.
2. v0.3 test AP (all classes) ≥ baseline + 0.03.
3. v0.3 test `person` AP ≥ baseline − 0.02 (no person regression on natural terrain).
4. v0.2 test AP ≥ baseline − 0.02.
5. v0.1 test AP ≥ 0.3844, i.e. the EXP_AI_008 zero-shot v0.1 test AP (0.4044) − 0.02: the photo floor does not drift down release after release.

Deployment, only if 1–5 pass (EXP_AI_009 procedure):

6. ONNX equivalence on the v0.3 test: ONNX AP within ±0.002 of PyTorch, and every PyTorch detection with score ≥ 0.5 matched by a same-class ONNX detection with IoU ≥ 0.5 (200 images).
7. Threshold: `operating_point.py` on ONNX detections, thresholds 0.30, 0.35, …, 0.70, on v0.3 val, v0.2 val and v0.1 val (1000). The threshold with the highest mean micro-F1 over the three; if 0.40 is within 0.01 of that maximum, keep 0.40.
8. Live natural-terrain re-run with the EXP_AI_012 protocol unchanged (same `scenario.yaml`, `run_exp.py`, `evaluate.py`, 60 scans per terrain), candidate ONNX and the rule-7 threshold:
   - backpack recall ≥ 0.80 on each of hills, rocky, forest;
   - person recall ≥ 0.95 on each of the three;
   - forest edge-aware false alarms ≤ 30 in 60 scans (EXP_AI_012: 97).
9. Node acceptance: `colcon test` of `rover_perception` passes and a Gazebo live run publishes on the contract topic with the new card's `model_version`.

Decision:

- If 1–9 all pass, the new model card becomes the node default, a new `model_version` (`rfdetr-nano-ika-ft-v03v02v01-onnx-fp32-v0.3`) and `dataset_version` (`dataset_v0.3+dataset_v0.2+dataset_v0.1`), and the ONNX is published as a new `ai-models-v2` pre-release. The v0.2 card stays for rollback.
- If any of 1–5 fails, the deployed model stays and the result is recorded as negative.
- If 1–5 pass and 6–9 do not, the deployed model stays; the failing rule is reported and the candidate is kept outside Git.
- No rule is relaxed after the results are seen. The ROS/MQTT contract does not change (only the card's version labels).

## Setup checks before this pre-registration (disclosed)

- `dataset_v0.3` placement was checked with a dry run of the scene sampler over all 1500 planned scenes (placement only, no images) and a preview render of 2 scenes per region (`--preview 2`, 22 images, outside Git). The preview was used only to check that objects stand on the ground and the camera follows the slope; no detector was run on it. Findings are listed in the dataset README.

## Environment

- Experiment ID: `EXP_AI_013`, 2026-12-14. Owner Mustafa İlker Çınar; executed by ekip. MVP I22.
- Branch: `feature/ai-dataset-v0.3-natural` on top of PR #70 (EXP_AI_012).
- Containers: `ika-dev-sim` (render, live run), `ika-dev-ai` `sha256:78d93752f309…` with `exp_ai_003` env (training, evaluation), `exp_ai_004` env (ONNX export).
- Hardware: laptop RTX 3050 Ti 4 GB. No Jetson. Simulation only; not real-world evidence.

## Run log (after pre-registration)

- 2026-12-14: full render 1500 images (exit 0); `assemble` and `validate_dataset.py` passed. Test boxes: person 313, backpack 212, car 123, truck 68. Mix: train 4000 images / 16,112 boxes, valid 600 ([mix_manifest.json](mix_manifest.json)).
- 2026-12-14: a first training start was stopped by hand after epoch 0 (the laptop had to be shut down). It is not used; the run is restarted from scratch with the same settings.
