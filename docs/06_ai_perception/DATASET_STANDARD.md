# Dataset Standard

## Versioning

Use immutable versions such as `dataset_v0.1`, `dataset_v0.2`. Every model result records dataset version, split definition, label schema, preprocessing and Git commit/config.

## Layout

```text
datasets/<dataset_version>/
  README.md
  raw/          # immutable source media; normally external storage
  annotated/    # labels linked to raw IDs
  processed/    # generated training inputs; reproducible
  splits/
    train.txt
    val.txt
    test.txt
  metadata/
    classes.yaml
    provenance.csv
    licenses.md
```

Large/raw/private data and weights are not committed to Git unless an explicit storage policy permits it.

## Sources

1. Public datasets with license/provenance.
2. Gazebo/synthetic data.
3. Team-collected real imagery before rover readiness.
4. Final rover camera data.

Avoid train/validation/test leakage by scene/time/location grouping. Record consent/privacy and remove sensitive material as required.

## Required Dataset README

Purpose, owner, acquisition dates, sensor/source, license/consent, label format/classes, known bias, preprocessing command/config, split method, counts, checksums/storage location and limitations.

## Core Labels

Visual perception uses detection bounding boxes and/or segmentation masks. Mine-aware survey uses a separate versioned ground-anomaly dataset with reading timestamps, source mode, detector/config ID, pose/reference, target/inert-test provenance, health/quality, spatial event labels and uncertainty. Never mix a no-indication sample with an authority-confirmed-clear label. RGB–LiDAR fusion does not alter these core dataset requirements.

Ground-anomaly datasets use a distinct prefix such as `ground_anomaly_dataset_v0.1`; simulation, replay and inert-bench sources are explicit. Real explosive/mine data collection is outside unsupervised student testing.

