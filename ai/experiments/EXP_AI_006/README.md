# EXP_AI_006 — Precision/recall of the detection node's score threshold

## Deney Başlığı

What the ROS node's `score_threshold` (0.5) means on `dataset_v0.1` test: per-class precision, recall and F1 at fixed thresholds 0.30–0.70 for the current visual model (zero-shot RF-DETR-N, ONNX FP32), task `AI-OPPOINT-001`.

## Hipotez / Soru

AP summarises all thresholds, but the node publishes only detections with score ≥ `score_threshold`. The deadline item W02 asks for precision and recall; EXP_AI_001–004 reported AP/AR only. Question: precision/recall at 0.5, and how they trade off around it. No acceptance threshold; this is a measurement used to document the default.

## Ortam

Offline evaluation, no ROS, no model run.

- Experiment ID: `EXP_AI_006`
- Tarih: 2026-11-04
- Araştırmacı: Mustafa İlker Çınar (owner); executed by ekip
- Git: branch `feature/ai-operating-point` from `origin/develop` `92dfec5`; script `ai/eval/operating_point.py`
- Container: `ika-dev-ai` `sha256:78d93752f309…` (numpy 1.26.4, PyYAML)
- Inputs: `dataset_v0.1` test (1994 images) GT sha256 `0fefcee219f4ed93…`; EXP_AI_004 ONNX CPU detections `detections_test.json` sha256 `06a6bb3a22b1310b…` (the same pre/post-processing as the node, top-300 per image)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none. Host: İlker's laptop (CPU only for this step).
- Model: `rfdetr-nano.onnx` sha256 `06b14d3e…356698c`, `model_version` `rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1`.

## Prosedür

```bash
# inside ika-dev-ai with -v ~/ika_data:/data/ika
python3 ai/eval/operating_point.py \
  --gt /data/ika/datasets/dataset_v0.1/annotated/test.json \
  --detections /data/ika/experiments/EXP_AI_004/onnx-cpu/detections_test.json \
  --classes ai/datasets/dataset_v0.1/metadata/classes.yaml \
  --experiment EXP_AI_006 --out ai/experiments/EXP_AI_006/metrics_operating_point_test.json
```

Matching: IoU ≥ 0.5; per image and class, detections in descending score are greedily matched to the unmatched non-crowd box with the highest IoU (TP) or counted as FP; a detection overlapping only a crowd region (IoA ≥ 0.5) is ignored; unmatched non-crowd boxes are FN. This is not identical to COCOeval's area-range/maxDets rules, so it is not an AP re-computation.

## Sonuç

| score ≥ | person P / R | car P / R | truck P / R | backpack P / R | micro P | micro R | micro F1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.30 | 0.798 / 0.769 | 0.635 / 0.691 | 0.539 / 0.577 | 0.500 / 0.435 | 0.755 | 0.743 | 0.749 |
| 0.35 | 0.856 / 0.730 | 0.728 / 0.647 | 0.631 / 0.510 | 0.566 / 0.360 | 0.823 | 0.701 | **0.757** |
| 0.40 | 0.898 / 0.699 | 0.793 / 0.600 | 0.706 / 0.460 | 0.645 / 0.289 | 0.873 | 0.665 | 0.755 |
| 0.45 | 0.925 / 0.665 | 0.838 / 0.560 | 0.753 / 0.419 | 0.739 / 0.272 | 0.906 | 0.631 | 0.744 |
| **0.50 (node default)** | 0.945 / 0.630 | 0.870 / 0.506 | 0.781 / 0.383 | 0.789 / 0.234 | 0.929 | 0.593 | 0.724 |
| 0.55 | 0.957 / 0.598 | 0.904 / 0.459 | 0.832 / 0.349 | 0.797 / 0.213 | 0.946 | 0.559 | 0.703 |
| 0.60 | 0.968 / 0.563 | 0.922 / 0.425 | 0.888 / 0.319 | 0.880 / 0.184 | 0.959 | 0.524 | 0.678 |
| 0.70 | 0.978 / 0.489 | 0.954 / 0.352 | 0.962 / 0.252 | 0.933 / 0.117 | 0.975 | 0.452 | 0.617 |

(0.65 row in the metrics file.) At the node default 0.5 the published detections are precise (micro P 0.93) but miss about 40 % of objects (micro R 0.59); backpack recall is only 0.23. F1 is nearly flat between 0.30 and 0.45 (0.744–0.757) and peaks at 0.35. Lowering to 0.40 would raise person recall 0.63 → 0.70 at person precision 0.95 → 0.90.

Decision in this record: the default stays 0.5 and is now documented with this curve, because (a) these are internet photos (COCO domain), not rover-camera or simulation images, so the optimum here does not transfer; (b) detections are situational-awareness output, not part of the safety chain; (c) `dataset_v0.2` (sim/synthetic, I5) is where a field-like operating point should be chosen. The threshold remains a ROS parameter.

## Ölçümler

[metrics_operating_point_test.json](metrics_operating_point_test.json)

## Limitations / Threats to Validity

- Same dataset caveats as EXP_AI_001–004: internet-photo domain; RF-DETR's COCO pretraining overlaps dataset_v0.1 train/val sources.
- Greedy matching at a single IoU 0.5; no small/medium/large split and no confidence intervals.
- Offline: no camera latency, motion blur or simulated rendering.

## Sonraki Aksiyon

- Repeat on `dataset_v0.2` (sim/synthetic) and choose the field-like operating point there (I5 second slice).
