#!/usr/bin/env python3
"""
ground_clustering.py — Deterministic filtering and spatial clustering for ground detector readings.

Shared module for both offline evaluation (ai/eval/eval_ground_anomaly_baseline.py)
and the live ROS 2 node (ros2_ws/src/rover_ground_anomaly/scripts/ground_anomaly_node.py).

Adheres strictly to:
- docs/06_ai_perception/GROUND_ANOMALY_PIPELINE.md
- interfaces/schemas/perception_ground_anomalies.schema.json
- rover_interfaces/msg/GroundAnomaly.msg and GroundDetectorReading.msg
- docs/10_interfaces_protocols/TF_FRAME_CONVENTION.md (frame: map)

Safety invariant: All detections are strictly classified as "suspected_hazard".
Never outputs or implies "mine", "cleared", or "safe".
"""

from __future__ import annotations

import math
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
import numpy as np


# ROS 2 GroundDetectorReading health constants
HEALTH_UNKNOWN = 0
HEALTH_OK = 1
HEALTH_DEGRADED = 2
HEALTH_FAULT = 3


@dataclass
class GroundReading:
    """Represents a single preprocessed or raw ground detector observation."""
    timestamp_ns: int
    detector_id: str
    normalized_signal: float
    signal_quality: float
    health: int
    source_mode: str
    x_m: float
    y_m: float
    z_m: float = 0.0
    timestamp_iso: Optional[str] = None
    raw_payload: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dataset_record(cls, record: Dict[str, Any]) -> GroundReading:
        det_pose = record.get("detector_pose_map", {})
        return cls(
            timestamp_ns=int(record.get("timestamp_ns", 0)),
            detector_id=str(record.get("detector_id", "ground_detector_0")),
            normalized_signal=float(record.get("normalized_signal", 0.0)),
            signal_quality=float(record.get("signal_quality", 1.0)),
            health=int(record.get("health", HEALTH_OK)),
            source_mode=str(record.get("source_mode", "fake")),
            x_m=float(det_pose.get("x_m", 0.0)),
            y_m=float(det_pose.get("y_m", 0.0)),
            z_m=float(det_pose.get("z_m", 0.0)),
            timestamp_iso=record.get("timestamp_iso"),
            raw_payload=record,
        )


@dataclass
class GroundAnomalyCluster:
    """Represents a localized cluster of ground anomaly indications."""
    anomaly_id: str
    x_m: float
    y_m: float
    z_m: float
    position_uncertainty_m: float
    confidence: float
    normalized_signal_peak: float
    observation_count: int
    detector_id: str
    classification: str = "suspected_hazard"
    evidence_source: str = "ground_detector"
    observations: List[GroundReading] = field(default_factory=list)

    def to_schema_dict(self) -> Dict[str, Any]:
        """Serializes anomaly conforming to perception_ground_anomalies.schema.json."""
        return {
            "anomaly_id": self.anomaly_id,
            "position": {
                "x_m": round(self.x_m, 3),
                "y_m": round(self.y_m, 3),
                "z_m": round(self.z_m, 3),
            },
            "position_uncertainty_m": round(self.position_uncertainty_m, 3),
            "confidence": round(self.confidence, 3),
            "detector_id": self.detector_id,
            "observation_count": self.observation_count,
            "classification": "suspected_hazard",
            "evidence_source": self.evidence_source,
        }


def _compute_cluster_stats(
    members: List[GroundReading],
    weighting_power: float,
    min_uncertainty_m: float,
) -> Tuple[float, float, float, float, float]:
    """Computes (x_c, y_c, uncertainty_m, peak_sig, confidence) for a group of readings."""
    xs = np.array([m.x_m for m in members], dtype=np.float64)
    ys = np.array([m.y_m for m in members], dtype=np.float64)
    sigs = np.array([m.normalized_signal for m in members], dtype=np.float64)

    weights = np.maximum(sigs, 0.001) ** weighting_power
    total_weight = float(np.sum(weights))
    if total_weight > 0.0:
        x_c = float(np.sum(xs * weights) / total_weight)
        y_c = float(np.sum(ys * weights) / total_weight)
        var_r = float(np.sum(weights * ((xs - x_c) ** 2 + (ys - y_c) ** 2)) / total_weight)
    else:
        x_c = float(np.mean(xs))
        y_c = float(np.mean(ys))
        var_r = 0.0

    std_r = float(np.sqrt(max(0.0, var_r)))
    uncertainty_m = float(max(2.0 * std_r, min_uncertainty_m))
    peak_sig = float(np.max(sigs))
    obs_count = len(members)
    obs_factor = float(1.0 - math.exp(-obs_count / 4.0))
    confidence = float(min(1.0, max(0.1, peak_sig * obs_factor)))
    return x_c, y_c, uncertainty_m, peak_sig, confidence


