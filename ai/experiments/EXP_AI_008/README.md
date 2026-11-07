# EXP_AI_008 — RF-DETR-N fine-tune on dataset_v0.2 sim + dataset_v0.1 photo subset

Status: COMPLETED. **All three pre-registered criteria passed.** The criteria were committed and pushed in `a9bc0b8` (2026-11-05 18:21 +03), before training started, and were not edited afterwards. The results are appended below them.

## Hipotez / Soru

EXP_AI_007 found that the zero-shot model barely detects the inert marker class `backpack` on simulated rover-camera images (recall at 0.5 was 0.05 on val and 0.18 on test) and often calls the SUV a `truck`. The question: does fine-tuning on `dataset_v0.2` train fix this without losing accuracy on photos (`dataset_v0.1`)? Photos stay in training because of the forgetting risk seen in EXP_AI_003.

## Pre-registered setup

- Training input: [mix.yaml](mix.yaml), built by `ai/datasets/tools/export_rfdetr_mix.py`.
  - train: v0.2 train (1000) + a seeded v0.1 train subset (2000).
  - valid: v0.2 val (200) + a seeded v0.1 val subset (200).
  - The v0.2 test split and the v0.1 test split are not used in training or checkpoint selection.
- Model and run: RF-DETR-N from COCO weights, using the same `train_rfdetr.py` hyper-parameters as EXP_AI_003:
  - 10 epochs, batch 4 × grad-accum 4, lr 1e-4, lr_encoder 1.5e-4, seed 20261021.
  - Environment: `exp_ai_003` (`rfdetr[train]==1.11.2`).
  - One run.
- Checkpoint: `checkpoint_best_total.pth`, the best epoch on the mixed valid set as chosen by RF-DETR. No test-based selection.
- Evaluation:
  - Tool: `eval_candidates_coco.py --backend rfdetr`, in the same `exp_ai_003` env, on v0.2 test and v0.1 test.
  - Controls: the zero-shot model, evaluated in the same env on both test splits.

## Pre-registered acceptance criteria

The fine-tuned model becomes the candidate to replace the zero-shot model only if all three hold:

1. v0.2 test AP ≥ zero-shot v0.2 test AP (same env) + 0.03.
2. v0.2 test `backpack` AP ≥ zero-shot v0.2 test `backpack` AP (same env) + 0.10.
3. v0.1 test AP ≥ zero-shot v0.1 test AP (same env) − 0.02 (no material forgetting on photos).

If any criterion fails, the zero-shot model stays and the result is recorded as negative.

Passing does **not** change the ROS node yet. The node maps COCO category ids, while a fine-tuned head uses contiguous ids 0–3. A switch would need ONNX export, the EXP_AI_004-style equivalence check and a node class-mapping change, as a separate task.

## Ortam

- Experiment ID: `EXP_AI_008`
- Owner: Mustafa İlker Çınar. Executed by ekip.
- Training ran on a clean `a9bc0b8` checkout (`feature/ai-i8-finetune-v0.2`).
- Timing: 2026-11-07 06:56:28–07:23:06 UTC (27 min), peak allocated VRAM 2697 MB.
- An earlier start on 2026-11-05 was cut off when the session ended. It wrote only config files, no checkpoint, and was restarted unchanged.
- Container: `ika-dev-ai` `sha256:78d93752f309…`, `PYTHONUSERBASE=${IKA_DATA_ROOT}/pyenv/exp_ai_003` (`rfdetr[train]==1.11.2`, see [requirements-exp-ai-003.lock.txt](../../eval/requirements-exp-ai-003.lock.txt)), shm 2 GB.
- Hardware: none. Laptop RTX 3050 Ti 4 GB. Jetson not used.
- Training input: [mix_manifest.json](mix_manifest.json).
  - train: 3000 images, 13,670 boxes.
  - valid: 400 images.
  - Each source annotation file is pinned by sha256 in the manifest.
- Run config: [run_config.json](run_config.json).
- Selected checkpoint: `checkpoint_best_total.pth` (best mixed-valid epoch 5), sha256 `1b21e3a6f75ff2a8…`. Kept outside Git under `${IKA_DATA_ROOT}/experiments/EXP_AI_008/nano_e10_b4x4/`.

## Prosedür

```bash
python3 ai/datasets/tools/export_rfdetr_mix.py ai/experiments/EXP_AI_008/mix.yaml
python3 ai/train/train_rfdetr.py --dataset ai/datasets/dataset_v0.2 --layout /data/ika/experiments/EXP_AI_008/rfdetr_mix \
  --experiment EXP_AI_008 --run nano_e10_b4x4 --epochs 10 --batch-size 4 --grad-accum-steps 4
# fine-tuned (ft) and zero-shot control (zs), same env, both test splits
python3 ai/eval/eval_candidates_coco.py --backend rfdetr --variant nano [--weights .../checkpoint_best_total.pth] \
  --dataset ai/datasets/dataset_v0.{2,1} --experiment EXP_AI_008_{ft,zs}_dataset_v0.{2,1}
python3 ai/eval/operating_point.py ... --thresholds 0.5
```

