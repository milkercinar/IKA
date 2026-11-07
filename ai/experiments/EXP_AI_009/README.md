# EXP_AI_009 — Deploying the EXP_AI_008 fine-tuned model: ONNX equivalence, threshold, node switch

Status: PRE-REGISTERED. The rules below were committed before the equivalence run and the threshold sweep; results will be appended, rules not edited.

## Question

Can the EXP_AI_008 candidate (`checkpoint_best_total.pth`, sha256 `1b21e3a6…`) replace the zero-shot model in `/perception/detections` without changing the ROS contract?

## Already measured before pre-registration (used only to fix the class mapping)

- ONNX export (`RFDETRNano(pretrain_weights=…).export(opset_version=17)`, `exp_ai_004` env): `rfdetr-nano.onnx` sha256 `3d5ab2c911571fc2…`. Outputs `dets [1,300,4]` and `labels [1,300,5]`. `class_names` are `[person, car, truck, backpack]`.
- Logit index mapping, decided empirically on the v0.2 test:
  - Index 0..3 = person, car, truck, backpack gives AP 0.6803. This equals the PyTorch result of 0.6808.
  - The 1-based alternative gives AP 0.0623.
  - Index 4 is not a class.

## Pre-registered rules

1. **Equivalence.** The same test as EXP_AI_004, on the v0.2 test, with `--compare-torch 200 --torch-weights <checkpoint>`. Both conditions must hold:
   - v0.2 test AP of ONNX within ±0.002 of PyTorch (0.6808).
   - Every PyTorch detection with score ≥ 0.5 is matched by a same-class ONNX detection with IoU ≥ 0.5.
2. **Threshold.** Run `operating_point.py` on ONNX detections for v0.2 val (200) and v0.1 val (1000) at 0.30, 0.35, …, 0.70.
   - Take the threshold with the highest mean micro-F1 over the two val sets.
   - If 0.5 is within 0.01 of that maximum, keep 0.5.
   - Note: 200 of the v0.1 val images were in EXP_AI_008's checkpoint-selection set, which is a small optimistic bias for v0.1 val.
3. **Switch.** If rule 1 passes:
   - The node's default model card becomes the fine-tuned card.
   - `model_version` becomes `rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2`.
   - `dataset_version` becomes `dataset_v0.2+dataset_v0.1`, the training data.
   - The zero-shot card stays available for rollback.
   - If rule 1 fails, the node keeps the zero-shot model.
4. **Node acceptance** (with either card):
   - `colcon test` passes.
   - The ROS test sees the contract topic, type, frame and QoS, and the version parameters taken from the card.
   - A Gazebo live run still publishes.
