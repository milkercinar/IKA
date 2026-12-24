# EXP_AI_013 — RF-DETR-N re-fine-tune with dataset_v0.3 (natural terrain): backpack and tree trunks

Status: COMPLETED — **negative.** Rules 1, 2 and 5 failed; the deployed model (`rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2`) stays. Rules 6–9 were not run, as pre-registered. The rules were committed and pushed in `c43f923` (2026-12-14 20:54 +03), before the full render, the baseline measurement and training, and were not edited afterwards.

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
- 2026-12-15: the restart was cut off before epoch 0 finished (the laptop was shut down; no checkpoint). Not used.
- 2026-12-24 18:25–19:16 +03: the run used here, clean checkout `0d3a940` ([run_config.json](run_config.json)), peak VRAM 2698 MB. Epoch 0 ran on battery (GPU power-capped, 18 min); the charger was connected before epoch 1 (≈4.7 min per epoch afterwards). This changes speed only, not the computation. Best mixed-valid epoch 8 (EMA mAP50:95 0.699). Candidate `checkpoint_best_total.pth` sha256 `4bb3e267818febb9…` (outside Git).

## Results

Offline evaluation, `eval_candidates_coco.py --backend rfdetr`, same env (`exp_ai_003`), test splits. Baseline = EXP_AI_008 checkpoint (sha256 `1b21e3a6…`); it reproduces its EXP_AI_008 numbers on v0.2 (0.6808) and v0.1 (0.3908). Files: `metrics_{base,cand}_v0.{3,2,1}-test.json`.

| # | Rule | Baseline | Candidate | Δ | Required | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | v0.3 test backpack AP | 0.6681 | 0.7100 | +0.042 | ≥ +0.10 | **fail** |
| 2 | v0.3 test AP | 0.6920 | 0.6570 | −0.035 | ≥ +0.03 | **fail** |
| 3 | v0.3 test person AP | 0.6389 | 0.6491 | +0.010 | ≥ −0.02 | pass |
| 4 | v0.2 test AP | 0.6808 | 0.6853 | +0.005 | ≥ −0.02 | pass |
| 5 | v0.1 test AP | 0.3908 | 0.3812 | −0.010 | ≥ 0.3844 (fixed floor) | **fail** |

Per-class AP:

| Test | Model | person | car | truck | backpack |
| --- | --- | --- | --- | --- | --- |
| v0.3 (natural, held-out terrain + models) | baseline | 0.639 | 0.788 | 0.673 | 0.668 |
| v0.3 | candidate | 0.649 | 0.746 | **0.523** | 0.710 |
| v0.2 (flat field) | baseline | 0.570 | 0.812 | 0.629 | 0.712 |
| v0.2 | candidate | 0.582 | 0.784 | 0.637 | 0.738 |
| v0.1 (photos) | baseline | 0.541 | 0.396 | 0.395 | 0.232 |
| v0.1 | candidate | 0.537 | 0.386 | 0.380 | 0.222 |

## Decision

Per the pre-registered rule, the deployed model stays and the result is recorded as negative. No ONNX export, threshold change, live run or model card was made. The candidate checkpoint is kept outside Git only for reference.

## Diagnosis (information, after the results; not a rule)

Precision/recall at the deployed threshold 0.40 on the v0.3 test (`operating_point.py`, IoU 0.5; `metrics_operating_point_{base,cand}_v0.3_test.json`):

| Class | Baseline TP / FP / FN | Candidate TP / FP / FN |
| --- | --- | --- |
| person | 274 / 38 / 39 | 280 / 33 / 33 |
| car | 105 / 21 / 18 | 100 / 32 / 23 |
| truck | 45 / 15 / 23 | 44 / **41** / 24 |
| backpack | 177 / 8 / 35 (recall 0.83) | 191 / 6 / 21 (recall 0.90) |

Backpack recall at 0.40 per test region: baseline hills 53/62, rocky 65/78, forest 59/72; candidate 58/62, 70/78, 63/72.

What this shows:

- The candidate did what the data was for (more backpacks found at 0.40, slightly fewer person false alarms), but it pays with many more `truck` false alarms on natural terrain (FP 15 → 41) and a small drop on photos. The pre-registered rules weigh exactly these, so the candidate is not deployed.
- The deployed model already finds 83 % of backpacks on 300 held-out natural-terrain images (hills 85 %, forest 82 %). EXP_AI_012's 0 % on hills and forest came from one fixed backpack pose per terrain (scores 0.21/0.23). It is therefore a hard case for that pose and distance, not a general failure on natural terrain. EXP_AI_012's result stands as measured; this only bounds how far it generalises.
- Tree-trunk false alarms are not measured by this offline test as such (trees are unlabelled background, so a trunk taken for a person counts as a person FP; person FP fell 38 → 33).

## Limitations

- One training run and one seed; the EXP_AI_008 recipe was reused untuned.
- Natural-terrain test: 3 regions, test-pool models (1 car, 2 truck models), simulation only. No real camera.
- The diagnosis was chosen after the results and is not a decision input.

## Next (owner decision)

Not started without a decision. Options: (a) freeze W10 with the deployed model and this negative result recorded; (b) a new pre-registered experiment (for example fine-tuning from the deployed checkpoint, or fewer vehicles on steep ground) — after the freeze.