## Sonuç

Validation curve ([val_curve.json](val_curve.json)), mixed-valid mAP50:95 by epoch: 0.564, 0.588, 0.603, 0.609, 0.608, **0.612 (epoch 5, best)**, 0.606, 0.603, 0.609, 0.605. It peaks mid-run and drifts slightly down afterwards. This is milder than the epoch-1 peak in EXP_AI_003.

**Pre-registered criteria (test splits, same env):**

| # | Criterion | zero-shot | fine-tuned | Δ | Required | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | v0.2 test AP | 0.6071 | 0.6808 | +0.0737 | ≥ +0.03 | **pass** |
| 2 | v0.2 test backpack AP | 0.3916 | 0.7123 | +0.3207 | ≥ +0.10 | **pass** |
| 3 | v0.1 test AP | 0.4044 | 0.3908 | −0.0136 | ≥ −0.02 | **pass** (close to the limit) |

The zero-shot control reproduces the earlier numbers: v0.2 test AP 0.607 here versus 0.608 with ONNX in EXP_AI_007, and v0.1 test AP 0.404.

**Per-class AP**

| Test set | Model | person | car | truck | backpack |
| --- | --- | --- | --- | --- | --- |
| v0.2 (held-out models) | zero-shot | 0.526 | 0.856 | 0.655 | 0.392 |
| v0.2 (held-out models) | fine-tuned | 0.570 | 0.812 | 0.629 | **0.712** |
| v0.1 (photos) | zero-shot | 0.561 | 0.424 | 0.409 | 0.223 |
| v0.1 (photos) | fine-tuned | 0.541 | 0.396 | 0.395 | 0.232 |

**Precision / recall at score ≥ 0.5** ([metrics_operating_point_*.json](.)):

| Test set | Model | person P / R | car P / R | truck P / R | backpack P / R | micro P / R / F1 |
| --- | --- | --- | --- | --- | --- | --- |
| v0.2 | zero-shot | 0.986 / 0.780 | 0.974 / 0.865 | 0.974 / 0.503 | 1.000 / 0.180 | 0.980 / 0.683 / 0.805 |
| v0.2 | fine-tuned | 0.955 / 0.845 | 0.865 / 0.794 | 0.673 / 0.678 | 1.000 / **0.902** | 0.866 / 0.799 / 0.831 |
| v0.1 | zero-shot | 0.945 / 0.630 | 0.870 / 0.505 | 0.781 / 0.383 | 0.789 / 0.234 | 0.929 / 0.593 / 0.724 |
| v0.1 | fine-tuned | 0.930 / 0.624 | 0.854 / 0.507 | 0.778 / 0.399 | 0.652 / 0.322 | 0.910 / 0.592 / 0.717 |

What this shows:

- The inert marker class is now detected on held-out simulated objects: backpack recall at 0.5 rose from 0.18 to 0.90.
- The cost on the v0.2 test is in vehicle precision. Truck precision fell from 0.97 to 0.67 and car precision from 0.97 to 0.87: more vehicles are found, but they are confused more often. The test pool has only 1 car model and 2 truck models.
- On photos the change is small and mixed: micro F1 went from 0.724 to 0.717, and backpack recall rose while its precision fell.
- The scores are calibrated differently after fine-tuning. The 0.5 threshold therefore has to be re-chosen on val (EXP_AI_006/007 method) before deployment.

## Karar

Per the pre-registered rule, the fine-tuned checkpoint is now the **candidate** to replace the zero-shot model. The ROS node still runs the zero-shot ONNX. Switching needs a separate deployment task:

1. ONNX export of the fine-tuned checkpoint.
2. An EXP_AI_004-style PyTorch/ONNX equivalence check.
3. A node class mapping for the contiguous 0–3 fine-tuned head instead of COCO ids, using a `classes.yaml` source mapping or a model-specific map.
4. A threshold chosen on val.
5. A new `model_version` label.

## Limitations / Threats to Validity

- One run and one seed. The 10-epoch schedule was reused from EXP_AI_003 without tuning.
- The simulated test has few object models (2+1 car, 2+2 truck), so the per-class sim numbers are model-specific.
- Simulation and internet photos only. There is no real rover-camera evidence (see the `dataset_v0.2` sim-to-real boundary).
- The v0.1 regression is −0.014, inside the −0.02 limit but not zero.
