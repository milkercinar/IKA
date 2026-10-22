# EXP_AI_002 — Zero-shot YOLOX-S and RF-DETR-Nano on dataset_v0.1 test

## Deney Başlığı

Candidate comparison for the visual detection track (MVP I2, task `AI-BASELINE-001`), using the same protocol and split as [EXP_AI_001](../EXP_AI_001/README.md).

## Hipotez / Soru

Do the two license-clean (Apache-2.0) candidates beat the torchvision reference, and what are the accuracy/latency/footprint trade-offs that should decide the fine-tune and later ONNX/Jetson candidate? No pass/fail threshold was defined; this is an observation used for a human decision.

## Ortam

Offline evaluation (no Fake/Gazebo/Bench/Field mode; no ROS).

- Experiment ID: `EXP_AI_002`
- Tarih/saat: 2026-10-22 (UTC timestamps in the metrics files)
- Araştırmacı: Mustafa İlker Çınar (owner); executed by ekip
- Git commit / branch / dirty state: `c72fad38469592abd746e7f96222eff438c609bd` / `feature/ai-i2-candidates` / clean
- Container image: `ika-dev-ai` `sha256:78d93752f309…` (Python 3.10.12, torch 2.14.1+cu130, numpy 1.26.4, system cv2 4.5.4, pycocotools 2.0.11)
- Candidate packages (not in the team image): installed with `PYTHONUSERBASE=${IKA_DATA_ROOT}/pyenv/exp_ai_002`; exact versions in [requirements-exp-ai-002.lock.txt](../../eval/requirements-exp-ai-002.lock.txt) (46 packages, incl. `rfdetr==1.11.2`, `transformers==5.20.2`, `supervision==0.31.1`, `loguru`, `tabulate`, `thop`, `tqdm`). YOLOX source: `Megvii-BaseDetection/YOLOX` commit `6ddff4824372906469a7fae2dc3206c7aa4bbaee` on `PYTHONPATH` (its `setup.py` fails on Jammy setuptools with `canonicalize_version(strip_trailing_zero)`).
- Dataset version: `dataset_v0.1`, split `test` (1994 images), annotated JSON sha256 `0fefcee219f4ed93960d82ef6a772826e0c77f681fb55b1c7d6e1ea143f73d53`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none (`SIMULATION_ONLY`)
- Host: İlker's laptop, Ubuntu 24.04.4 amd64, RTX 3050 Ti Laptop GPU 4 GB, driver 595.99.02
- BOM / CAD / URDF revision, digital-twin fidelity, firmware, as-built: N/A
- YOLOX-S: COCO weights `yolox_s.pth` from release `0.1.1rc0`, sha256 `f55ded7181e1b0c13285c56e7790b8f0e8f8db590fe4edb37f0b7f345c913a30`; 8.97 M params; input 640×640 letterbox; `test_conf` 0.01, NMS 0.65 (YOLOX defaults); code license Apache-2.0.
- RF-DETR-Nano: `rf-detr-nano.pth` (`nano_coco/checkpoint_best_regular.pth`), MD5 `fb6504cce7fbdc783f7a46991f07639f` (matches rfdetr's expected value), sha256 `d8d6b9ee57d4d0ed2b1f305163624712a0532cb7bce0c747317984fc5457440d`; resolution 384; `num_select` 300; threshold 0.0; published size ≈30.5 M params; code and Nano weights Apache-2.0.

## Prosedür

1. Same class mapping as EXP_AI_001 (`person`, `car`, `truck`, `backpack` by COCO name); other classes dropped; top 100 detections per image by score.
2. Batch-1 GPU inference over all 1994 test images; images read with OpenCV (BGR for YOLOX, converted to RGB for RF-DETR as its API requires).
3. pycocotools `COCOeval` bbox; latency includes JPEG decode, preprocess, forward and postprocess, CUDA-synchronized, 10 warm-up images excluded.

```bash
# inside ika-dev-ai with: -v ~/ika_data:/data/ika -e IKA_DATA_ROOT=/data/ika \
#   -e PYTHONUSERBASE=/data/ika/pyenv/exp_ai_002 -e PYTHONPATH=/data/ika/third_party/YOLOX -e RF_HOME=/data/ika/weights/rfdetr
python3 ai/eval/eval_candidates_coco.py --backend yolox --variant yolox-s \
  --weights /data/ika/weights/yolox/yolox_s.pth --dataset ai/datasets/dataset_v0.1 --experiment EXP_AI_002
python3 ai/eval/eval_candidates_coco.py --backend rfdetr --variant nano \
  --dataset ai/datasets/dataset_v0.1 --experiment EXP_AI_002
```

Raw artifacts (outside Git) under `${IKA_DATA_ROOT}/experiments/EXP_AI_002/`: YOLOX-S detections 37,882 (sha256 `889a048cada06171f4fc53d6fdb12d78f6cd2d61ab89ee983f5ce57ac2317e9e`); RF-DETR-N detections 142,971 (sha256 `6034966df41608c45229216dedac4e1e3953aa95b0fd73b7cc0df1976a6ee41f`). Full metrics: [YOLOX-S](metrics_yolox-s_test.json), [RF-DETR-N](metrics_rfdetr-nano_test.json).

## Sonuç

| Model | AP | AP50 | AP75 | AP small | AR100 | person | car | truck | backpack | latency mean / p95 | peak VRAM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| torchvision FRCNN-MNv3 (EXP_AI_001) | 0.273 | 0.495 | 0.263 | 0.127 | 0.402 | 0.440 | 0.285 | 0.267 | 0.100 | 42.9 / 48.1 ms | 313 MB |
| YOLOX-S | 0.363 | 0.574 | 0.387 | **0.236** | 0.528 | 0.542 | 0.411 | 0.356 | 0.143 | **32.0 / 35.4 ms** | **84 MB** |
| RF-DETR-N | **0.404** | **0.628** | **0.414** | 0.224 | **0.589** | **0.561** | **0.424** | **0.409** | **0.223** | 40.2 / 44.8 ms | 154 MB |

- Both candidates clearly beat the reference. RF-DETR-N is the most accurate overall (+4.1 AP over YOLOX-S) and especially on the weak `backpack` class (0.223 vs 0.143 AP; AP50 0.413 vs 0.282).
- YOLOX-S is the lightest and fastest on this laptop (≈31 FPS end-to-end, 84 MB allocated VRAM, 9 M params) and slightly better on small objects overall.
- All latency values are single-laptop desktop observations; they are not Jetson or TensorRT results.

## Ölçümler

See the table above and the metric JSON files (full AP/AR breakdown and per-class AP/AP50).

## Limitations / Threats to Validity

- **Score cut-off differs:** YOLOX uses its default `test_conf` 0.01 before NMS; RF-DETR keeps all queries (threshold 0.0, top 100 by score). Lower cut-offs usually raise COCO AP slightly, so YOLOX may be marginally under-reported relative to RF-DETR.
- **Possible checkpoint-selection bias:** the RF-DETR file is named `checkpoint_best_regular`; if "best" was chosen on COCO `val2017`, it is mildly optimistic on our `val2017`-derived test split. Not verifiable from the published files.
- All three models were pretrained on COCO `train2017`, which contains every `dataset_v0.1` train/val image; fine-tuning must be judged on the test split only.
- Internet-photo domain; no Gazebo/rover-camera evidence; no negative images.
- Maintenance: YOLOX's last upstream commit is June 2025 and it cannot be pip-installed on Jammy without a workaround; RF-DETR is actively released but pulls large dependencies (`transformers` 5.x) that would grow the team image.

## Sonraki Aksiyon

- Human decision (İlker): pick the fine-tune/ONNX candidate. Then add only that model's pinned dependencies to `docker/Dockerfile.ai`, run a first fine-tune on `dataset_v0.1` train/val, and report on test (`EXP_AI_003`).
