# Mine-Aware Survey — Literature and Experiment Track

## Research Question

How reliably can a simulation-first tracked rover combine 3D mapping, coverage planning and a ground-detector indication stream to localize suspected hazards and produce auditable, hazard-avoiding candidate routes in a bounded area?

The paper/thesis must distinguish indication, suspected hazard, confirmed hazard and authority-confirmed clear land. It must not claim operational mine clearance from a student prototype.

## Related-Work Buckets

- 3D LiDAR SLAM and outdoor tracked-vehicle localization.
- 2.5D traversability and coverage path planning.
- Ground/metal detector characterization and soil/height/EMI effects.
- Spatial-temporal detection clustering and uncertainty.
- Hazard mapping, human-machine interface and evidence/audit management.
- Simulation-to-real correlation and sensor test methodology.

Start from current authoritative editions on the [IMAS standards portal](https://www.mineactionstandards.org/standards/), especially 07.11, 08.20, 05.10 and 03.40. Record access date, edition/amendment, DOI/URL and relevance in the literature matrix.

## Experiment Families

- `EXP_SLAM_###`: 3D map consistency/localization.
- `EXP_SURVEY_###`: coverage completeness, overlap, unreachable area and mission time.
- `EXP_GROUND_###`: indication precision/recall, localization error, duplicate rate, latency and robustness.
- `EXP_NAV_###`: keep-out compliance, replanning success, interventions and collisions.
- `EXP_GCS_###`: command delivery, layer correctness, telemetry continuity and latency.

Phase order: deterministic simulation -> fault-injected simulation -> safe inert-target bench/controlled ground -> only externally authorized field study. Compare baselines before ML and preserve negative results.