class DeterministicGroundFilter:
    """Stage 1 & 2: Health validation, signal quality filtering, and signal thresholding."""

    def __init__(
        self,
        signal_threshold: float = 0.28,
        min_signal_quality: float = 0.50,
        required_health: int = HEALTH_OK,
    ):
        self.signal_threshold = float(signal_threshold)
        self.min_signal_quality = float(min_signal_quality)
        self.required_health = int(required_health)

        # Telemetry counters
        self.total_readings: int = 0
        self.rejected_health: int = 0
        self.rejected_quality: int = 0
        self.rejected_subthreshold: int = 0
        self.passed_candidates: int = 0

    def process(self, reading: GroundReading) -> bool:
        """Evaluates whether reading is a valid candidate for spatial clustering."""
        self.total_readings += 1

        if reading.health != self.required_health:
            self.rejected_health += 1
            return False

        if reading.signal_quality < self.min_signal_quality:
            self.rejected_quality += 1
            return False

        if reading.normalized_signal < self.signal_threshold:
            self.rejected_subthreshold += 1
            return False

        self.passed_candidates += 1
        return True

    def reset_stats(self) -> None:
        self.total_readings = 0
        self.rejected_health = 0
        self.rejected_quality = 0
        self.rejected_subthreshold = 0
        self.passed_candidates = 0


class SpatialTemporalClusterer:
    """
    Batch Euclidean density clustering on candidate readings (used by EXP_GROUND_001).

    Groups adjacent detector observations within epsilon radius into persistent
    suspected_hazard anomalies. Calculates signal-weighted centroid, 2-sigma spatial
    uncertainty, and confidence score. Suppresses transient single-reading false spikes.
    """

    def __init__(
        self,
        eps_m: float = 0.45,
        min_samples: int = 4,
        weighting_power: float = 2.0,
        min_uncertainty_m: float = 0.20,
        merge_radius_m: float = 0.0,
    ):
        self.eps_m = float(eps_m)
        self.min_samples = int(min_samples)
        self.weighting_power = float(weighting_power)
        self.min_uncertainty_m = float(min_uncertainty_m)
        self.merge_radius_m = float(merge_radius_m)

    def cluster(
        self,
        readings: List[GroundReading],
        scenario_prefix: str = "cluster",
    ) -> List[GroundAnomalyCluster]:
        """Clusters candidate readings into GroundAnomalyCluster instances."""
        if not readings:
            return []

        coords = np.array([[r.x_m, r.y_m] for r in readings], dtype=np.float64)
        n = len(readings)

        visited = np.zeros(n, dtype=bool)
        clusters: List[List[int]] = []

        for i in range(n):
            if visited[i]:
                continue

            current_cluster: List[int] = []
            queue = [i]
            visited[i] = True

            while queue:
                idx = queue.pop(0)
                current_cluster.append(idx)

                diffs = coords - coords[idx]
                dists_sq = np.sum(diffs ** 2, axis=1)
                neighbors = np.where((dists_sq <= self.eps_m ** 2) & (~visited))[0]

                for neighbor in neighbors:
                    visited[neighbor] = True
                    queue.append(neighbor)

            if len(current_cluster) >= self.min_samples:
                clusters.append(current_cluster)

        result: List[GroundAnomalyCluster] = []
        for c_idx, member_indices in enumerate(clusters, start=1):
            members = [readings[idx] for idx in member_indices]
            x_c, y_c, uncertainty_m, peak_sig, confidence = _compute_cluster_stats(
                members, self.weighting_power, self.min_uncertainty_m
            )
            cluster_id = f"{scenario_prefix}-anom-{c_idx:04d}"
            result.append(
                GroundAnomalyCluster(
                    anomaly_id=cluster_id,
                    x_m=x_c,
                    y_m=y_c,
                    z_m=0.0,
                    position_uncertainty_m=uncertainty_m,
                    confidence=confidence,
                    normalized_signal_peak=peak_sig,
                    observation_count=len(members),
                    detector_id=members[0].detector_id,
                    classification="suspected_hazard",
                    evidence_source="ground_detector",
                    observations=members,
                )
            )

        if self.merge_radius_m > 0.0 and len(result) > 1:
            result = _consolidate_cluster_list(
                result,
                self.merge_radius_m,
                self.weighting_power,
                self.min_uncertainty_m,
            )

        return result


