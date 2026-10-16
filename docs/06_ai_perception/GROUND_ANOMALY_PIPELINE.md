# Ground-Anomaly Perception Pipeline

Status: current core design; simulation/replay first.

## Boundary

Input is the hardware-independent `/sensors/ground_detector/reading` stream plus timestamped TF/localization and detector diagnostics. Vendor raw packets remain inside the adapter and are preserved in external rosbag/artifacts when permitted. Output is `/perception/ground_anomalies`; a result means **detector indication/anomaly**, not a confirmed mine.

## Ordered Pipeline

1. Validate timestamp, frame, detector health and signal quality.
2. Apply versioned normalization/filtering; preserve the original normalized evidence.
3. Transform each valid observation into `map` with propagated pose/transform uncertainty.
4. Cluster repeated spatial-temporal observations.
5. Publish stable anomaly IDs, centroid, uncertainty, confidence/evidence score and observation count.
6. Keep audit linkage to source readings/config/dataset/commit.

AI/ML is optional inside stages 2–4; deterministic baselines come first. A model may improve classification or clustering but may not erase raw indications, set `authority_confirmed_clear`, command motors or bypass the autonomy keep-out policy.

## Dataset

Use versioned datasets such as `ground_anomaly_dataset_v0.1` with source mode (`fake`, `gazebo`, `replay`, `inert_bench`), target ID/type, soil/surface description, pass direction/speed/height when known, detector config, pose truth/reference, raw/normalized signal, health/quality, labels, provenance and limitations. Real hazardous-object data is not collected by an unsupervised student test.

## Metrics

- event precision/recall and false-positive/false-negative rate on a declared target set;
- localization/cluster position error and uncertainty calibration;
- duplicate/fragmented event rate;
- detection latency and throughput;
- robustness across speed, height, direction, surface/soil and EMI conditions;
- invalid/degraded scan rejection and evidence retention.

No performance threshold is frozen before detector/test-fixture evidence. Results always name dataset/config/software version and mode.
