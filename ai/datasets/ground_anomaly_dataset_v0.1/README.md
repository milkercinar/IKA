# ground_anomaly_dataset_v0.1 — Normalized Ground Detector Readings & Inert Anomalies

Status: **immutable once merged into `develop`**. Any change to target categories, signal formulation, split structure, or master seed creates `ground_anomaly_dataset_v0.2` instead.

| Field | Value |
| --- | --- |
| Purpose | First reproducible baseline dataset for ground anomaly signal filtering, false-alarm rejection, spatial-temporal clustering, and uncertainty estimation (`/perception/ground_anomalies`). Used for offline algorithm evaluation (`EXP_GROUND_*`) prior to ROS 2 node integration. |
| Owner | Baran Azabağaoğlu (AI/Perception, task `AI-GROUND-001`, MVP B1). Prepared with AI IDE. |
| Created | 2026-11-02 |
| Source / sensor | Synthetic offline test fixture replicating the canonical `rover_interfaces/msg/GroundDetectorReading` interface. **Not** physical hardware; real detector hardware is absent (`SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`). Detector identity, rate, normalization version, noise, quality and fault semantics match Oğuzhan's R3 `rover_simulation/config/synthetic_ground_targets.yaml`; `source_mode` is `fake` (offline fixture) instead of R3's `gazebo`. |
| Source acquisition | Generated deterministically using `ai/datasets/tools/build_ground_anomaly_dataset.py` with master seed `20261102`. |
| License / consent | Internal Project / Apache-2.0. See [metadata/licenses.md](metadata/licenses.md). No copyrighted, personal, or external military data. |
| Label format | Time-series observations in JSON Lines (`.jsonl`), with companion test-only ground truth JSON specifying inert target centroid coordinates in local `map` frame, spatial radius scale $\sigma$, peak amplitude, and depth. |
| Target categories | `inert_metallic_cylinder`, `inert_metallic_sphere`, `inert_subsurface_void`, `shallow_anomaly`, `deep_weak_anomaly`, `background_mineralized_pocket`. See [metadata/target_types.yaml](metadata/target_types.yaml). |
| Build config | [build_config.yaml](build_config.yaml), seed `20261102` |
| Counts | [metadata/stats.yaml](metadata/stats.yaml); summary below |
| Storage | Definition, metadata, and tools in Git. Generated time-series raw data resides under `${IKA_DATA_ROOT:-~/ika_data}/datasets/ground_anomaly_dataset_v0.1/` (or local `data/` for unit tests). |
| Checksums | [metadata/checksums.sha256](metadata/checksums.sha256) covers every generated `.jsonl` scenario and companion ground truth JSON. |

## Counts

| Split | Scenarios | Observations | Inert Targets | Area per Scenario ($m^2$) | Noise StdDev | Fault Injection |
| --- | --- | --- | --- | --- | --- | --- |
| **train** | 12 | 84,904 | 36 | 100 ($10 \times 10$) | 0.020 – 0.040 | None (Nominal) |
| **val** | 4 | 41,668 | 19 | 144 ($12 \times 12$) | 0.030 – 0.040 | None (Nominal) |
| **test** | 6 | 99,154 | 43 | 225 ($15 \times 15$) | 0.020 – 0.060 | Enabled (Dropout, degradation, false spikes) |
| **Total** | **22** | **225,726** | **98** | — | — | — |

All generation parameters (areas, transect spacing, speed/target/noise ranges, fault probabilities, sensor defaults) are read from [build_config.yaml](build_config.yaml) and the target catalogue from [metadata/target_types.yaml](metadata/target_types.yaml); the generator contains no copied values.

## Split Method & Spatial Leakage Prevention

- **train** (`scen_train_01` to `scen_train_12`): 12 distinct square survey regions with lawnmower transects (0.50 m spacing), rover speeds 0.20 – 0.35 m/s and 2 – 5 targets per scenario.
- **val** (`scen_val_01` to `scen_val_04`): 4 independent survey regions with wider dimensions for hyperparameter tuning (clustering eps, signal threshold, filter coefficients).
- **test** (`scen_test_01` to `scen_test_06`): 6 held-out blind evaluation scenarios featuring sensor fault injection (dropout, degraded quality, false spikes) and geological background mineralization pockets to benchmark algorithm robustness.
- **Zero Spatial Leakage**: Every scenario occupies its own independent coordinate frame bounds. No target or trajectory overlaps between splits.

## Signal & Kinematics Model

- **Mount Geometry**: The `ground_detector_link` origin relative to `base_link` is read at build time from the single sandbox source `config/simulation/sandbox_dimensions.yaml` (`sensor_mounts.ground_detector_link`, currently $x=0.48$ m, $y=0$, $z=0.02$ m; simulation-only placeholder, not a physical mount claim). Target `position_map.z_m` equals `-depth_m`.
- **Reading Formulation**:
  $$\text{normalized\_signal} = \text{clip}\left(\sum_{i} \text{peak}_i \cdot \exp\left(-\frac{\Delta d_i^2}{2\sigma_i^2}\right) + \mathcal{N}(0, \sigma_{\text{noise}}), 0.0, 1.0\right)$$
- **Quality, Health and Faults** (R3 semantics, test split only):
  - `HEALTH_OK` (1): nominal quality 0.95.
  - `HEALTH_DEGRADED` (2): signal kept, quality reduced to 0.30 (`degraded_prob` 0.02).
  - False spike: `false_spike_amplitude` 0.8 added to the signal before clipping (`false_spike_prob` 0.005).
  - Dropout: the reading is not emitted at all (`dropout_prob` 0.01), so `observation_count` can be lower than `trajectory_samples` in the ground-truth file and record `index` values can have gaps.
  - `HEALTH_FAULT` (3) is not generated in v0.1 (R3 emits it only for stale localization, which this fixture does not model).

## Reproduce

To regenerate the dataset and verify integrity:

```bash
# 1. Generate dataset files and checksums
python ai/datasets/tools/build_ground_anomaly_dataset.py

# 2. Validate metadata, schema, disjointness, and safety invariants
python ai/datasets/tools/validate_ground_dataset.py ai/datasets/ground_anomaly_dataset_v0.1
```

Inside the Docker development container (`ika-dev-ai`):

```bash
python3 ai/datasets/tools/validate_ground_dataset.py ai/datasets/ground_anomaly_dataset_v0.1
```

## Known Bias, Limitations & Safety Rules

1. **Simulation & Inert Scope**: All targets represent inert mathematical Gaussian response profiles (metallic cylinders, spheres, voids, mineralized disturbances). Real explosive or hazardous ordnance data is strictly outside project scope.
2. **Safety Terminology**: In accordance with system-wide safety rules, all indications represent suspected anomalies. All model predictions derived from this dataset must strictly publish `/perception/ground_anomalies` as `classification: "suspected_hazard"`. Zero or low signal corresponds strictly to `scanned_no_indication`; traversal or lack of signal must never be interpreted as confirmed clear ground.
3. **Flat Terrain Assumption**: Rover poses assume 2D planar motion in local `map`. 3D pitch/roll induced detector displacement and irregular soil permittivity are deferred to Gazebo R3/R14 simulation and future physical testing.
4. **Offline Fixture Policy**: This dataset and its generation tool are dedicated to offline testing and metric benchmarking (`EXP_GROUND_*`). They do not publish to live ROS 2 topics and do not replace the Gazebo simulation node.
