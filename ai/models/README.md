# Detector model cards and ONNX files

Each `*.yaml` here is a **model card** for one deployable detector. It holds the ONNX sha256, the `model_version` / `dataset_version` labels, the logit → `class_id` map and the measured `score_threshold`. `rover_perception` installs the cards and reads them at start-up. Every `*.yaml` in this folder is tested as a card, so other YAML files do not belong here.

| `model:=` | Card | Classes | Threshold | Evidence |
| --- | --- | --- | --- | --- |
| `finetuned` (default) | `rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml` | `person`, `car`, `truck`, `backpack` | 0.40 | [EXP_AI_008](../experiments/EXP_AI_008/README.md), [EXP_AI_009](../experiments/EXP_AI_009/README.md) |
| `zeroshot` (rollback) | `rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1.yaml` | same four, from the COCO head | 0.5 | [EXP_AI_004](../experiments/EXP_AI_004/README.md), [EXP_AI_006](../experiments/EXP_AI_006/README.md) |

The model only knows these four classes. An unknown upright object can be reported as `person`: a toy dog model in Gazebo was reported as `person` in 228 of 228 frames (exploratory run, 2026-11-25, `workspaces/ai_perception/HANDOFF.md`). Vehicle motion does not depend on detections; Nav2 and the safety layer use the LiDAR.

## Getting the ONNX files

The ONNX files are not in Git: the fine-tuned file is 113 MB, above GitHub's 100 MB file limit. [`ai/tools/fetch_models.sh`](../tools/fetch_models.sh) puts them where the launch files look for them (`$IKA_DATA_ROOT/experiments/EXP_AI_00{9,4}/onnx/rfdetr-nano.onnx`). It installs a file only when its sha256 equals the card's. The detection node also refuses a mismatching file.

```bash
bash ai/tools/fetch_models.sh                       # finetuned, from the GitHub release (needs `gh auth login`)
bash ai/tools/fetch_models.sh all --from /media/usb # or copy from a folder someone handed over
bash ai/tools/fetch_models.sh all --export DIR      # model owner: write the files for --from or for upload
```

- **Release source.** GitHub pre-release [`ai-models-v1`](https://github.com/oguzhanelmas0/IKA/releases/tag/ai-models-v1), published 2026-11-26. It holds the two ONNX files only and is tagged on `develop` `694b17c`, which has the matching cards. It is not a software release (`docs/04_software/GIT_WORKFLOW.md`; ADR 2026-11-24 "R11/R15 Algılama"). A new model gets a new tag (`ai-models-v2`, …) together with its card. `--from` stays as the offline fallback.
- **Files to hand over.** The model owner exports them (`--export`). For the GitHub release the asset names are the same.

## Running detection on another machine (simulation)

Prerequisites, all from [DOCKER_AND_DEVCONTAINER.md](../../docs/04_software/DOCKER_AND_DEVCONTAINER.md):
- the personal `.env` profile;
- the built `ika-dev-sim` and `ika-dev-ai` images (`--profile sim build`, `--profile ai build`);
- a local `docker/docker-compose.override.yml`, copied from the example. For the windows, give the `ai` service the same `DISPLAY` and X11 mount as `sim`.

Then, from the repository root:

1. `bash ai/tools/fetch_models.sh`
2. `bash ai/tools/demo_perception.sh start` opens Gazebo, test objects, RViz, the detection and colorizer nodes and the detection viewer. `bash ai/tools/demo_perception.sh stop` closes them.

Without windows, `ai/tools/record_ground_station_sample.sh` runs the same chain headless.

**With the rover bringup (no AI container).** Since ADR 2026-11-24 the sim image has `onnxruntime` (rebuild it after pulling: `--profile sim build`), and `sim.launch.py` starts the perception nodes on request:

```bash
ros2 launch rover_bringup sim.launch.py detections:=true colorized_points:=true   # detections_model:=finetuned|zeroshot
```

- **Missing model or runtime.** Without the model file or `onnxruntime` the simulation still starts. The launch log says why the detector is not started and points to `fetch_models.sh`.
- **Defaults.** Both arguments default to `false`.
