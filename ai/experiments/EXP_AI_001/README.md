# EXP_AI_001 — Zero-shot torchvision Faster R-CNN MobileNetV3-FPN on dataset_v0.1 test

## Deney Başlığı

Reference zero-shot COCO-pretrained detector on the `dataset_v0.1` test split (MVP I2, task `AI-BASELINE-001`).

## Hipotez / Soru

What do an off-the-shelf, license-clean, dependency-free COCO detector's accuracy and laptop latency look like on our four classes before any fine-tuning? The number is a **reference point** for later candidates (YOLOX-S, RF-DETR-N) and for fine-tuning; no pass/fail threshold was defined, so this is an observation, not an acceptance result.

## Ortam

Offline evaluation (no Fake/Gazebo/Bench/Field mode; no ROS).

- Experiment ID: `EXP_AI_001`
- Tarih/saat: 2026-10-21 (final run on a clean tree, UTC timestamp in the metrics file)
- Araştırmacı: Mustafa İlker Çınar (owner); executed by ekip
- Git commit / branch / dirty state: `f89de9e2869ffa7c4b74ede6508a2aba251c5fff` / `feature/ai-i2-baseline` / clean
- Container image / config: `ika-dev-ai` image `sha256:78d93752f309…` (rebuilt 2026-10-21 on a newer `ros:humble-ros-base-jammy` base; Python 3.10.12, torch 2.14.1+cu130, torchvision 0.29.1+cu130, pycocotools 2.0.11)
- World/environment: N/A
- Dataset version: `dataset_v0.1`, split `test` (1994 COCO val2017 images), annotated JSON sha256 `0fefcee219f4ed93960d82ef6a772826e0c77f681fb55b1c7d6e1ea143f73d53`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none (no project hardware; `SIMULATION_ONLY`)
- Host: İlker's laptop, Ubuntu 24.04.4 amd64, NVIDIA GeForce RTX 3050 Ti Laptop GPU 4 GB, driver 595.99.02
- BOM revision / CAD revision / URDF/Xacro revision: N/A
- Digital-twin fidelity: N/A
- Firmware/driver version: N/A
- As-built deviation: N/A
- Model: `fasterrcnn_mobilenet_v3_large_fpn`, weights `COCO_V1` (`fasterrcnn_mobilenet_v3_large_fpn-fb6a3cc7.pth`, sha256 `fb6a3cc702b1df54c18a44b26708cd083614211062d0c36d2ca7bf9270df3533`); 19.4 M params; torchvision-reported COCO val2017 box mAP 32.8 (80 classes). Code license BSD-3-Clause.

## Prosedür

1. Weights downloaded by torchvision into `${IKA_DATA_ROOT}/torch_cache`.
2. Model label names mapped to dataset classes by `classes.yaml` source names: `person→1`, `car→2`, `truck→3`, `backpack→4`; all other COCO categories dropped.
3. Batch-1 GPU inference over all 1994 test images with `weights.transforms()`; no score threshold (COCO protocol, max 100 detections/image from the model).
4. pycocotools `COCOeval` bbox on the 4-class ground truth; crowd regions act as ignore regions.
5. Latency = JPEG decode + preprocess + forward + postprocess, CUDA-synchronized, first 10 images excluded as warm-up.

Command (inside `ika-dev-ai`, data root mounted at `/data/ika`):

```bash
python3 ai/eval/eval_torchvision_coco.py --dataset ai/datasets/dataset_v0.1 --split test \
  --model fasterrcnn_mobilenet_v3_large_fpn --experiment EXP_AI_001
```

Raw artifacts (outside Git): `${IKA_DATA_ROOT}/experiments/EXP_AI_001/fasterrcnn_mobilenet_v3_large_fpn/detections_test.json` (33,799 detections, sha256 `4e603bb32cc1f17396a35953761bab2aeb18a3eaafccdb08e2bcf89706eb2ebe`). Full metrics: [metrics_fasterrcnn_mobilenet_v3_large_fpn_test.json](metrics_fasterrcnn_mobilenet_v3_large_fpn_test.json).

## Sonuç

- Overall 4-class **AP 27.3**, AP50 49.5, AP75 26.3 on `dataset_v0.1` test.
- `person` is strongest (AP 44.0); `car` 28.5 and `truck` 26.7 are moderate; **`backpack` is weak (AP 10.0, AP50 23.8)**, consistent with small, often occluded objects (overall AP_small 12.7 vs AP_large 49.3).
- Laptop desktop baseline: mean ≈ 43–50 ms/image (≈ 20–23 FPS), p95 ≈ 48–78 ms, peak allocated VRAM 313 MB.
- Reproducibility: two runs (dirty tree, then clean commit `f89de9e`) produced byte-identical detections (same sha256) and identical metrics. Latency varied between runs (mean 50.2 ms vs 42.9 ms; p95 77.7 vs 48.1 ms); timing is laptop-load dependent.
- The torchvision-reported 32.8 mAP is over 80 COCO classes and is **not comparable** to this 4-class AP.

## Ölçümler

| Metrik | Değer | Not |
| --- | --- | --- |
| AP (IoU .50:.95) | 0.273 | 4 classes, 1994 images |
| AP50 | 0.495 | |
| AP75 | 0.263 | |
| AP small / medium / large | 0.127 / 0.350 / 0.493 | |
| AR100 | 0.402 | |
| person AP / AP50 | 0.440 / 0.721 | |
| car AP / AP50 | 0.285 / 0.542 | |
| truck AP / AP50 | 0.267 / 0.481 | |
| backpack AP / AP50 | 0.100 / 0.238 | weakest class |
| Latency mean / p95 (clean run) | 42.9 / 48.1 ms | laptop, batch 1, end-to-end per image; not Jetson |
| Peak VRAM (allocated) | 312.9 MB | `torch.cuda.max_memory_allocated` |

## Limitations / Threats to Validity

- COCO-pretrained weights were trained on COCO `train2017`; the test split is `val2017`, so zero-shot test metrics are valid, but **dataset_v0.1 train/val images were seen in pretraining** — later fine-tuning must be judged on test only.
- Internet-photo domain; says nothing yet about Gazebo or future rover camera images.
- No negative images in the dataset, so false positives on empty scenes are not measured.
- Latency includes JPEG decode on CPU and is a single-laptop observation; peak VRAM excludes CUDA context overhead.

## Sonraki Aksiyon

- `EXP_AI_002`: evaluate YOLOX-S and RF-DETR-N zero-shot on the same split after a throwaway-container dependency check, then choose the fine-tune/ONNX candidate.
