# dataset_v0.1 — Front-Camera Visual Detection

Status: **immutable once merged into `develop`**. Any change to classes, sources, license policy, seed or selection creates `dataset_v0.2` instead.

| Field | Value |
| --- | --- |
| Purpose | First reproducible public-data baseline for front-camera object detection (`/perception/detections`). Used for offline pretrained evaluation and small fine-tuning on a 4 GB laptop GPU. |
| Owner | Mustafa İlker Çınar (AI/Perception, task `AI-DATASET-001`, MVP I1). Prepared with ekip. |
| Created | 2026-10-21 |
| Source / sensor | Public COCO 2017 (`train2017`, `val2017`) Flickr photographs. **Not** İKA camera data; no project camera exists (`SIMULATION_ONLY`). |
| Source acquisition | COCO originals collected by the COCO Consortium (published 2017). Annotation archive downloaded 2026-10-21. |
| License / consent | Annotations CC BY 4.0; images per-row Flickr license, NoDerivs excluded. See [metadata/licenses.md](metadata/licenses.md). No team-collected or personal data. |
| Label format | COCO detection JSON, `bbox` = `[x, y, width, height]` in pixels; crowd regions kept with `iscrowd=1`; COCO segmentation polygons retained for later segmentation work. |
| Classes | `person`, `car`, `truck`, `backpack` (inert marker object). See [metadata/classes.yaml](metadata/classes.yaml). No mine/explosive/ordnance class. |
| Build config | [build_config.yaml](build_config.yaml), seed `20261021` |
| Counts | [metadata/stats.yaml](metadata/stats.yaml); summary below |
| Storage | Definition/metadata in Git. Images and annotated JSON outside Git under `${IKA_DATA_ROOT:-~/ika_data}/datasets/dataset_v0.1/`. Team sharing location: TBD (to agree with Oğuzhan). |
| Checksums | [metadata/checksums.sha256](metadata/checksums.sha256) covers the three annotated JSON files and every image; the source archive SHA-256 is pinned in `build_config.yaml`. |

## Counts (non-crowd boxes / images containing the class)

| Split | Images | person | car | truck | backpack |
| --- | --- | --- | --- | --- | --- |
| train | 8000 | 31270 / 6789 | 9752 / 2655 | 2953 / 1776 | 2802 / 1778 |
| val | 1000 | 3689 / 846 | 1266 / 345 | 376 / 224 | 326 / 222 |
| test | 1994 | 7249 / 1835 | 1354 / 368 | 298 / 171 | 239 / 157 |

## Split Method

- **test** = every eligible COCO `val2017` image (eligible: allowed license and at least one non-crowd box of a dataset class). COCO `val2017` and `train2017` are disjoint official splits, so test never shares an image with train/val.
- **train/val** = 9000 images selected from eligible `train2017` with seed `20261021`: rare classes are satisfied first (`backpack` ≥ 2000, `truck` ≥ 2000, `car` ≥ 3000 images), then the rest is filled randomly. 1000 images go to **val**, stratified by each image's rarest class; the remaining 8000 are **train**.
- Leakage control is limited to COCO's official split boundary. COCO provides no scene/time/location grouping, so near-duplicate photos inside `train2017` cannot be ruled out between train and val (see Limitations).

## Reproduce

Data root outside the repository (host default `~/ika_data`; inside the AI container mount it at `/data/ika`):

```bash
mkdir -p ~/ika_data/sources/coco2017
curl -L -o ~/ika_data/sources/coco2017/annotations_trainval2017.zip \
  http://images.cocodataset.org/annotations/annotations_trainval2017.zip

python3 ai/datasets/tools/build_coco_subset.py build    ai/datasets/dataset_v0.1/build_config.yaml
python3 ai/datasets/tools/build_coco_subset.py download ai/datasets/dataset_v0.1/build_config.yaml
python3 ai/datasets/tools/validate_dataset.py ai/datasets/dataset_v0.1 --with-data --check-images
```

`build` verifies the archive SHA-256 and rewrites only generated files; Git must then show no change in `splits/`, `metadata/provenance.csv` or `metadata/stats.yaml`. Do not run `checksum` again on a frozen version: the committed manifest is the reference that `validate_dataset.py --check-images` verifies. In the container:

```bash
docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.override.yml \
  --profile ai run --rm -v "$HOME/ika_data:/data/ika" -e IKA_DATA_ROOT=/data/ika ai bash
```

Reproducibility evidence (2026-10-21): `build` on the host (Python 3.12) and in `ika-dev-ai` (Python 3.10.12) produced byte-identical split lists, provenance, stats and annotated JSON.

## Known Bias and Limitations

- Internet photographs of everyday urban/indoor scenes, mostly from Flickr; not rough terrain, not the rover's viewpoint/height and not the future front camera's resolution, optics or exposure. Expect a domain gap to Gazebo and future physical camera data.
- `person` dominates; `truck`/`backpack` are over-sampled relative to COCO frequency by the selection rule, which changes class priors.
- Every image contains at least one dataset object; there are no pure background/negative images, so false-positive behaviour on empty terrain is not measured by this version.
- Objects of other COCO categories are present but unlabeled for this dataset by design.
- COCO label noise and missing boxes are inherited. Crowd regions are kept as `iscrowd=1` and should be treated as ignore regions in evaluation.
- No scene/time grouping inside `train2017`; train/val near-duplicates are possible.
- NonCommercial images restrict any commercial reuse (see licenses).
- `barrel`, `helmet` and `traffic_cone` are deferred to `dataset_v0.2` (Open Images V7 or Gazebo synthetic); `traffic_cone` is in neither COCO nor the Open Images V7 boxable class list.
- No metric threshold is defined by the dataset; results belong to `EXP_AI_###` records.
