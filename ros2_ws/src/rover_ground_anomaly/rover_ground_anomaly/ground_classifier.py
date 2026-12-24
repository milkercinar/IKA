#!/usr/bin/env python3
"""
ground_classifier.py — Lightweight pure-NumPy ML classifier for B6 (EXP_GROUND_003).

Distinguishes localized inert targets from broad, flat natural geological disturbances
(`background_mineralized_pocket`) using interpretable spatial-signal cluster features.

Safety invariant:
- Never erases raw readings or clusters from audit logs.
- Never outputs "safe", "cleared", or "mine".
- Outputs an inert-likelihood probability in [0, 1] for priority/confidence scoring.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Sequence
import numpy as np

from rover_ground_anomaly.ground_clustering import GroundAnomalyCluster

FEATURE_NAMES: tuple[str, ...] = (
    "peak_signal",
    "mean_signal",
    "p90_signal",
    "std_signal",
    "peak_over_uncertainty",
    "log1p_obs_count",
)


def extract_cluster_features(cluster: GroundAnomalyCluster) -> np.ndarray:
    """Extracts 6 interpretable spatial-signal features from a consolidated cluster."""
    if cluster.observations:
        sigs = np.array([o.normalized_signal for o in cluster.observations], dtype=np.float64)
        peak = float(np.max(sigs))
        mean = float(np.mean(sigs))
        p90 = float(np.percentile(sigs, 90))
        std = float(np.std(sigs))
        obs = float(len(sigs))
    else:
        peak = float(cluster.normalized_signal_peak)
        mean = peak
        p90 = peak
        std = 0.0
        obs = float(max(cluster.observation_count, 1))

    peak_over_u = peak / max(float(cluster.position_uncertainty_m), 0.05)
    return np.array(
        [peak, mean, p90, std, peak_over_u, math.log1p(obs)],
        dtype=np.float64,
    )


def _sigmoid(z: np.ndarray) -> np.ndarray:
    z_clipped = np.clip(z, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z_clipped))


class GroundAnomalyClassifier:
    """Pure-NumPy L2-regularized Logistic Regression on standardized cluster features."""

    def __init__(
        self,
        feature_mean: Sequence[float] | None = None,
        feature_scale: Sequence[float] | None = None,
        weights: Sequence[float] | None = None,
        bias: float = 0.0,
        threshold: float = 0.50,
    ):
        n = len(FEATURE_NAMES)
        self.feature_mean = np.zeros(n, dtype=np.float64) if feature_mean is None else np.asarray(feature_mean, dtype=np.float64)
        self.feature_scale = np.ones(n, dtype=np.float64) if feature_scale is None else np.asarray(feature_scale, dtype=np.float64)
        self.weights = np.zeros(n, dtype=np.float64) if weights is None else np.asarray(weights, dtype=np.float64)
        self.bias = float(bias)
        self.threshold = float(threshold)

    def fit(
        self,
        X: np.ndarray,
        y: np.ndarray,
        l2_reg: float = 0.5,
        lr: float = 0.15,
        epochs: int = 2000,
    ) -> "GroundAnomalyClassifier":
        """Fits z-score scaler and class-balanced L2 logistic regression deterministically."""
        X = np.asarray(X, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        if X.ndim != 2 or X.shape[1] != len(FEATURE_NAMES):
            raise ValueError(f"Expected X shape (N, {len(FEATURE_NAMES)}), got {X.shape}")

        self.feature_mean = np.mean(X, axis=0)
        std = np.std(X, axis=0)
        self.feature_scale = np.where(std > 1e-8, std, 1.0)
        Xs = (X - self.feature_mean) / self.feature_scale

        # Balanced sample weights so minority nuisance class is weighted equally
        n_pos = max(float(np.sum(y == 1.0)), 1.0)
        n_neg = max(float(np.sum(y == 0.0)), 1.0)
        sample_w = np.where(y == 1.0, len(y) / (2.0 * n_pos), len(y) / (2.0 * n_neg))

        w = np.zeros(X.shape[1], dtype=np.float64)
        b = 0.0
        n_samples = float(len(y))

        for _ in range(epochs):
            preds = _sigmoid(Xs @ w + b)
            err = (preds - y) * sample_w
            grad_w = (Xs.T @ err) / n_samples + (l2_reg / n_samples) * w
            grad_b = float(np.sum(err) / n_samples)
            w -= lr * grad_w
            b -= lr * grad_b

        self.weights = w
        self.bias = float(b)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Returns P(inert_target | features) in [0, 1]."""
        X = np.asarray(X, dtype=np.float64)
        Xs = (X - self.feature_mean) / self.feature_scale
        return _sigmoid(Xs @ self.weights + self.bias)

    def score_cluster(self, cluster: GroundAnomalyCluster) -> float:
        """Returns inert-likelihood score in [0, 1] for a single cluster."""
        feats = extract_cluster_features(cluster).reshape(1, -1)
        return float(self.predict_proba(feats)[0])

    def is_inert_candidate(self, cluster: GroundAnomalyCluster) -> bool:
        """Returns True if cluster meets the inert-priority threshold."""
        return self.score_cluster(cluster) >= self.threshold

    def to_dict(self) -> Dict[str, Any]:
        return {
            "model_type": "l2_logistic_regression_numpy",
            "version": "b6_logreg_v0.1",
            "feature_names": list(FEATURE_NAMES),
            "feature_mean": [round(float(v), 6) for v in self.feature_mean],
            "feature_scale": [round(float(v), 6) for v in self.feature_scale],
            "weights": [round(float(v), 6) for v in self.weights],
            "bias": round(float(self.bias), 6),
            "threshold": round(float(self.threshold), 4),
        }

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "GroundAnomalyClassifier":
        d = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            feature_mean=d["feature_mean"],
            feature_scale=d["feature_scale"],
            weights=d["weights"],
            bias=d["bias"],
            threshold=d["threshold"],
        )
