# dataset_v0.2 — Gazebo-rendered front-camera detection set

Simulation-only visual detection dataset for MVP I5 (task `AI-DATASET-002`, owner Mustafa İlker Çınar). Same four classes and ids as [dataset_v0.1](../dataset_v0.1/README.md) (`person`, `car`, `truck`, `backpack`; backpack is the inert marker object), rendered from the rover front-camera viewpoint in the canonical Gazebo world. It measures how the visual model behaves on simulated rover-camera images and gives a field-like operating point; it is not real-world evidence.

| Split | Images | Object models |
| --- | --- | --- |
| train | 1000 | `sim_pool_train` |
| val | 200 | `sim_pool_train` (seeded subset) |
| test | 300 | `sim_pool_test` — models never rendered in train/val |

| Boxes | person | car | truck | backpack |
| --- | --- | --- | --- | --- |
| train | 952 | 635 | 397 | 260 |
| val | 211 | 108 | 91 | 40 |
| test | 277 | 170 | 149 | 61 |

Per-class image counts, licenses and model usage: [metadata/stats.yaml](metadata/stats.yaml). Every image has at least one labelled box. A first render with the initial placement settings produced 0 truck boxes and was discarded before assembly into this version; the settings above are the corrected ones.

## How it is made

[`ai/datasets/tools/build_sim_dataset.py`](../tools/build_sim_dataset.py) with [build_config.yaml](build_config.yaml):

1. **World:** the canonical `ika_survey_field.sdf` and its build-generated terrain features, read-only and unmodified except for the sun direction. The sun direction is seeded per chunk of 100 scenes, at an elevation of 25–75°.
2. **Camera rig:**
   - An RGB camera and a `boundingbox_camera` share one pose.
   - Optics come from `config/simulation/sensor_models.yaml` `camera_front`: 1280×720, 90° HFOV, Gaussian noise 0.005.
   - The camera sits 0.52 m above the ground (simulation-only mount). Pitch jitter is σ 2° and roll jitter σ 1.5°.
   - The camera is placed anywhere inside an 11 m radius. Its heading is the direction to the clearing centre ±100°: the rover surveys the clearing, and an outward-facing camera at the edge leaves no room for vehicles.
3. **Objects:**
   - 1–5 per scene. Class weights: person 0.35, car 0.25, truck 0.3, backpack 0.1. Vehicles are up-weighted because they need much more free ground.
   - Pinned Gazebo Fuel models ([metadata/licenses.md](metadata/licenses.md)), placed within ±42° of the camera heading.
   - Distance ranges: person 3–22 m, car 4–20 m, truck 5–22 m, backpack 2.5–12 m.
   - Objects stay inside the clearing and away from trees, bushes, keep-clear obstacles and each other. Small rocks are allowed under or next to vehicles.
   - An object that finds no free spot is dropped and listed in the scene record (`unplaced`). Over the 1500 scenes, 727 trucks and 228 cars were dropped; persons and backpacks always fitted.
4. **Labels:**
   - Gazebo `boundingbox_camera` 2D *visible* boxes. The Label system value is the dataset class id.
   - Boxes are clipped to the image; boxes narrower than 4 px or shorter than 8 px are dropped.
   - A scene with no remaining box is re-sampled.
5. **Seeds:** sampling is seeded per scene (`seed / pool / index / attempt`), so the scene list does not depend on chunking.
6. **Assembly:** COCO JSON per split, provenance, stats and checksums in the `dataset_v0.1` layout; validated with `validate_dataset.py`.

```bash
# ika-dev-sim, data root mounted at /data/ika
python3 ai/datasets/tools/build_sim_dataset.py render   ai/datasets/dataset_v0.2/build_config.yaml --preview  # one image per model
python3 ai/datasets/tools/build_sim_dataset.py render   ai/datasets/dataset_v0.2/build_config.yaml
python3 ai/datasets/tools/build_sim_dataset.py assemble ai/datasets/dataset_v0.2/build_config.yaml
python3 ai/datasets/tools/validate_dataset.py ai/datasets/dataset_v0.2 --with-data --check-images
```

Data layout under `${IKA_DATA_ROOT}/datasets/dataset_v0.2/`:
- `raw/images/*.jpg`: JPEG quality 95.
- `raw/scenes/*.jsonl`: full scene records with camera pose, object poses and distances, sun, boxes and sim stamp.
- `raw/logs/`
- `annotated/{train,val,test}.json`
- `preview/`: asset check.

## Sim-to-real boundary

What this dataset can show:
- How the detector, the class mapping and the score threshold behave on images that look like the rover front-camera viewpoint and geometry.
- Generalisation to unseen synthetic object instances (the test pool).

What it cannot show:
- Real-camera optics, exposure, motion blur, dust, rain or low light.
- Real people, vehicles or backpacks, or real terrain and vegetation.
- Physical camera intrinsics, extrinsics or time offsets: the 0.52 m mount and the 90° HFOV are simulation values, not calibration.
- Any accuracy figure on real images. Real-image accuracy needs team-captured data (consent/KVKK) and the real camera (TBD).

Additional limits of v0.2:
- Rendering is low-poly with no shadows on the models.
- Few object models: 4+2 person, 2+1 car, 2+2 truck, 2+2 backpack (train+test). Per-class results therefore depend strongly on single models (e.g. the train-pool SUV is often detected as `truck`).
- All scenes use one world and one terrain seed.
- People are static poses.
- Images are not guaranteed bit-identical across GPUs or drivers. Boxes and scene parameters are reproducible from the seeds.

## Rules

- **Immutable after merge into `develop`.** Any change needs a new version.
- No mine, explosive or ordnance class or object (`docs/16_safety/hazardous_object_policy.md`). The backpack is an inert marker object.
- The canonical world belongs to Rover Core (Oğuzhan). This dataset only reads it, and records its sha256 in `stats.yaml`.
