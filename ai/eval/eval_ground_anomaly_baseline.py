#!/usr/bin/env python3
"""
eval_ground_anomaly_baseline.py — Evaluation benchmark for EXP_GROUND_001.

Evaluates deterministic filtering and spatial-temporal clustering baseline
on ground_anomaly_dataset_v0.1 splits (val, test, train).

Metrics computed strictly per metadata/metrics_definition.yaml:
- Matching radius: 0.50 m (greedy minimum distance assignment)
- True Positives (TP): Ground-truth target matched by at least one estimated cluster within match_radius_m
- False Positives (FP): Estimated anomaly cluster with no ground-truth target within match_radius_m
- False Negatives (FN): Ground-truth target with zero matching anomaly clusters
- Duplicate Clusters: Additional clusters matching an already-matched target
- Event Precision: TP / (TP + FP)
- Event Recall: TP / (TP + FN)
- Event F1: 2 * (Precision * Recall) / (Precision + Recall)
- Centroid Localization Error (mean, median, p95, max)
- Uncertainty Calibration Ratio: count(error <= reported_uncertainty) / count(total_matched)
- Duplicate Cluster Ratio: (total_matched_clusters - TP) / max(TP, 1)
- False Positive Density: FP / surveyed_area_m2
- Degraded Reading Rejection Rate: rejected_degraded / total_injected_degraded
- Per-target-type detection statistics

Safety invariant: All detections are strictly classified as "suspected_hazard".
Never uses or implies "mine", "cleared", or "safe".
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

# Ensure root is in path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ai.eval.ground_clustering import (
    HEALTH_DEGRADED,
    HEALTH_FAULT,
    HEALTH_OK,
    DeterministicGroundFilter,
    GroundAnomalyCluster,
    GroundReading,
    SpatialTemporalClusterer,
    build_perception_payload,
)


def load_scenario(scenario_jsonl: Path) -> List[GroundReading]:
    """Reads streaming observation records from a scenario JSONL file."""
    readings: List[GroundReading] = []
    with open(scenario_jsonl, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            if record.get("type") == "observation":
                readings.append(GroundReading.from_dataset_record(record))
    return readings


def load_ground_truth(gt_path: Path) -> Dict[str, Any]:
    """Loads ground-truth target catalog for a scenario."""
    with open(gt_path, "r", encoding="utf-8") as f:
        return json.load(f)


def evaluate_scenario(
    readings: List[GroundReading],
    gt_data: Dict[str, Any],
    filter_stage: DeterministicGroundFilter,
    clusterer: SpatialTemporalClusterer,
    scenario_id: str,
    match_radius_m: float = 0.50,
) -> Dict[str, Any]:
    """Runs pipeline on a single scenario and matches against ground truth targets."""
    # 1. Preprocessing filter
    passed_readings: List[GroundReading] = []
    total_degraded_injected = 0
    rejected_degraded = 0

    for r in readings:
        is_degraded = (r.health != HEALTH_OK) or (r.signal_quality < 0.50)
        if is_degraded:
            total_degraded_injected += 1

        if filter_stage.process(r):
            passed_readings.append(r)
        else:
            if is_degraded:
                rejected_degraded += 1

    # 2. Spatial-temporal clustering
    predicted_clusters = clusterer.cluster(passed_readings, scenario_prefix=scenario_id)

    # 3. Ground truth matching strictly per metadata/metrics_definition.yaml
    gt_targets = gt_data.get("ground_truth_targets", [])
    survey_area_m2 = float(gt_data.get("survey_area_m2", 144.0))

    # Identify which clusters have at least one ground-truth target within match_radius_m
    matched_cluster_indices: set[int] = set()
    candidate_pairs: List[Tuple[float, int, int]] = []

    for c_idx, cluster in enumerate(predicted_clusters):
        for g_idx, target in enumerate(gt_targets):
            tgt_pos = target["position_map"]
            dx = cluster.x_m - tgt_pos["x_m"]
            dy = cluster.y_m - tgt_pos["y_m"]
            dist = math.sqrt(dx * dx + dy * dy)
            if dist <= match_radius_m:
                matched_cluster_indices.add(c_idx)
                candidate_pairs.append((dist, c_idx, g_idx))

    # Greedy minimum distance assignment for 1-to-1 TP pairing
    candidate_pairs.sort(key=lambda x: x[0])
    assigned_targets: set[int] = set()
    assigned_clusters: set[int] = set()
    matched_pairs: List[Dict[str, Any]] = []

    for dist, c_idx, g_idx in candidate_pairs:
        if g_idx not in assigned_targets and c_idx not in assigned_clusters:
            assigned_targets.add(g_idx)
            assigned_clusters.add(c_idx)
            cluster = predicted_clusters[c_idx]
            target = gt_targets[g_idx]
            matched_pairs.append({
                "cluster_id": cluster.anomaly_id,
                "target_id": target["target_id"],
                "target_type": target.get("target_type", "unknown"),
                "distance_error_m": dist,
                "reported_uncertainty_m": cluster.position_uncertainty_m,
                "uncertainty_calibrated": (dist <= cluster.position_uncertainty_m),
                "pred_x": cluster.x_m,
                "pred_y": cluster.y_m,
                "gt_x": target["position_map"]["x_m"],
                "gt_y": target["position_map"]["y_m"],
                "gt_depth_m": target.get("depth_m", 0.0),
                "gt_peak_amp": target.get("peak_amplitude", 0.0),
                "pred_confidence": cluster.confidence,
                "obs_count": cluster.observation_count,
            })

    # Exact definitions per metadata/metrics_definition.yaml
    tp_count = len(assigned_targets)
    fn_count = len(gt_targets) - tp_count
    fp_count = len(predicted_clusters) - len(matched_cluster_indices)
    duplicate_count = len(matched_cluster_indices) - tp_count

    # Per-target-type breakdown
    target_type_stats: Dict[str, Dict[str, int]] = {}
    for g_idx, target in enumerate(gt_targets):
        ttype = target.get("target_type", "unknown")
        if ttype not in target_type_stats:
            target_type_stats[ttype] = {"total": 0, "detected": 0}
        target_type_stats[ttype]["total"] += 1
        if g_idx in assigned_targets:
            target_type_stats[ttype]["detected"] += 1

    return {
        "scenario_id": scenario_id,
        "total_readings": len(readings),
        "passed_readings": len(passed_readings),
        "total_degraded_injected": total_degraded_injected,
        "rejected_degraded": rejected_degraded,
        "survey_area_m2": survey_area_m2,
        "ground_truth_target_count": len(gt_targets),
        "predicted_cluster_count": len(predicted_clusters),
        "tp": tp_count,
        "fp": fp_count,
        "fn": fn_count,
        "duplicates": duplicate_count,
        "matched_pairs": matched_pairs,
        "target_type_stats": target_type_stats,
        "predicted_clusters": predicted_clusters,
    }


def compute_aggregate_metrics(
    scenario_results: List[Dict[str, Any]],
    experiment_id: str,
    split_name: str,
    config_params: Dict[str, Any],
) -> Dict[str, Any]:
    """Aggregates scenario evaluations into unified benchmark metrics."""
    total_tp = sum(r["tp"] for r in scenario_results)
    total_fp = sum(r["fp"] for r in scenario_results)
    total_fn = sum(r["fn"] for r in scenario_results)
    total_gt = sum(r["ground_truth_target_count"] for r in scenario_results)
    total_clusters = sum(r["predicted_cluster_count"] for r in scenario_results)
    total_area_m2 = sum(r["survey_area_m2"] for r in scenario_results)
    total_duplicates = sum(r["duplicates"] for r in scenario_results)
    total_degraded_injected = sum(r["total_degraded_injected"] for r in scenario_results)
    total_degraded_rejected = sum(r["rejected_degraded"] for r in scenario_results)

    precision = float(total_tp / (total_tp + total_fp)) if (total_tp + total_fp) > 0 else 0.0
    recall = float(total_tp / (total_tp + total_fn)) if (total_tp + total_fn) > 0 else 0.0
    f1 = float(2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

    all_pairs: List[Dict[str, Any]] = []
    for r in scenario_results:
        all_pairs.extend(r["matched_pairs"])

    distance_errors = [p["distance_error_m"] for p in all_pairs]
    if distance_errors:
        cle_mean = float(np.mean(distance_errors))
        cle_median = float(np.median(distance_errors))
        cle_p95 = float(np.percentile(distance_errors, 95))
        cle_max = float(np.max(distance_errors))
        calibrated_count = sum(1 for p in all_pairs if p["uncertainty_calibrated"])
        calib_ratio = float(calibrated_count / len(distance_errors))
    else:
        cle_mean = 0.0
        cle_median = 0.0
        cle_p95 = 0.0
        cle_max = 0.0
        calib_ratio = 0.0

    duplicate_ratio = float(total_duplicates / max(total_tp, 1))
    fp_density_per_m2 = float(total_fp / total_area_m2) if total_area_m2 > 0 else 0.0
    degraded_rejection_rate = (
        float(total_degraded_rejected / total_degraded_injected)
        if total_degraded_injected > 0
        else 1.0
    )

    target_type_breakdown: Dict[str, Dict[str, Any]] = {}
    for r in scenario_results:
        for ttype, stats in r["target_type_stats"].items():
            if ttype not in target_type_breakdown:
                target_type_breakdown[ttype] = {"total": 0, "detected": 0}
            target_type_breakdown[ttype]["total"] += stats["total"]
            target_type_breakdown[ttype]["detected"] += stats["detected"]

    for ttype, stats in target_type_breakdown.items():
        tot = stats["total"]
        det = stats["detected"]
        stats["recall"] = float(round(det / tot, 4)) if tot > 0 else 0.0

    return {
        "schema_version": "1.0",
        "experiment_id": experiment_id,
        "split": split_name,
        "evaluated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "config": config_params,
        "summary": {
            "total_scenarios": len(scenario_results),
            "surveyed_area_total_m2": round(total_area_m2, 2),
            "ground_truth_targets_total": total_gt,
            "predicted_clusters_total": total_clusters,
            "true_positives": total_tp,
            "false_positives": total_fp,
            "false_negatives": total_fn,
            "duplicate_clusters": total_duplicates,
        },
        "primary_metrics": {
            "event_precision": round(precision, 4),
            "event_recall": round(recall, 4),
            "event_f1": round(f1, 4),
        },
        "localization_metrics": {
            "centroid_localization_error_mean_m": round(cle_mean, 4),
            "centroid_localization_error_median_m": round(cle_median, 4),
            "centroid_localization_error_p95_m": round(cle_p95, 4),
            "centroid_localization_error_max_m": round(cle_max, 4),
            "uncertainty_calibration_ratio": round(calib_ratio, 4),
        },
        "operational_metrics": {
            "duplicate_cluster_ratio": round(duplicate_ratio, 4),
            "false_positive_density_per_m2": round(fp_density_per_m2, 6),
            "degraded_rejection_rate": round(degraded_rejection_rate, 4),
            "total_degraded_injected": total_degraded_injected,
            "total_degraded_rejected": total_degraded_rejected,
        },
        "target_type_breakdown": target_type_breakdown,
        "scenarios": [
            {
                "scenario_id": r["scenario_id"],
                "tp": r["tp"],
                "fp": r["fp"],
                "fn": r["fn"],
                "duplicates": r["duplicates"],
                "gt_count": r["ground_truth_target_count"],
                "pred_count": r["predicted_cluster_count"],
            }
            for r in scenario_results
        ],
    }


def run_benchmark(
    dataset_dir: Path,
    split_name: str,
    experiment_id: str,
    output_dir: Path,
    signal_threshold: float = 0.28,
    eps_m: float = 0.45,
    min_samples: int = 4,
    match_radius_m: float = 0.50,
) -> Dict[str, Any]:
    """Executes full benchmark evaluation on given split."""
    splits_file = dataset_dir / "splits" / f"{split_name}.txt"
    if not splits_file.exists():
        raise FileNotFoundError(f"Split file not found: {splits_file}")

    scenario_ids = [line.strip() for line in splits_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    raw_dir = dataset_dir / "data" / "raw"

    filter_stage = DeterministicGroundFilter(
        signal_threshold=signal_threshold,
        min_signal_quality=0.50,
        required_health=HEALTH_OK,
    )
    clusterer = SpatialTemporalClusterer(
        eps_m=eps_m,
        min_samples=min_samples,
        weighting_power=2.0,
        min_uncertainty_m=0.20,
    )

    scenario_results: List[Dict[str, Any]] = []
    all_predicted_clusters: List[GroundAnomalyCluster] = []

    for sc_id in scenario_ids:
        jsonl_path = raw_dir / f"{sc_id}.jsonl"
        gt_path = raw_dir / f"{sc_id}_ground_truth.json"

        if not jsonl_path.exists() or not gt_path.exists():
            raise FileNotFoundError(f"Scenario files missing for {sc_id}")

        readings = load_scenario(jsonl_path)
        gt_data = load_ground_truth(gt_path)

        res = evaluate_scenario(
            readings=readings,
            gt_data=gt_data,
            filter_stage=filter_stage,
            clusterer=clusterer,
            scenario_id=sc_id,
            match_radius_m=match_radius_m,
        )
        scenario_results.append(res)
        all_predicted_clusters.extend(res["predicted_clusters"])

    config_params = {
        "dataset_name": dataset_dir.name,
        "signal_threshold": signal_threshold,
        "eps_m": eps_m,
        "min_samples": min_samples,
        "match_radius_m": match_radius_m,
        "min_signal_quality": 0.50,
        "required_health": "HEALTH_OK",
        "weighting_power": 2.0,
        "min_uncertainty_m": 0.20,
    }

    metrics = compute_aggregate_metrics(
        scenario_results=scenario_results,
        experiment_id=experiment_id,
        split_name=split_name,
        config_params=config_params,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    metrics_file = output_dir / f"metrics_ground_baseline_{split_name}.json"
    with open(metrics_file, "w", encoding="utf-8", newline="\n") as f:
        json.dump(metrics, f, indent=2)

    # Save an example canonical ROS / Ground Station perception payload
    if all_predicted_clusters:
        example_payload = build_perception_payload(
            anomalies=all_predicted_clusters[:10],
            mission_id=f"benchmark-{split_name}",
            rover_id="01",
        )
        payload_file = output_dir / f"sample_perception_ground_anomalies_{split_name}.json"
        with open(payload_file, "w", encoding="utf-8", newline="\n") as f:
            json.dump(example_payload, f, indent=2)

    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate ground anomaly baseline on dataset splits")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=ROOT / "ai" / "datasets" / "ground_anomaly_dataset_v0.1",
        help="Path to ground anomaly dataset directory",
    )
    parser.add_argument(
        "--split",
        choices=["val", "test", "train", "all"],
        default="all",
        help="Dataset split to evaluate (default: all -> val and test)",
    )
    parser.add_argument(
        "--experiment",
        type=str,
        default="EXP_GROUND_001",
        help="Experiment identifier",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "ai" / "experiments" / "EXP_GROUND_001",
        help="Directory to save experiment metrics and artifacts",
    )
    parser.add_argument(
        "--signal-threshold",
        type=float,
        default=0.28,
        help="Normalized signal candidate threshold",
    )
    parser.add_argument(
        "--eps",
        type=float,
        default=0.45,
        help="DBSCAN / Euclidean spatial clustering radius in meters",
    )
    parser.add_argument(
        "--min-samples",
        type=int,
        default=4,
        help="Minimum samples required to confirm an anomaly cluster",
    )
    parser.add_argument(
        "--match-radius",
        type=float,
        default=0.50,
        help="Ground-truth match radius in meters",
    )

    args = parser.parse_args()

    splits = ["val", "test"] if args.split == "all" else [args.split]

    print(f"==================================================")
    print(f"=== EXP_GROUND_001 Ground Baseline Evaluation ===")
    print(f"==================================================")
    print(f"Dataset:          {args.dataset}")
    print(f"Experiment ID:    {args.experiment}")
    print(f"Signal threshold: {args.signal_threshold}")
    print(f"Clustering (eps): {args.eps} m")
    print(f"Min samples:      {args.min_samples}")
    print(f"Match radius:     {args.match_radius} m")
    print(f"Output directory: {args.output_dir}")
    print("-" * 50)

    for sp in splits:
        metrics = run_benchmark(
            dataset_dir=args.dataset,
            split_name=sp,
            experiment_id=args.experiment,
            output_dir=args.output_dir,
            signal_threshold=args.signal_threshold,
            eps_m=args.eps,
            min_samples=args.min_samples,
            match_radius_m=args.match_radius,
        )

        p = metrics["primary_metrics"]
        loc = metrics["localization_metrics"]
        op = metrics["operational_metrics"]
        summ = metrics["summary"]

        print(f"\n[Split: {sp.upper()}] (Scenarios: {summ['total_scenarios']}, GT Targets: {summ['ground_truth_targets_total']})")
        print(f"  TP: {summ['true_positives']} | FP: {summ['false_positives']} | FN: {summ['false_negatives']} | Duplicates: {summ['duplicate_clusters']}")
        print(f"  Event Precision: {p['event_precision']:.4f}")
        print(f"  Event Recall:    {p['event_recall']:.4f}")
        print(f"  Event F1:        {p['event_f1']:.4f}")
        print(f"  CLE Mean:        {loc['centroid_localization_error_mean_m']:.4f} m (Median: {loc['centroid_localization_error_median_m']:.4f} m, p95: {loc['centroid_localization_error_p95_m']:.4f} m)")
        print(f"  Uncertainty Cal: {loc['uncertainty_calibration_ratio']:.4f}")
        print(f"  Duplicate Ratio: {op['duplicate_cluster_ratio']:.4f}")
        print(f"  FP Density:      {op['false_positive_density_per_m2']:.6f} / m^2")
        print(f"  Degraded Reject: {op['degraded_rejection_rate']:.4f} ({op['total_degraded_rejected']}/{op['total_degraded_injected']})")
        print("\n  Target Type Breakdown:")
        for ttype, stats in metrics["target_type_breakdown"].items():
            print(f"    - {ttype:32s}: {stats['detected']}/{stats['total']} (Recall: {stats['recall']:.2f})")

    print("\nBenchmark completed successfully.")


if __name__ == "__main__":
    main()
