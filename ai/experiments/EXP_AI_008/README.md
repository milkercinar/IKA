# EXP_AI_008 — RF-DETR-N fine-tune on dataset_v0.2 sim + dataset_v0.1 photo subset

Status: PRE-REGISTERED. The criteria below were committed before training started. Results will be appended below them; the criteria will not be edited.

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
