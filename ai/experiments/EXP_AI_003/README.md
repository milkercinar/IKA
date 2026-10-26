# EXP_AI_003 — RF-DETR-Nano fine-tune on dataset_v0.1 (10 epochs)

## Deney Başlığı

First fine-tune of the selected candidate (RF-DETR-N) on `dataset_v0.1` train, model selection on val, final report on test (MVP I2, task `AI-BASELINE-001`).

## Hipotez / Soru

Does fine-tuning the COCO-pretrained RF-DETR-N head/backbone on our 4-class subset improve test accuracy over the zero-shot model from [EXP_AI_002](../EXP_AI_002/README.md) (AP 0.404)? Expected gain was small because COCO pretraining already saw every train/val image and all four classes. No pass threshold was predefined; this is an observation.

## Ortam

Offline training/evaluation (no Fake/Gazebo/Bench/Field mode; no ROS).

- Experiment ID: `EXP_AI_003`
- Tarih/saat: training 2026-10-26 13:31:39–14:42:50 UTC (71 min); evaluation afterwards
- Araştırmacı: Mustafa İlker Çınar (owner; delegated the model choice); executed by ekip
- Git: training at `5329d35b9edc61ebd2c2148dc0c1a9f44a79ccda` (clean); test evaluation at `638f660a90793e411b73b5198e79fa0bc00fccbc` (clean, adds fine-tuned class mapping) on `feature/ai-i2-finetune`
- Container: `ika-dev-ai` `sha256:78d93752f309…` with `PYTHONUSERBASE=${IKA_DATA_ROOT}/pyenv/exp_ai_003`; 70 pinned packages in [requirements-exp-ai-003.lock.txt](../../eval/requirements-exp-ai-003.lock.txt) (`rfdetr[train]==1.11.2`, `pytorch-lightning 2.6.6`, `torchmetrics 1.8.2`; this env also brings `opencv-python-headless 4.11.0.86` and `setuptools 84.2.1`, used only for training/evaluation, never for ROS)
- Compose: extra local override `shm_size: 2gb` (DataLoader workers; `compose run` has no `--shm-size`)
- Dataset: `dataset_v0.1` via `ai/datasets/tools/export_rfdetr_layout.py` (`processed/rfdetr_coco`, 8000 / 1000 / 1994 images)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none used. (Project mode is `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`; the reported Jetson was not used.)
- Host: İlker's laptop, Ubuntu 24.04.4, RTX 3050 Ti Laptop 4 GB, driver 595.99.02
- BOM/CAD/URDF/fidelity/firmware/as-built: N/A
- Start weights: RF-DETR-N COCO `rf-detr-nano.pth` (MD5 `fb6504cce7fbdc783f7a46991f07639f`)
- Training config ([run_config.json](run_config.json)): epochs 10, batch 4 × grad-accum 4 (effective 16), lr 1e-4, lr_encoder 1.5e-4, weight decay 1e-4 (default), EMA on (default), seed 20261021, num_workers 2, resolution 384; peak allocated VRAM 2697 MB
- Selected checkpoint: `checkpoint_best_total.pth` (best validation epoch), sha256 `74168b272f41835b5887e25bed5dbcf807c0b81ec820e4f7fa97f54ca757c7f4`

## Prosedür

```bash
python3 ai/datasets/tools/export_rfdetr_layout.py ai/datasets/dataset_v0.1
# training (in ika-dev-ai, data root at /data/ika, PYTHONUSERBASE=/data/ika/pyenv/exp_ai_003, shm 2gb)
python3 ai/train/train_rfdetr.py --dataset ai/datasets/dataset_v0.1 --experiment EXP_AI_003 \
  --run nano_e10_b4x4 --epochs 10 --batch-size 4 --grad-accum-steps 4
# test evaluation with the same protocol as EXP_AI_001/002
python3 ai/eval/eval_candidates_coco.py --backend rfdetr --variant nano \
  --weights /data/ika/experiments/EXP_AI_003/nano_e10_b4x4/checkpoint_best_total.pth \
  --dataset ai/datasets/dataset_v0.1 --experiment EXP_AI_003
# control: zero-shot RF-DETR-N re-run in the same exp_ai_003 env
python3 ai/eval/eval_candidates_coco.py --backend rfdetr --variant nano \
  --dataset ai/datasets/dataset_v0.1 --experiment EXP_AI_003_zeroshot_env003
```

