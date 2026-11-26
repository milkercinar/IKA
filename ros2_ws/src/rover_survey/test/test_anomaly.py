"""R14 deterministic anomaly baseline (no ROS graph)."""

import math
import random

import pytest

from rover_survey.anomaly import AnomalyClusterer, AnomalyPolicy

POLICY = AnomalyPolicy(signal_threshold=0.5, cluster_radius_m=0.45, min_observations=4, min_uncertainty_m=0.2)


def response(x, y, targets):
    """Same shape as rover_simulation's synthetic detector: Gaussian per target."""
    return sum(peak * math.exp(-((x - tx) ** 2 + (y - ty) ** 2) / (2 * sigma ** 2)) for tx, ty, sigma, peak in targets)


def sweep(clusterer, targets, lanes_y, x_range=(0.0, 6.0), step=0.04, noise=0.03, seed=1):
    rng = random.Random(seed)
    for y in lanes_y:
        x = x_range[0]
        while x <= x_range[1]:
            s = response(x, y, targets) + rng.gauss(0.0, noise)
            clusterer.add(x, y, min(1.0, max(0.0, s)), valid=True)
            x += step


def test_lane_passes_over_a_target_make_one_anomaly_near_it():
    target = (3.0, 1.5, 0.25, 0.9)
    clusterer = AnomalyClusterer(POLICY)
    sweep(clusterer, [target], lanes_y=[0.6, 1.4, 2.2])
    anomalies = clusterer.anomalies()
    assert len(anomalies) == 1
    a = anomalies[0]
    assert math.hypot(a.x - 3.0, a.y - 1.5) < 0.25
    assert POLICY.min_uncertainty_m <= a.uncertainty_m < 0.6
    assert a.observations >= POLICY.min_observations and 0.1 <= a.confidence < 1.0


def test_single_spike_is_not_an_anomaly():
    clusterer = AnomalyClusterer(POLICY)
    for _ in range(POLICY.min_observations - 1):
        assert clusterer.add(1.0, 1.0, 0.95, valid=True) is None
    assert clusterer.anomalies() == []


def test_invalid_or_weak_samples_are_ignored():
    clusterer = AnomalyClusterer(POLICY)
    for _ in range(10):
        clusterer.add(1.0, 1.0, 0.95, valid=False)
        clusterer.add(1.0, 1.0, 0.3, valid=True)
    assert clusterer.anomalies() == []


def test_separate_targets_keep_separate_stable_ids():
    targets = [(1.5, 1.5, 0.25, 0.9), (4.0, 1.5, 0.25, 0.7)]
    clusterer = AnomalyClusterer(POLICY)
    sweep(clusterer, targets, lanes_y=[1.1, 1.5, 1.9])
    first = {a.anomaly_id: (a.x, a.y) for a in clusterer.anomalies()}
    assert len(first) == 2
    sweep(clusterer, targets, lanes_y=[1.3], seed=2)  # more observations later
    again = {a.anomaly_id: (a.x, a.y) for a in clusterer.anomalies()}
    assert set(again) == set(first)
    for anomaly_id, (x, y) in again.items():
        assert math.hypot(x - first[anomaly_id][0], y - first[anomaly_id][1]) < 0.2
    xs = sorted(x for x, _ in again.values())
    assert xs[0] == pytest.approx(1.5, abs=0.25) and xs[1] == pytest.approx(4.0, abs=0.25)
