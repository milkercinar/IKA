# Terrain class from the camera: research plan (MVP I20)

**Status: research started, 2026-12-14.** Owner Mustafa İlker Çınar; written with ekip.

This answers Rover Core's request of 2026-12-04 ([PERCEPTION_DIRECTION_2026-12.md](../13_roadmap/PERCEPTION_DIRECTION_2026-12.md) §3; ADR "2026-12-04 — Algı Yönü, RTK Baz İstasyonu ve Renklendirme Arayüzü").

**What this is not.**
- Nothing here is deployed.
- No topic, frame or schema is invented; a new output comes with its own ADR.
- The visual line's W10 freeze (31 December) is not affected: this work stays offline until then.

## 1. Problem and boundary

- **Problem.** In simulation the LiDAR-only stack cannot tell tall grass from rock, or mud and water from firm ground (EXP_VEG_001–002). Grass of about 11 cm counts as an obstacle.
- **Goal.** The front camera gives a terrain class and a confidence per image region: grass / low vegetation, soil, rock or gravel, water or mud, other.
- **Boundary.** The output is evidence ("this region may be grass, 0.8"). The AI never commands motion and never calls ground safe or cleared. Rover Core decides how evidence enters the map and the safety chain.

## 2. Data: licences checked (2026-12-14)

The project has sponsors, so a non-commercial licence is a risk.

| Dataset | Licence (where it is stated) | Commercial use | Decision |
| --- | --- | --- | --- |
| **GOOSE** (German Outdoor and Offroad Dataset; about 15 000 image + point-cloud frames, 64 classes) | **CC BY-SA 4.0**: "The data is published under the CC BY-SA license" ([goose-dataset.de](https://goose-dataset.de/)) | yes, with attribution and share-alike | **First choice** |
| RELLIS-3D (6 235 labelled images) | CC BY-NC-SA 3.0: "published under the Creative Commons Attribution-NonCommercial-ShareAlike 3.0 License" ([README](https://github.com/unmannedlab/RELLIS-3D)) | no | Not used unless the team confirms purely non-commercial use |
| RUGD | not verified (project page unreachable on 2026-12-14) | unknown | Not used until verified |

**Share-alike.** A model trained on GOOSE and the derived dataset documents are distributed with attribution and under compatible terms. The dataset card records this, as for `dataset_v0.1` (COCO).

## 3. Models (options, not a final choice)

| Option | Licence | Role |
| --- | --- | --- |
| torchvision LR-ASPP or DeepLabV3 with a MobileNetV3 backbone | BSD-3-Clause (torchvision) | **Baseline semantic segmentation**: light, runs on CPU, exports to ONNX like the detector (EXP_AI_004 path) |
| Segment Anything (SAM) / MobileSAM | Apache-2.0 (to re-check at use) | **Labelling aid** for our own images later: SAM cuts regions, a person names them. Not the live classifier: SAM does not know what a region is |
| Ultralytics YOLO segmentation | AGPL-3.0 | Avoided, as for the detector (EXP_AI_002 decision) |
| Self-supervised traversability from the rover's own driving | — | Later; see `docs/15_research/VEGETATION_TRAVERSABILITY.md` |

## 4. Plan

**Phase 0 (December, offline, before or alongside the freeze)**
1. Download the GOOSE 2D image set. Record its size and checksums in a dataset card (`terrain_dataset_v0.1`, following `docs/06_ai_perception/DATASET_STANDARD.md`).
2. Map GOOSE's 64 classes to our 5 terrain groups, using the published GOOSE ontology after download (no class names are guessed here). The mapping file is versioned.
3. Pre-register `EXP_AI_011` before training:
   - baseline LR-ASPP-MobileNetV3, fine-tuned;
   - metrics: per-class IoU and mIoU on a held-out GOOSE split, plus laptop CPU latency per 1280×720 frame;
   - targets written before the run.
4. Train and measure, then report pass or fail as pre-registered.

**Phase 1 (January, with Rover Core)**
- Propose the ROS output in an ADR, in Rover Core's voice for map binding. Options:
  - per-point class labels on the colorized points;
  - a class-image topic.
- Reuse `rover_perception/colorize.py` to project per-pixel class probabilities onto LiDAR points. The same projection and occlusion test are already measured in EXP_FUSION_001–004.
- Use the Gazebo segmentation camera only to test the pipeline; simulated grass is not real grass.

**Phase 2 (real camera, W12 onwards)**
- Record our own field-like images.
- Label them with SAM assistance.
- Fine-tune and measure on our own data.
- Calibration and platform profile keys as proposed in `docs/06_ai_perception/PLATFORM_PROFILE_KEYS.md` (PR #63).

## 5. Risks

- **Domain gap.** German forest roads are not our field. The open-data result is an upper bound for our site, and our own data is needed.
- **Limits of the current setup.** One front camera and a laptop CPU. On the Jetson, latency is measured in I7.
- **Water and mud.** These are hard from appearance alone, and the classes are rare in open datasets.
