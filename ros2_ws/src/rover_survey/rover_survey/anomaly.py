"""Deterministic ground-anomaly baseline (Rover Core stand-in, MVP R14).

Clearly labeled stand-in for the AI/perception anomaly node (Baran's B4) so
that the keep-out and replanning chain can be built and tested in simulation:
/perception/ground_anomalies is produced from the survey's own validated
detector samples until B4 delivers the contract node, then this is switched
off (parameter anomaly_baseline). The algorithm follows Baran's offline
baseline (EXP_GROUND_001, PR #19): spatial clustering of valid indications
within cluster_radius_m, at least min_observations per anomaly, signal-squared
weighted centroid, uncertainty max(2 sigma, min_uncertainty_m).

An anomaly is a suspected indication, never a confirmed mine; a single reading
never makes one.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math

EVIDENCE_SOURCE = "rover_core_deterministic_baseline_until_ai_b4"


@dataclass(frozen=True)
class AnomalyPolicy:
    signal_threshold: float = 0.5   # same as the survey indication threshold
    cluster_radius_m: float = 0.45
    min_observations: int = 4
    min_uncertainty_m: float = 0.20

    @staticmethod
    def from_dict(d: dict, signal_threshold: float) -> "AnomalyPolicy":
        return AnomalyPolicy(
            signal_threshold=float(signal_threshold),
            cluster_radius_m=float(d["cluster_radius_m"]),
            min_observations=int(d["min_observations"]),
            min_uncertainty_m=float(d["min_uncertainty_m"]),
        )


@dataclass
class Cluster:
    index: int
    xs: list = field(default_factory=list)
    ys: list = field(default_factory=list)
    signals: list = field(default_factory=list)

    def add(self, x: float, y: float, s: float) -> None:
        self.xs.append(x)
        self.ys.append(y)
        self.signals.append(s)

    def centroid(self) -> tuple[float, float]:
        w = [max(s, 1e-3) ** 2 for s in self.signals]
        total = sum(w)
        return (sum(wi * x for wi, x in zip(w, self.xs)) / total,
                sum(wi * y for wi, y in zip(w, self.ys)) / total)

    def spread(self) -> float:
        cx, cy = self.centroid()
        w = [max(s, 1e-3) ** 2 for s in self.signals]
        return math.sqrt(sum(wi * ((x - cx) ** 2 + (y - cy) ** 2) for wi, x, y in zip(w, self.xs, self.ys)) / sum(w))


@dataclass(frozen=True)
class Anomaly:
    anomaly_id: str
    x: float
    y: float
    uncertainty_m: float
    confidence: float
    peak: float
    observations: int


class AnomalyClusterer:
    """Incremental clustering of valid indications in map coordinates."""

    def __init__(self, policy: AnomalyPolicy, id_prefix: str = "anomaly"):
        self.policy = policy
        self.id_prefix = id_prefix
        self.clusters: list[Cluster] = []

    def add(self, x: float, y: float, signal: float, valid: bool) -> Anomaly | None:
        """Feed one detector sample (map position of the detector). Returns the anomaly it
        belongs to once that cluster has enough observations, else None."""
        if not valid or signal < self.policy.signal_threshold:
            return None
        best, best_d = None, math.inf
        for cluster in self.clusters:
            cx, cy = cluster.centroid()
            d = math.hypot(x - cx, y - cy)
            if d < best_d:
                best, best_d = cluster, d
        if best is None or best_d > self.policy.cluster_radius_m:
            best = Cluster(index=len(self.clusters) + 1)
            self.clusters.append(best)
        best.add(x, y, signal)
        return self._anomaly(best)

    def _anomaly(self, cluster: Cluster) -> Anomaly | None:
        n = len(cluster.signals)
        if n < self.policy.min_observations:
            return None
        cx, cy = cluster.centroid()
        peak = max(cluster.signals)
        # Grows with observations and peak signal; capped below 1 (never certainty).
        confidence = min(0.95, max(0.1, peak * min(1.0, n / (3.0 * self.policy.min_observations))))
        return Anomaly(
            anomaly_id=f"{self.id_prefix}-{cluster.index:03d}",
            x=cx, y=cy,
            uncertainty_m=max(2.0 * cluster.spread(), self.policy.min_uncertainty_m),
            confidence=round(confidence, 3), peak=peak, observations=n,
        )

    def anomalies(self) -> list[Anomaly]:
        return [a for a in (self._anomaly(c) for c in self.clusters) if a is not None]