def _consolidate_cluster_list(
    clusters: List[GroundAnomalyCluster],
    merge_radius_m: float,
    weighting_power: float,
    min_uncertainty_m: float,
) -> List[GroundAnomalyCluster]:
    """Merges confirmed clusters whose centroids fall within merge_radius_m (e.g. adjacent lanes)."""
    groups: List[List[GroundAnomalyCluster]] = [[c] for c in clusters]
    changed = True
    while changed:
        changed = False
        new_groups: List[List[GroundAnomalyCluster]] = []
        used: set[int] = set()
        for i in range(len(groups)):
            if i in used:
                continue
            obs_i = [o for c in groups[i] for o in c.observations]
            xi, yi, _, _, _ = _compute_cluster_stats(obs_i, weighting_power, min_uncertainty_m)
            merged_group = list(groups[i])
            used.add(i)
            for j in range(i + 1, len(groups)):
                if j in used:
                    continue
                obs_j = [o for c in groups[j] for o in c.observations]
                xj, yj, _, _, _ = _compute_cluster_stats(obs_j, weighting_power, min_uncertainty_m)
                if math.hypot(xi - xj, yi - yj) <= merge_radius_m:
                    merged_group.extend(groups[j])
                    used.add(j)
                    changed = True
            new_groups.append(merged_group)
        groups = new_groups

    out: List[GroundAnomalyCluster] = []
    for g in groups:
        obs = [o for c in g for o in c.observations]
        xc, yc, u, peak, conf = _compute_cluster_stats(obs, weighting_power, min_uncertainty_m)
        out.append(
            GroundAnomalyCluster(
                anomaly_id=g[0].anomaly_id,
                x_m=xc,
                y_m=yc,
                z_m=0.0,
                position_uncertainty_m=u,
                confidence=conf,
                normalized_signal_peak=peak,
                observation_count=len(obs),
                detector_id=g[0].detector_id,
                classification="suspected_hazard",
                evidence_source=g[0].evidence_source,
                observations=obs,
            )
        )
    return out


