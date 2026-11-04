# EXP_AI_004 — RF-DETR-Nano ONNX export, equivalence and desktop timing

## Deney Başlığı

ONNX export of the current visual model (zero-shot RF-DETR-N, filtered to the four `dataset_v0.1` classes) with onnxruntime evaluation, PyTorch-vs-ONNX equivalence and same-environment desktop timing (MVP I3, task `AI-ONNX-001`).

## Hipotez / Soru

1. Does the exported ONNX model, run through a pre/post-processing path written without `rfdetr`, reproduce the PyTorch model's accuracy on `dataset_v0.1` test?
2. What latency does the laptop show for PyTorch GPU vs onnxruntime CPU when both run in the same pinned environment?

Equivalence criterion applied in this record (no threshold existed in the MVP plan; it was written down after the runs, so treat it as a reported check rather than a pre-registered gate): test AP equal to the PyTorch path within ±0.002, and every PyTorch detection with score ≥ 0.5 matched by a same-class ONNX detection with IoU ≥ 0.5. Timing is an observation (no threshold).

## Ortam

Offline evaluation (no Fake/Gazebo/Bench/Field mode; no ROS).

- Experiment ID: `EXP_AI_004`
- Tarih/saat: 2026-11-04 (UTC timestamps in the metrics files)
- Araştırmacı: Mustafa İlker Çınar (owner); executed by ekip
- Git: PyTorch run `3b3f0d47342408066b8d21a4ad6a574076083091`; final ONNX run with confident-detection matching `1fa51d1858cd7942acb8050f1400094bc11e56f4`; both clean, branch `feature/ai-i3-onnx`
- Container: `ika-dev-ai` `sha256:78d93752f309…`; `PYTHONUSERBASE=${IKA_DATA_ROOT}/pyenv/exp_ai_004`, 46 pinned packages in [requirements-exp-ai-004.lock.txt](../../eval/requirements-exp-ai-004.lock.txt) (`rfdetr[onnx]==1.11.2`; adds `onnxsim 0.7.3`, `onnx_graphsurgeon 0.6.1`, `polygraphy 0.53.6`; uses the image's `onnx 1.23.2`, `onnxruntime 1.23.2` and system OpenCV 4.5.4). This single env is used for both timing rows, unlike EXP_AI_002/003.
- Dataset: `dataset_v0.1` test (1994 images), annotated JSON sha256 `0fefcee219f4ed93960d82ef6a772826e0c77f681fb55b1c7d6e1ea143f73d53`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none used (the owner-reported Jetson Orin NX is unverified and was not used)
- Host: İlker's laptop, Ubuntu 24.04.4; GPU RTX 3050 Ti Laptop 4 GB (driver 595.99.02); CPU Intel Core i7-11800H, 16 logical CPUs
- BOM/CAD/URDF/fidelity/firmware/as-built: N/A
- Source weights: RF-DETR-N COCO `rf-detr-nano.pth` (MD5 `fb6504cce7fbdc783f7a46991f07639f`)
- ONNX: `rfdetr-nano.onnx` via `RFDETRNano().export(opset_version=17)`, FP32, 107.8 MB, sha256 `06b14d3e39b133b8466e330b4c417dd81c3ef9c3f900fbd918811b579356698c`; input `input [1,3,384,384]`; outputs `dets [1,300,4]` (cxcywh, normalised) and `labels [1,300,91]` (logits indexed by COCO category id). `onnx.checker` passed.

## Prosedür

```bash
# inside ika-dev-ai with -v ~/ika_data:/data/ika -e IKA_DATA_ROOT=/data/ika \
#   -e PYTHONUSERBASE=/data/ika/pyenv/exp_ai_004 -e RF_HOME=/data/ika/weights/rfdetr
python3 -c "import rfdetr; rfdetr.RFDETRNano().export(output_dir='/data/ika/experiments/EXP_AI_004/onnx', opset_version=17)"
python3 ai/eval/eval_rfdetr_onnx.py --onnx /data/ika/experiments/EXP_AI_004/onnx/rfdetr-nano.onnx \
  --dataset ai/datasets/dataset_v0.1 --experiment EXP_AI_004 --compare-torch 200
python3 ai/eval/eval_candidates_coco.py --backend rfdetr --variant nano \
  --dataset ai/datasets/dataset_v0.1 --experiment EXP_AI_004
```

`eval_rfdetr_onnx.py` does not import `rfdetr` on its main path: OpenCV BGR→RGB, float [0,1], `cv2.resize` bilinear to 384×384 (no letterbox), ImageNet mean/std; sigmoid over `[300, 91]`, stable top-300 over the flattened scores, query = index ÷ 91 and class = index mod 91, cxcywh → xyxy pixels; COCO ids mapped through `classes.yaml` `source.category_id`. `--compare-torch N` runs the PyTorch RF-DETR network on the identical input tensor (CPU) for the first N images.

Raw artifacts (outside Git): `${IKA_DATA_ROOT}/experiments/EXP_AI_004/` (ONNX file, detections; ONNX detections sha256 `06a6bb3a22b1…`, identical across the two full ONNX runs).

## Sonuç

**Both equivalence checks passed.**

| Path (dataset_v0.1 test) | AP | AP50 | AP75 | person | car | truck | backpack |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PyTorch GPU (rfdetr predict) | 0.4044 | 0.6279 | 0.4139 | 0.5613 | 0.4242 | 0.4094 | 0.2227 |
| ONNX CPU (onnxruntime, own pre/post) | 0.4044 | 0.6283 | 0.4140 | 0.5612 | 0.4240 | 0.4101 | 0.2223 |

Equivalence on 200 test images: all **1037** PyTorch detections with score ≥ 0.5 were matched by ONNX (0 unmatched), minimum IoU **0.9997**, maximum score difference **0.0004**; the top-1 query was identical on every image. Raw tensors differ strongly on 17/200 images (max |Δlogit| 3.92, max |Δbox| 0.70) — only on low-score background queries. This is consistent with the DETR two-stage encoder top-k query selection, where tiny numeric differences change which low-ranked proposals are kept; it does not affect confident detections or AP.

| Timing (same env, batch 1, incl. JPEG decode + pre/post) | mean | p95 | FPS | note |
| --- | --- | --- | --- | --- |
| PyTorch GPU, RTX 3050 Ti | 17.4 ms | 18.8 ms | 57 | peak allocated VRAM 154 MB |
| onnxruntime CPU, i7-11800H, default threads | 76.7–89.5 ms | 105.9–112.4 ms | 11–13 | two full runs; laptop CPU load/frequency dependent |

For context only: the simulated front camera is configured at 1280×720, 15 Hz (`config/simulation/sensor_models.yaml`, simulation-only values), i.e. ≈ 67 ms per frame.

## Ölçümler

See the tables and [metrics_rfdetr-nano-onnx-cpu_test.json](metrics_rfdetr-nano-onnx-cpu_test.json), [metrics_rfdetr-nano-pytorch-gpu_test.json](metrics_rfdetr-nano-pytorch-gpu_test.json).

## Limitations / Threats to Validity

- The image's onnxruntime has only the CPU execution provider; no ONNX GPU/CUDA/TensorRT timing was measured. GPU ONNX/TensorRT belongs to the verified Jetson stack.
- CPU timing varied by ≈ 17 % between two full runs; it is a laptop observation, not a deployment figure.
- FP32 only; FP16/INT8 not evaluated. Fixed batch 1 and fixed 384×384 input.
- Same dataset caveats as EXP_AI_001–003 (internet-photo domain, COCO pretraining overlap with train/val).

## Sonraki Aksiyon

- Use `rfdetr-nano.onnx` + the `eval_rfdetr_onnx.py` pre/post path as the basis of the `/perception/detections` ROS node (MVP I4), consuming the Gazebo front camera from Oğuzhan's R3.
