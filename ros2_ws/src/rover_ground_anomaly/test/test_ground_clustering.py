"""Unit tests for shared rover_ground_anomaly.ground_clustering module (Hat B, MVP B4)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rover_ground_anomaly.ground_clustering import (
    HEALTH_DEGRADED,
    HEALTH_FAULT,
    HEALTH_OK,
    DeterministicGroundFilter,
    GroundReading,
    IncrementalAnomalyTracker,
    SpatialTemporalClusterer,
    build_perception_payload,
)


def _reading(x: float, y: float, sig: float, health: int = HEALTH_OK, qual: float = 0.95, ts: int = 1) -> GroundReading:
    return GroundReading(
        timestamp_ns=ts * 100_000_000,
        detector_id="ground_detector_0",
        normalized_signal=sig,
        signal_quality=qual,
        health=health,
        source_mode="fake",
        x_m=x,
        y_m=y,
        z_m=0.02,
    )


def test_filter_rejects_degraded_fault_and_subthreshold():
    flt = DeterministicGroundFilter(signal_threshold=0.28, min_signal_quality=0.50, required_health=HEALTH_OK)
    assert flt.process(_reading(1.0, 1.0, 0.80, health=HEALTH_DEGRADED)) is False
    assert flt.process(_reading(1.0, 1.0, 0.80, health=HEALTH_FAULT)) is False
    assert flt.process(_reading(1.0, 1.0, 0.80, health=HEALTH_OK, qual=0.30)) is False
    assert flt.process(_reading(1.0, 1.0, 0.20, health=HEALTH_OK, qual=0.95)) is False
    assert flt.process(_reading(1.0, 1.0, 0.55, health=HEALTH_OK, qual=0.95)) is True
    assert flt.rejected_health == 2
    assert flt.rejected_quality == 1
    assert flt.rejected_subthreshold == 1
    assert flt.passed_candidates == 1


def test_incremental_tracker_suppresses_spikes_and_keeps_stable_ids():
    tracker = IncrementalAnomalyTracker(
        DeterministicGroundFilter(signal_threshold=0.28, min_signal_quality=0.50),
        eps_m=0.45,
        min_samples=4,
        min_uncertainty_m=0.20,
    )

    assert tracker.add_reading(_reading(0.0, 0.0, 0.85, ts=1)) is None
    assert tracker.confirmed_anomalies() == []

    for i in range(3):
        assert tracker.add_reading(_reading(5.0 + 0.02 * i, 5.0, 0.60, ts=10 + i)) is None

    c4 = tracker.add_reading(_reading(5.06, 5.0, 0.90, ts=13))
    assert c4 is not None
    assert c4.anomaly_id == "anom-0001"
    assert c4.observation_count == 4
    assert c4.classification == "suspected_hazard"
    assert c4.position_uncertainty_m >= 0.20
    assert 5.02 < c4.x_m < 5.06

    c5 = tracker.add_reading(_reading(5.08, 5.0, 0.70, ts=14))
    assert c5 is not None
    assert c5.anomaly_id == "anom-0001"
    assert c5.observation_count == 5
    assert len(tracker.confirmed_anomalies()) == 1


def test_batch_and_payload_schema_safety_classification():
    clusterer = SpatialTemporalClusterer(eps_m=0.45, min_samples=4, min_uncertainty_m=0.20)
    readings = [_reading(2.0 + 0.03 * i, 3.0, 0.70, ts=i) for i in range(5)]
    clusters = clusterer.cluster(readings, scenario_prefix="unit")
    assert len(clusters) == 1
    payload = build_perception_payload(clusters, mission_id="unit-test", rover_id="01")
    assert payload["schema_version"] == "1.0.0"
    assert payload["data"]["coordinate_system"] == "local_map"
    assert payload["data"]["frame_id"] == "map"
    anom = payload["data"]["anomalies"][0]
    assert anom["classification"] == "suspected_hazard"
    assert 0.0 <= anom["confidence"] <= 1.0
    assert anom["observation_count"] == 5


def test_incremental_tracker_consolidates_adjacent_lanes():
    """Adjacent 0.50 m survey lanes over one target must consolidate into a single stable anomaly_id."""
    tracker = IncrementalAnomalyTracker(
        DeterministicGroundFilter(signal_threshold=0.28, min_signal_quality=0.50),
        eps_m=0.45,
        min_samples=4,
        min_uncertainty_m=0.20,
        merge_radius_m=0.55,
    )
    # Pass 1 along y = 6.75 m
    for i in range(4):
        tracker.add_reading(_reading(2.0 + 0.02 * i, 6.75, 0.70, ts=10 + i))
    assert len(tracker.confirmed_anomalies()) == 1
    assert tracker.confirmed_anomalies()[0].anomaly_id == "anom-0001"

    # Pass 2 along adjacent lane y = 7.25 m (0.50 m away > eps_m=0.45 m, <= merge_radius_m=0.55 m)
    for i in range(4):
        tracker.add_reading(_reading(2.0 + 0.02 * i, 7.25, 0.70, ts=40 + i))

    confirmed = tracker.confirmed_anomalies()
    assert len(confirmed) == 1, f"expected 1 consolidated cluster, got {len(confirmed)}"
    assert confirmed[0].anomaly_id == "anom-0001"
    assert confirmed[0].observation_count == 8
    assert abs(confirmed[0].y_m - 7.00) < 0.02


def test_b6_classifier_separates_strong_inert_from_flat_nuisance(tmp_path=None):
    """Pure-NumPy B6 classifier fits, scores in [0, 1], and round-trips through JSON."""
    import tempfile
    import numpy as np
    from rover_ground_anomaly.ground_classifier import GroundAnomalyClassifier, extract_cluster_features

    clusterer = SpatialTemporalClusterer(eps_m=0.45, min_samples=4, min_uncertainty_m=0.20)
    # Synthetic strong localized inert cluster vs flat low-amplitude nuisance cluster
    inert_obs = [_reading(1.0 + 0.03 * i, 1.0, 0.45 + 0.12 * i, ts=i) for i in range(5)]
    nuisance_obs = [_reading(5.0 + 0.05 * i, 5.0, 0.32 + 0.01 * i, ts=20 + i) for i in range(5)]
    c_inert = clusterer.cluster(inert_obs, "t")[0]
    c_nuis = clusterer.cluster(nuisance_obs, "t")[0]

    X = np.vstack([
        extract_cluster_features(c_inert),
        extract_cluster_features(c_inert),
        extract_cluster_features(c_nuis),
        extract_cluster_features(c_nuis),
    ])
    y = np.array([1.0, 1.0, 0.0, 0.0])
    clf = GroundAnomalyClassifier().fit(X, y, l2_reg=0.1, lr=0.2, epochs=500)

    p_inert = clf.score_cluster(c_inert)
    p_nuis = clf.score_cluster(c_nuis)
    assert 0.0 <= p_nuis < 0.5 < p_inert <= 1.0

    with tempfile.TemporaryDirectory() as td:
        model_path = Path(td) / "model.json"
        clf.save(model_path)
        loaded = GroundAnomalyClassifier.load(model_path)
        assert abs(loaded.score_cluster(c_inert) - p_inert) < 1e-4
        assert abs(loaded.score_cluster(c_nuis) - p_nuis) < 1e-4