class IncrementalAnomalyTracker:
    """
    Stateful streaming filter and spatial clusterer for live ROS 2 operation (B4).

    Processes GroundReading messages one by one in map coordinates, assigns each
    valid candidate to the nearest existing cluster within eps_m (or starts a new
    candidate cluster), consolidates adjacent-lane confirmed clusters within
    merge_radius_m into stable earlier anomaly IDs, and emits confirmed clusters
    once observation_count >= min_samples.
    """

    def __init__(
        self,
        filter_stage: Optional[DeterministicGroundFilter] = None,
        eps_m: float = 0.45,
        min_samples: int = 4,
        weighting_power: float = 2.0,
        min_uncertainty_m: float = 0.20,
        merge_radius_m: float = 0.55,
        id_prefix: str = "anom",
        evidence_source: str = "ai_ground_clustering_v0.1",
    ):
        self.filter_stage = filter_stage or DeterministicGroundFilter()
        self.eps_m = float(eps_m)
        self.min_samples = int(min_samples)
        self.weighting_power = float(weighting_power)
        self.min_uncertainty_m = float(min_uncertainty_m)
        self.merge_radius_m = float(merge_radius_m)
        self.id_prefix = id_prefix
        self.evidence_source = evidence_source

        self._raw_clusters: List[List[GroundReading]] = []
        self._confirmed_ids: Dict[int, str] = {}
        self._next_confirmed_seq: int = 1
        self._centroids: List[Tuple[float, float]] = []
        self._merged_into: Dict[int, int] = {}

    def _resolve_root(self, idx: int) -> int:
        while idx in self._merged_into:
            idx = self._merged_into[idx]
        return idx

    def _try_consolidate(self, target_idx: int) -> int:
        """Merges target_idx with any other confirmed cluster within merge_radius_m, keeping earlier ID."""
        if self.merge_radius_m <= 0.0 or target_idx not in self._confirmed_ids:
            return target_idx
        cx, cy = self._centroids[target_idx]
        for other_idx in list(self._confirmed_ids.keys()):
            if other_idx == target_idx:
                continue
            ox, oy = self._centroids[other_idx]
            if math.hypot(cx - ox, cy - oy) <= self.merge_radius_m:
                # Keep the cluster with the lexicographically earlier (older) anomaly_id
                if self._confirmed_ids[other_idx] < self._confirmed_ids[target_idx]:
                    keep, drop = other_idx, target_idx
                else:
                    keep, drop = target_idx, other_idx
                self._raw_clusters[keep].extend(self._raw_clusters[drop])
                self._raw_clusters[drop] = []
                del self._confirmed_ids[drop]
                self._merged_into[drop] = keep
                x_c, y_c, _, _, _ = _compute_cluster_stats(
                    self._raw_clusters[keep], self.weighting_power, self.min_uncertainty_m
                )
                self._centroids[keep] = (x_c, y_c)
                return self._try_consolidate(keep)
        return target_idx

    def add_reading(self, reading: GroundReading) -> Optional[GroundAnomalyCluster]:
        """Feeds one map-localized reading. Returns updated confirmed cluster, or None."""
        if not self.filter_stage.process(reading):
            return None

        best_idx = -1
        best_dist = math.inf
        for idx, (cx, cy) in enumerate(self._centroids):
            if idx in self._merged_into:
                continue
            d = math.hypot(reading.x_m - cx, reading.y_m - cy)
            if d <= self.eps_m and d < best_dist:
                best_dist = d
                best_idx = idx

        if best_idx < 0:
            best_idx = len(self._raw_clusters)
            self._raw_clusters.append([])
            self._centroids.append((reading.x_m, reading.y_m))

        members = self._raw_clusters[best_idx]
        members.append(reading)
        x_c, y_c, uncertainty_m, peak_sig, confidence = _compute_cluster_stats(
            members, self.weighting_power, self.min_uncertainty_m
        )
        self._centroids[best_idx] = (x_c, y_c)

        if len(members) < self.min_samples:
            return None

        if best_idx not in self._confirmed_ids:
            self._confirmed_ids[best_idx] = f"{self.id_prefix}-{self._next_confirmed_seq:04d}"
            self._next_confirmed_seq += 1

        root_idx = self._try_consolidate(best_idx)
        root_members = self._raw_clusters[root_idx]
        x_c, y_c, uncertainty_m, peak_sig, confidence = _compute_cluster_stats(
            root_members, self.weighting_power, self.min_uncertainty_m
        )

        return GroundAnomalyCluster(
            anomaly_id=self._confirmed_ids[root_idx],
            x_m=x_c,
            y_m=y_c,
            z_m=0.0,
            position_uncertainty_m=uncertainty_m,
            confidence=confidence,
            normalized_signal_peak=peak_sig,
            observation_count=len(root_members),
            detector_id=root_members[0].detector_id,
            classification="suspected_hazard",
            evidence_source=self.evidence_source,
            observations=list(root_members),
        )

    def confirmed_anomalies(self) -> List[GroundAnomalyCluster]:
        """Returns all currently confirmed anomalies in stable ID order."""
        out: List[GroundAnomalyCluster] = []
        for idx, anom_id in sorted(self._confirmed_ids.items(), key=lambda item: item[1]):
            members = self._raw_clusters[idx]
            x_c, y_c, uncertainty_m, peak_sig, confidence = _compute_cluster_stats(
                members, self.weighting_power, self.min_uncertainty_m
            )
            out.append(
                GroundAnomalyCluster(
                    anomaly_id=anom_id,
                    x_m=x_c,
                    y_m=y_c,
                    z_m=0.0,
                    position_uncertainty_m=uncertainty_m,
                    confidence=confidence,
                    normalized_signal_peak=peak_sig,
                    observation_count=len(members),
                    detector_id=members[0].detector_id,
                    classification="suspected_hazard",
                    evidence_source=self.evidence_source,
                    observations=list(members),
                )
            )
        return out


def build_perception_payload(
    anomalies: List[GroundAnomalyCluster],
    mission_id: str = "survey-baseline",
    rover_id: str = "01",
) -> Dict[str, Any]:
    """Formats anomaly clusters into canonical perception_ground_anomalies JSON payload."""
    return {
        "schema_version": "1.0.0",
        "message_id": str(uuid.uuid4()),
        "rover_id": rover_id,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "data": {
            "mission_id": mission_id,
            "coordinate_system": "local_map",
            "frame_id": "map",
            "anomalies": [anom.to_schema_dict() for anom in anomalies],
        },
    }