Raw artifacts (outside Git): `${IKA_DATA_ROOT}/experiments/EXP_AI_003/nano_e10_b4x4/` (checkpoints, `metrics.csv`), test detections 199,400 (sha256 `e4f7d98563da92865518a6ece0337feec697135593c8dedaca0b1aa5a92d021d`).

## Sonuç

**Fine-tuning did not improve accuracy.** On the test split the fine-tuned model is 1.3 AP below the zero-shot model.

| Model (dataset_v0.1 test) | AP | AP50 | AP75 | AP small | AR100 | person | car | truck | backpack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RF-DETR-N zero-shot (EXP_AI_002; identical in exp_ai_003 env) | **0.404** | **0.628** | **0.414** | **0.224** | **0.589** | **0.561** | **0.424** | **0.409** | **0.223** |
| RF-DETR-N fine-tuned, best val epoch (EXP_AI_003) | 0.391 | 0.605 | 0.397 | 0.208 | 0.581 | 0.547 | 0.403 | 0.394 | 0.221 |

Validation curve ([val_curve.json](val_curve.json)): mAP50:95 0.427 (epoch 0) → **0.435 (epoch 1, best)** → steady decline to 0.420 (epoch 9), while mean training loss kept falling (4.75 → 4.24). This is the over-fitting pattern on a dataset the backbone had already seen; regular and EMA validation values were identical in every epoch.

- The zero-shot control re-run in the training env produced byte-identical detections to EXP_AI_002 (sha256 `6034966df416…`), so the accuracy gap is due to fine-tuning, not the environment.
- **Latency is environment-dependent:** the same zero-shot model measured 17.8 ms mean in `exp_ai_003` vs 40.2 ms in `exp_ai_002` (fine-tuned: 17.9 ms). The timing includes JPEG decode and the two envs load different OpenCV builds; only same-env comparisons (EXP_AI_002 YOLOX-S vs RF-DETR-N) are meaningful. Accuracy numbers are unaffected.

## Ölçümler

See the table above, [metrics_rfdetr-nano-finetuned_test.json](metrics_rfdetr-nano-finetuned_test.json) and [metrics_rfdetr-nano-zeroshot-env003_test.json](metrics_rfdetr-nano-zeroshot-env003_test.json).

## Limitations / Threats to Validity

- COCO pretraining included all `train2017` images, i.e. the whole train/val split; validation mAP is therefore optimistic and fine-tuning mostly re-fits seen data.
- One run, one seed, one hyper-parameter set (default lr, 10 epochs, no early stopping, no learning-rate schedule tuning, no class-weighting). A lower lr, frozen backbone or 1–2 epochs might avoid the drop; not tested.
- Internet-photo domain only; the expected benefit of fine-tuning is on new domains/classes (Gazebo or rover-camera images, `barrel`/`helmet`), which `dataset_v0.1` does not contain.

## Sonraki Aksiyon

- Keep the **zero-shot RF-DETR-N COCO model filtered to the four classes** as the current visual model (AP 0.404). The fine-tune pipeline (`export_rfdetr_layout.py`, `train_rfdetr.py`) is verified and reserved for `dataset_v0.2` (Gazebo/synthetic domain and new inert classes).
- Next MVP: ONNX export of RF-DETR-N and ONNX-vs-PyTorch output equivalence plus desktop timing in one fixed env (`EXP_AI_004`).
