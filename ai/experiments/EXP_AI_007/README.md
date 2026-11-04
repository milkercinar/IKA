# EXP_AI_007 — Current visual model on the Gazebo-rendered dataset_v0.2

## Deney Başlığı

The current visual model (zero-shot RF-DETR-N, ONNX FP32, the same file and pre/post-processing as the ROS node) is evaluated on `dataset_v0.2`, which is rendered in Gazebo from the rover front-camera viewpoint. The operating point is chosen on val and reported on test. MVP I5 second slice, task `AI-DATASET-002`.

## Hipotez / Soru

1. How do AP and per-class precision/recall on simulated rover-camera images compare with `dataset_v0.1` (internet photos, EXP_AI_004/006)?
2. Does the simulated data support a different `score_threshold` than 0.5?
3. Which class needs work before the model is useful in the simulated field?

Threshold rule, fixed before looking at test: take the highest micro-F1 on **val**. If it is within 0.01 F1 of 0.5, keep 0.5. Test is reported only at the chosen threshold and for reference.

## Ortam

Offline evaluation of rendered images. No live simulator and no ROS.

- Experiment ID: `EXP_AI_007`
- Tarih: 2026-11-04
- Araştırmacı: Mustafa İlker Çınar (owner); executed by ekip
- Git and code:
  - Branch `feature/ai-i5-dataset-v0.2`, based on `d659a27` (PR #16 head).
  - The evaluator and `operating_point.py` are unchanged from `d659a27`.
  - The tree was dirty only with the new, still uncommitted `dataset_v0.2` definition and `build_sim_dataset.py`. The evaluator records `dirty: true`.
- Container: `ika-dev-ai` `sha256:78d93752f309…` (onnxruntime 1.23.2 CPU, OpenCV 4.5.4, numpy 1.26.4).
- Dataset: `dataset_v0.2`.
  - val: 200 images, annotated sha256 `13ff624d6ee8aa52…`.
  - test: 300 images, annotated sha256 `6452c9b4b481a675…`.
- Model: `rfdetr-nano.onnx`, sha256 `06b14d3e…356698c`, `model_version` `rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1`.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none. The host is İlker's laptop.
- The images were rendered on its RTX 3050 Ti in `ika-dev-sim` (`dataset_v0.2/README.md`). The evaluation ran on CPU.

## Prosedür

```bash
# ika-dev-ai, -v ~/ika_data:/data/ika -e IKA_DATA_ROOT=/data/ika
python3 ai/eval/eval_rfdetr_onnx.py --onnx /data/ika/experiments/EXP_AI_004/onnx/rfdetr-nano.onnx \
  --dataset ai/datasets/dataset_v0.2 --split {val,test} --experiment EXP_AI_007 --tag onnx-cpu-{val,test}
python3 ai/eval/operating_point.py --gt /data/ika/datasets/dataset_v0.2/annotated/{val,test}.json \
  --detections /data/ika/experiments/EXP_AI_007/onnx-cpu-{val,test}/detections_{val,test}.json \
  --classes ai/datasets/dataset_v0.2/metadata/classes.yaml --experiment EXP_AI_007 \
  --out ai/experiments/EXP_AI_007/metrics_operating_point_{val,test}.json \
  --thresholds 0.2 0.25 0.3 0.35 0.4 0.45 0.5 0.6 0.7
```

Detection sha256: val `6e0ecb04a95da870…`, test `ee2b042c3c45d584…`. Raw detections are under `${IKA_DATA_ROOT}/experiments/EXP_AI_007/`.

## Sonuç

**AP (COCOeval)**

| Set | AP | AP50 | AP75 | AP small | AR100 | person | car | truck | backpack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dataset_v0.1 test (EXP_AI_004, photos) | 0.404 | 0.628 | 0.414 | 0.224 | 0.590 | 0.561 | 0.424 | 0.410 | 0.222 |
| dataset_v0.2 val (train-pool models) | 0.492 | 0.613 | 0.543 | 0.082 | 0.758 | 0.662 | 0.513 | 0.579 | 0.214 |
| dataset_v0.2 test (held-out models) | 0.608 | 0.772 | 0.652 | 0.070 | 0.774 | 0.526 | 0.856 | 0.656 | 0.393 |

**Operating point, val (selection)**

| score ≥ | person P / R | car P / R | truck P / R | backpack P / R | micro P | micro R | micro F1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.30 | 0.945 / 0.896 | 0.711 / 0.546 | 0.511 / 0.780 | 0.833 / 0.125 | 0.757 | 0.720 | 0.738 |
| 0.35 | 0.979 / 0.891 | 0.724 / 0.509 | 0.592 / 0.780 | 1.000 / 0.075 | 0.811 | 0.704 | **0.754** |
| 0.40 | 0.979 / 0.886 | 0.754 / 0.481 | 0.605 / 0.758 | 1.000 / 0.075 | 0.825 | 0.691 | 0.752 |
| **0.50** | 0.984 / 0.881 | 0.855 / 0.435 | 0.644 / 0.714 | 1.000 / 0.050 | 0.865 | 0.667 | 0.753 |

The best val F1 is 0.754 at 0.35, and 0.5 gives 0.753. Under the rule above, **`score_threshold` stays 0.5**.

Test at 0.5: micro P 0.980, R 0.683, F1 0.805. Per class: person 0.986 / 0.780, car 0.974 / 0.865, truck 0.974 / 0.503, backpack 1.000 / 0.180.

Findings:

- **Backpack, the inert marker object, is barely detected zero-shot.** Recall at 0.5 is 0.05 on val and 0.18 on test, and AP small is only 0.07–0.08. This class is the main gap.
- **Car and truck results are dominated by single models.**
  - In val, the train-pool SUV is often detected as `truck`. That gives car recall 0.44 and truck precision 0.64. It matches the spike, where the SUV scored car 0.67 / truck 0.40. COCO itself is ambiguous for SUV/pickup.
  - The test pool's Prius is easy (car AP 0.86).
  - With only 2+1 car and 2+2 truck models, per-class differences between val and test reflect the models, not a general trend.
- **Person is strong at 0.5.** Precision is ≥ 0.98; recall is 0.88 on val (train-pool models) and 0.78 on test (Casual female, Nurse).
- Overall AP is higher than on the photo test set (0.49–0.61 vs 0.40). The rendered scenes are simpler: no crowds, clean backgrounds, mostly medium and large objects.

## Ölçümler

- [metrics_rfdetr-nano-onnx-cpu_val.json](metrics_rfdetr-nano-onnx-cpu_val.json) and [metrics_rfdetr-nano-onnx-cpu_test.json](metrics_rfdetr-nano-onnx-cpu_test.json): COCOeval and per-class AP.
- [metrics_operating_point_val.json](metrics_operating_point_val.json) and [metrics_operating_point_test.json](metrics_operating_point_test.json): precision/recall at each threshold.

## Limitations / Threats to Validity

- Simulation only: Gazebo low-poly rendering, one world and few object models. This is not evidence about real images (`dataset_v0.2/README.md`, sim-to-real boundary).
- With 2+1 car models and 2+2 truck models, the per-class numbers have high model-specific variance.
- The CPU timing in the evaluator output is not a deployment figure.

## Sonraki Aksiyon

- Fine-tune on `dataset_v0.2` train, optionally mixed with `dataset_v0.1` train. Select on val, report on the v0.2 test (held-out models) and on the v0.1 test (no regression on photos). The main target is backpack recall and the SUV car/truck confusion. This changes the current-model decision, so it needs the owner's go-ahead in the MVP plan.
- Keep `score_threshold` at 0.5 until a fine-tuned model is selected.
