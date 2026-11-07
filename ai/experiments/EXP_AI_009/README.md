# EXP_AI_009 — Deploying the EXP_AI_008 fine-tuned model: ONNX equivalence, threshold, node switch

Status: COMPLETED. **Rules 1–4 passed; the node now runs the fine-tuned model by default.** The rules were committed and pushed in `5b79947` (2026-11-07 10:39 +03), before the equivalence run and the threshold sweep. They were not edited afterwards.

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

## Ortam

- Experiment ID: `EXP_AI_009`, 2026-11-07. Owner Mustafa İlker Çınar; executed by ekip.
- Branch: `feature/ai-i9-finetune-deploy`, on top of PR #18.
- Containers:
  - `ika-dev-ai` `sha256:78d93752f309…`. The export and equivalence ran in `exp_ai_004` (`rfdetr[onnx]==1.11.2`); onnxruntime 1.23.2 CPU.
  - `ika-dev-sim` for the live run.
- Hardware: none (laptop). No Jetson.
- ONNX: `${IKA_DATA_ROOT}/experiments/EXP_AI_009/onnx/rfdetr-nano.onnx`, 113.2 MB, sha256 `3d5ab2c911571fc2…`. Not in Git.
- Model cards: [ai/models/](../../models/).

## Sonuç

**Rule 1 — equivalence: pass.**
- v0.2 test AP: ONNX 0.6803, PyTorch 0.6808 (Δ 0.0005).
- On 200 images, all 385 PyTorch detections with score ≥ 0.5 were matched by ONNX. Minimum IoU 0.9999; maximum score difference 0.00008; the top-1 query was equal on every image.
- Raw logits differ (max 1.79) on 11 images, only on low-score queries. This is the same pattern as EXP_AI_004.
- Detections sha256 `fb3a497ce911bc5e…`.

**Rule 2 — threshold: 0.40.** Mean micro-F1 over v0.2 val and v0.1 val:

| score ≥ | v0.2 val F1 | v0.1 val F1 | mean |
| --- | --- | --- | --- |
| 0.30 | 0.929 | 0.702 | 0.816 |
| 0.35 | 0.936 | 0.714 | 0.825 |
| **0.40** | 0.942 | 0.710 | **0.826** |
| 0.45 | 0.945 | 0.700 | 0.823 |
| 0.50 | 0.942 | 0.680 | 0.811 |
| 0.60 | 0.938 | 0.635 | 0.787 |

The value at 0.5 is 0.015 below the best, which is outside the 0.01 margin, so the card sets 0.40.

For reference, the test splits:

| Test, ONNX | score ≥ | person P / R | car P / R | truck P / R | backpack P / R | micro P / R / F1 |
| --- | --- | --- | --- | --- | --- | --- |
| v0.2 | 0.40 | 0.930 / 0.859 | 0.833 / 0.824 | 0.638 / 0.758 | 1.000 / 0.918 | 0.833 / 0.833 / 0.833 |
| v0.1 | 0.40 | 0.883 / 0.686 | 0.770 / 0.598 | 0.659 / 0.466 | 0.523 / 0.423 | 0.849 / 0.659 / 0.742 |
| v0.1 zero-shot (EXP_AI_006) | 0.50 | 0.945 / 0.630 | 0.870 / 0.506 | 0.781 / 0.383 | 0.789 / 0.234 | 0.929 / 0.593 / 0.724 |

ONNX test AP: v0.2 0.6803, v0.1 0.3906.

**Rule 3 — switch: done.**
- `launch/detections.launch.py` defaults to `model:=finetuned`, which loads `ai/models/rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml` and the EXP_AI_009 ONNX.
- `model:=zeroshot` restores the EXP_AI_004 model.
- The node reads everything model-specific from the card: the sha256 check, `model_version`/`dataset_version`, the logit → class map and the default `score_threshold`.

**Rule 4 — node acceptance: pass.**
- `colcon test`: 16 tests, 0 failures. This includes the ROS test with both cards and the model-card tests.
- One run of six fresh and repeated runs had one `test_detection_node` failure that did not reproduce, and its message was not captured. A first-start timeout of the 30 s receive deadline under CPU load is suspected but not proven.

**Live Gazebo** (`rover_bringup sim.launch.py headless:=true`, canonical world; `use_sim_time`):
- Two test-only objects were spawned in front of the rover through the world `create` service; they are not in the world file. "Casual female" (test pool) at 5 m and "JanSport Backpack Red" (test pool) at 3.5 m.
- Topic: one publisher, RELIABLE / VOLATILE / KEEP_LAST 10, frame `camera_front_optical_frame`.
- Ctrl+C: "finished cleanly", 326 ms.

| Live, 60 s / 30 s | messages | frames with person | frames with backpack | other classes | mean score |
| --- | --- | --- | --- | --- | --- |
| fine-tuned (`model:=finetuned`, threshold 0.40) | 436 | 436 | **436** | none | person 0.949, backpack 0.924 |
| zero-shot (`model:=zeroshot`, threshold 0.50) | 208 | 208 | **0** | none | person 0.897 |

Image age with the fine-tuned model: 161 ms mean, 212 ms p95 (sim clock). Node processing was 126 ms with Gazebo on the same CPU.

## Limitations

- The live scene is one static arrangement of two held-out objects. It is a functional check, not an accuracy figure.
- The threshold was selected on val sets that include train-pool models (v0.2) and 200 images from the checkpoint-selection set (v0.1).
- Simulation and photos only; no physical camera. CPU onnxruntime only; Jetson/TensorRT is I7, which is gated.
