#!/usr/bin/env python3
"""
eval_ground_anomaly_baseline.py — Evaluation benchmark for EXP_GROUND_001.

Evaluates deterministic filtering and spatial-temporal clustering baseline
on ground_anomaly_dataset_v0.1 splits (val, test, train).

Metrics computed per metadata/metrics_definition.yaml:
- Matching radius: 0.50 m (greedy minimum distance assignment)
- Separates inert targets from natural geological disturbance
  (`background_mineralized_pocket`, reported as nuisance alarms).
- Reports both:
  1. Inert-only metrics (primary): Inert Recall, Inert Precision (treating
     unmatched clusters and mineralized-pocket clusters as FP), Inert F1,
     Nuisance Alarm Rate, and Operator-Screen Precision (treating duplicate
     clusters as extra operator markers).
  2. Combined (all 6 target types) metrics for backward-compatible comparison.
- Centroid Localization Error (mean, median, p95, max)
- Uncertainty Calibration Ratio
- Duplicate Cluster Ratio
- False Positive Density (FP / m^2)
- Degraded Reading Rejection Rate ("N/A" when 0 degraded readings injected)

Safety invariant: All detections are strictly classified as "suspected_hazard".
Never uses or implies "mine", "cleared", or "safe".
"""

from __future__ import annotations

import argparse
import json
import math
import os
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
    HEALTH_OK,
    DeterministicGroundFilter,
    GroundAnomalyCluster,
    GroundReading,
    SpatialTemporalClusterer,
    build_perception_payload,
)

NUISANCE_TARGET_TYPE = "background_mineralized_pocket"


def resolve_raw_dir(dataset_dir: Path, data_root: Optional[Path]) -> Path:
    """Resolves raw/ scenario directory via --data-root, $IKA_DATA_ROOT, or dataset_dir/data."""
    candidates: List[Path] = []
    if data_root is not None:
        candidates.append(data_root / "datasets" / dataset_dir.name / "raw")
        candidates.append(data_root / dataset_dir.name / "raw")
        candidates.append(data_root / "raw")
        candidates.append(data_root)

    env_root = os.environ.get("IKA_DATA_ROOT")
    if env_root:
        env_path = Path(env_root)
        candidates.append(env_path / "datasets" / dataset_dir.name / "raw")
        candidates.append(env_path / dataset_dir.name / "raw")

    candidates.append(dataset_dir / "data" / "raw")

    for cand in candidates:
        if cand.is_dir() and any(cand.glob("*.jsonl")):
            return cand

    searched = ", ".join(str(c) for c in candidates)
    raise FileNotFoundError(
        f"Could not locate raw/ scenario JSONL directory. Searched: {searched}. "
        f"Pass --data-root or set IKA_DATA_ROOT."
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


def _greedy_match(
    clusters: List[GroundAnomalyCluster],
    targets: List[Dict[str, Any]],
    match_radius_m: float,
) -> Tuple[set[int], set[int], List[Dict[str, Any]]]:
    """Matches clusters to a target subset using greedy minimum distance."""
    matched_cluster_indices: set[int] = set()
    candidate_pairs: List[Tuple[float, int, int]] = []

    for c_idx, cluster in enumerate(clusters):
        for g_idx, target in enumerate(targets):
            tgt_pos = target["position_map"]
            dx = cluster.x_m - tgt_pos["x_m"]
            dy = cluster.y_m - tgt_pos["y_m"]
            dist = math.sqrt(dx * dx + dy * dy)
            if dist <= match_radius_m:
                matched_cluster_indices.add(c_idx)
                candidate_pairs.append((dist, c_idx, g_idx))

    candidate_pairs.sort(key=lambda x: x[0])
    assigned_targets: set[int] = set()
    assigned_clusters: set[int] = set()
    matched_pairs: List[Dict[str, Any]] = []

    for dist, c_idx, g_idx in candidate_pairs:
        if g_idx not in assigned_targets and c_idx not in assigned_clusters:
            assigned_targets.add(g_idx)
            assigned_clusters.add(c_idx)
            cluster = clusters[c_idx]
            target = targets[g_idx]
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

    return assigned_targets, matched_cluster_indices, matched_pairs


def evaluate_scenario(
    readings: List[GroundReading],
    gt_data: Dict[str, Any],
    filter_stage: DeterministicGroundFilter,
    clusterer: SpatialTemporalClusterer,
    scenario_id: str,
    match_radius_m: float = 0.50,
) -> Dict[str, Any]:
    """Runs pipeline on a single scenario and matches against inert & nuisance targets."""
    passed_readings: List[GroundReading] = []
    total_degraded_injected = 0
    rejected_degraded = 0

    for r in readings:
        is_degraded = (r.health != HEALTH_OK) or (r.signal_quality < 0.50)
        if is_degraded:
            total_degraded_injected += 1

        if filter_stage.process(r):
            passed_readings.append(r)
        elif is_degraded:
            rejected_degraded += 1

    predicted_clusters = clusterer.cluster(passed_readings, scenario_prefix=scenario_id)

    all_targets = gt_data.get("ground_truth_targets", [])
    inert_targets = [t for t in all_targets if t.get("target_type") != NUISANCE_TARGET_TYPE]
    nuisance_targets = [t for t in all_targets if t.get("target_type") == NUISANCE_TARGET_TYPE]
    survey_area_m2 = float(gt_data.get("survey_area_m2", 144.0))

    # 1. Inert-only matching (primary)
    inert_assigned_t, inert_matched_c, inert_pairs = _greedy_match(
        predicted_clusters, inert_targets, match_radius_m
    )
    # 2. Nuisance (mineralized pocket) matching on remaining clusters
    nuisance_assigned_t, nuisance_matched_c, _ = _greedy_match(
        predicted_clusters, nuisance_targets, match_radius_m
    )
    nuisance_only_c = nuisance_matched_c - inert_matched_c

    # 3. Combined (all 6 types) matching for backward comparison
    all_assigned_t, all_matched_c, all_pairs = _greedy_match(
        predicted_clusters, all_targets, match_radius_m
    )

    tp_inert = len(inert_assigned_t)
    fn_inert = len(inert_targets) - tp_inert
    dups_inert = len(inert_matched_c) - tp_inert
    fp_spurious = len(predicted_clusters) - len(all_matched_c)
    nuisance_clusters = len(nuisance_only_c)
    fp_inert_total = fp_spurious + nuisance_clusters

    tp_all = len(all_assigned_t)
    fn_all = len(all_targets) - tp_all
    fp_all = fp_spurious
    dups_all = len(all_matched_c) - tp_all

    # Per-target-type breakdown
    target_type_stats: Dict[str, Dict[str, int]] = {}
    for g_idx, target in enumerate(all_targets):
        ttype = target.get("target_type", "unknown")
        if ttype not in target_type_stats:
            target_type_stats[ttype] = {"total": 0, "detected": 0}
        target_type_stats[ttype]["total"] += 1
        if g_idx in all_assigned_t:
            target_type_stats[ttype]["detected"] += 1

    return {
        "scenario_id": scenario_id,
        "total_readings": len(readings),
        "passed_readings": len(passed_readings),
        "total_degraded_injected": total_degraded_injected,
        "rejected_degraded": rejected_degraded,
        "survey_area_m2": survey_area_m2,
        "inert_target_count": len(inert_targets),
        "nuisance_pocket_count": len(nuisance_targets),
        "ground_truth_target_count": len(all_targets),
        "predicted_cluster_count": len(predicted_clusters),
        "tp_inert": tp_inert,
        "fp_inert_total": fp_inert_total,
        "fn_inert": fn_inert,
        "duplicates_inert": dups_inert,
        "nuisance_pockets_triggered": len(nuisance_assigned_t),
        "nuisance_clusters": nuisance_clusters,
        "fp_spurious": fp_spurious,
        "tp_all": tp_all,
        "fp_all": fp_all,
        "fn_all": fn_all,
        "duplicates_all": dups_all,
        "inert_pairs": inert_pairs,
        "all_pairs": all_pairs,
        "target_type_stats": target_type_stats,
        "predicted_clusters": predicted_clusters,
    }


def _loc_stats(pairs: List[Dict[str, Any]]) -> Dict[str, float]:
    errs = [p["distance_error_m"] for p in pairs]
    if not errs:
        return {
            "centroid_localization_error_mean_m": 0.0,
            "centroid_localization_error_median_m": 0.0,
            "centroid_localization_error_p95_m": 0.0,
            "centroid_localization_error_max_m": 0.0,
            "uncertainty_calibration_ratio": 0.0,
        }
    calib = sum(1 for p in pairs if p["uncertainty_calibrated"])
    return {
        "centroid_localization_error_mean_m": round(float(np.mean(errs)), 4),
        "centroid_localization_error_median_m": round(float(np.median(errs)), 4),
        "centroid_localization_error_p95_m": round(float(np.percentile(errs, 95)), 4),
        "centroid_localization_error_max_m": round(float(np.max(errs)), 4),
        "uncertainty_calibration_ratio": round(float(calib / len(errs)), 4),
    }


def compute_aggregate_metrics(
    scenario_results: List[Dict[str, Any]],
    experiment_id: str,
    split_name: str,
    config_params: Dict[str, Any],
) -> Dict[str, Any]:
    """Aggregates scenario evaluations into unified benchmark metrics."""
    total_clusters = sum(r["predicted_cluster_count"] for r in scenario_results)
    total_area_m2 = sum(r["survey_area_m2"] for r in scenario_results)
    total_degraded_injected = sum(r["total_degraded_injected"] for r in scenario_results)
    total_degraded_rejected = sum(r["rejected_degraded"] for r in scenario_results)

    # Inert-only primary aggregates
    total_inert = sum(r["inert_target_count"] for r in scenario_results)
    total_pockets = sum(r["nuisance_pocket_count"] for r in scenario_results)
    tp_inert = sum(r["tp_inert"] for r in scenario_results)
    fp_inert = sum(r["fp_inert_total"] for r in scenario_results)
    fn_inert = sum(r["fn_inert"] for r in scenario_results)
    dups_inert = sum(r["duplicates_inert"] for r in scenario_results)
    pockets_triggered = sum(r["nuisance_pockets_triggered"] for r in scenario_results)
    nuisance_clusters = sum(r["nuisance_clusters"] for r in scenario_results)
    fp_spurious = sum(r["fp_spurious"] for r in scenario_results)

    prec_inert = float(tp_inert / (tp_inert + fp_inert)) if (tp_inert + fp_inert) > 0 else 0.0
    rec_inert = float(tp_inert / (tp_inert + fn_inert)) if (tp_inert + fn_inert) > 0 else 0.0
    f1_inert = float(2.0 * prec_inert * rec_inert / (prec_inert + rec_inert)) if (prec_inert + rec_inert) > 0 else 0.0
    op_prec_inert = float(tp_inert / total_clusters) if total_clusters > 0 else 0.0
    nuisance_rate = float(pockets_triggered / total_pockets) if total_pockets > 0 else None

    # Combined (all 6 types) aggregates
    total_all = sum(r["ground_truth_target_count"] for r in scenario_results)
    tp_all = sum(r["tp_all"] for r in scenario_results)
    fp_all = sum(r["fp_all"] for r in scenario_results)
    fn_all = sum(r["fn_all"] for r in scenario_results)
    dups_all = sum(r["duplicates_all"] for r in scenario_results)

    prec_all = float(tp_all / (tp_all + fp_all)) if (tp_all + fp_all) > 0 else 0.0
    rec_all = float(tp_all / (tp_all + fn_all)) if (tp_all + fn_all) > 0 else 0.0
    f1_all = float(2.0 * prec_all * rec_all / (prec_all + rec_all)) if (prec_all + rec_all) > 0 else 0.0
    op_prec_all = float(tp_all / total_clusters) if total_clusters > 0 else 0.0

    inert_pairs: List[Dict[str, Any]] = []
    all_pairs: List[Dict[str, Any]] = []
    for r in scenario_results:
        inert_pairs.extend(r["inert_pairs"])
        all_pairs.extend(r["all_pairs"])

    degraded_rejection_rate: Optional[float] = (
        round(float(total_degraded_rejected / total_degraded_injected), 4)
        if total_degraded_injected > 0
        else None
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
        rate = float(round(det / tot, 4)) if tot > 0 else 0.0
        if ttype == NUISANCE_TARGET_TYPE:
            stats["nuisance_trigger_rate"] = rate
            stats["role"] = "geological_disturbance_nuisance"
        else:
            stats["recall"] = rate
            stats["role"] = "inert_target"

    return {
        "schema_version": "1.1",
        "experiment_id": experiment_id,
        "split": split_name,
        "evaluated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "config": config_params,
        "summary": {
            "total_scenarios": len(scenario_results),
            "surveyed_area_total_m2": round(total_area_m2, 2),
            "inert_targets_total": total_inert,
            "nuisance_pockets_total": total_pockets,
            "ground_truth_targets_total_all_types": total_all,
            "predicted_clusters_total": total_clusters,
            "markers_per_inert_target": round(float(total_clusters / max(total_inert, 1)), 4),
            "markers_per_all_target": round(float(total_clusters / max(total_all, 1)), 4),
            "true_positives_inert": tp_inert,
            "false_positives_inert_total": fp_inert,
            "false_positives_spurious_only": fp_spurious,
            "nuisance_clusters_mineralized_pocket": nuisance_clusters,
            "false_negatives_inert": fn_inert,
            "duplicate_clusters_inert": dups_inert,
        },
        "primary_metrics": {
            "evaluation_scope": "inert_targets_only (background_mineralized_pocket counted as nuisance FP)",
            "event_precision": round(prec_inert, 4),
            "event_recall": round(rec_inert, 4),
            "event_f1": round(f1_inert, 4),
            "operator_screen_precision_with_duplicates": round(op_prec_inert, 4),
            "nuisance_alarm_trigger_rate": round(nuisance_rate, 4) if nuisance_rate is not None else None,
            "nuisance_pockets_triggered": pockets_triggered,
        },
        "combined_all_6_types_metrics": {
            "note": "Includes background_mineralized_pocket as positive target for backward comparison",
            "tp": tp_all,
            "fp": fp_all,
            "fn": fn_all,
            "duplicate_clusters": dups_all,
            "event_precision": round(prec_all, 4),
            "event_recall": round(rec_all, 4),
            "event_f1": round(f1_all, 4),
            "operator_screen_precision_with_duplicates": round(op_prec_all, 4),
        },
        "localization_metrics": _loc_stats(inert_pairs),
        "localization_metrics_all_6_types": _loc_stats(all_pairs),
        "operational_metrics": {
            "duplicate_cluster_ratio_inert": round(float(dups_inert / max(tp_inert, 1)), 4),
            "duplicate_cluster_ratio_all": round(float(dups_all / max(tp_all, 1)), 4),
            "false_positive_density_inert_per_m2": round(float(fp_inert / total_area_m2), 6) if total_area_m2 > 0 else 0.0,
            "false_positive_density_spurious_per_m2": round(float(fp_spurious / total_area_m2), 6) if total_area_m2 > 0 else 0.0,
            "degraded_rejection_rate": degraded_rejection_rate,
            "total_degraded_injected": total_degraded_injected,
            "total_degraded_rejected": total_degraded_rejected,
        },
        "target_type_breakdown": target_type_breakdown,
        "scenarios": [
            {
                "scenario_id": r["scenario_id"],
                "tp_inert": r["tp_inert"],
                "fp_inert": r["fp_inert_total"],
                "fn_inert": r["fn_inert"],
                "duplicates_inert": r["duplicates_inert"],
                "nuisance_triggered": r["nuisance_pockets_triggered"],
                "inert_count": r["inert_target_count"],
                "pocket_count": r["nuisance_pocket_count"],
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
    data_root: Optional[Path] = None,
    signal_threshold: float = 0.28,
    eps_m: float = 0.45,
    min_samples: int = 4,
    match_radius_m: float = 0.50,
    merge_radius_m: float = 0.0,
) -> Dict[str, Any]:
    """Executes full benchmark evaluation on given split."""
    splits_file = dataset_dir / "splits" / f"{split_name}.txt"
    if not splits_file.exists():
        raise FileNotFoundError(f"Split file not found: {splits_file}")

    scenario_ids = [line.strip() for line in splits_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    raw_dir = resolve_raw_dir(dataset_dir, data_root)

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
        merge_radius_m=merge_radius_m,
    )

    scenario_results: List[Dict[str, Any]] = []
    all_predicted_clusters: List[GroundAnomalyCluster] = []

    for sc_id in scenario_ids:
        jsonl_path = raw_dir / f"{sc_id}.jsonl"
        gt_path = raw_dir / f"{sc_id}_ground_truth.json"

        if not jsonl_path.exists() or not gt_path.exists():
            raise FileNotFoundError(f"Scenario files missing for {sc_id} in {raw_dir}")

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
        "merge_radius_m": merge_radius_m,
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
        help="Path to ground anomaly dataset metadata/splits directory",
    )
    parser.add_argument(
        "--data-root",
        type=Path,
        default=None,
        help="Optional data root containing datasets/ground_anomaly_dataset_v0.1/raw (or falls back to $IKA_DATA_ROOT and dataset/data/raw)",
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
    parser.add_argument(
        "--merge-radius",
        type=float,
        default=0.0,
        help="Optional post-clustering centroid merge radius in meters (0.0 disables; 0.55 for EXP_GROUND_002)",
    )

    args = parser.parse_args()

    splits = ["val", "test"] if args.split == "all" else [args.split]

    print("==================================================")
    print("=== EXP_GROUND_001 Ground Baseline Evaluation ===")
    print("==================================================")
    print(f"Dataset:          {args.dataset}")
    print(f"Data Root:        {args.data_root or os.environ.get('IKA_DATA_ROOT') or 'repo-local'}")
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
            data_root=args.data_root,
            signal_threshold=args.signal_threshold,
            eps_m=args.eps,
            min_samples=args.min_samples,
            match_radius_m=args.match_radius,
            merge_radius_m=args.merge_radius,
        )

        p = metrics["primary_metrics"]
        comb = metrics["combined_all_6_types_metrics"]
        loc = metrics["localization_metrics"]
        op = metrics["operational_metrics"]
        summ = metrics["summary"]

        deg_str = (
            f"{op['degraded_rejection_rate']:.4f} ({op['total_degraded_rejected']}/{op['total_degraded_injected']})"
            if op["degraded_rejection_rate"] is not None
            else "N/A (0/0)"
        )

        print(f"\n[Split: {sp.upper()}] (Scenarios: {summ['total_scenarios']}, Inert Targets: {summ['inert_targets_total']}, Nuisance Pockets: {summ['nuisance_pockets_total']})")
        print(f"  [Inert-Only Primary]")
        print(f"    TP: {summ['true_positives_inert']} | FP (spurious+nuisance): {summ['false_positives_inert_total']} ({summ['false_positives_spurious_only']}+{summ['nuisance_clusters_mineralized_pocket']}) | FN: {summ['false_negatives_inert']} | Dups: {summ['duplicate_clusters_inert']}")
        print(f"    Event Precision: {p['event_precision']:.4f} | Event Recall: {p['event_recall']:.4f} | Event F1: {p['event_f1']:.4f}")
        print(f"    Operator Screen: {summ['predicted_clusters_total']} markers ({summ['markers_per_inert_target']:.2f}/inert target) -> Screen Precision: {p['operator_screen_precision_with_duplicates']:.4f}")
        print(f"  [Combined 6-Type] TP: {comb['tp']}, FP: {comb['fp']}, Prec: {comb['event_precision']:.4f}, Rec: {comb['event_recall']:.4f}, F1: {comb['event_f1']:.4f}")
        print(f"  [Localization (Inert)] CLE Mean: {loc['centroid_localization_error_mean_m']:.4f} m (Median: {loc['centroid_localization_error_median_m']:.4f} m, p95: {loc['centroid_localization_error_p95_m']:.4f} m)")
        print(f"  [Uncertainty Cal]  {loc['uncertainty_calibration_ratio']:.4f}")
        print(f"  [Duplicate Ratio]  {op['duplicate_cluster_ratio_inert']:.4f} (inert) / {op['duplicate_cluster_ratio_all']:.4f} (all)")
        print(f"  [FP Density]       {op['false_positive_density_inert_per_m2']:.6f} / m^2 (inert) | {op['false_positive_density_spurious_per_m2']:.6f} / m^2 (spurious)")
        print(f"  [Degraded Reject]  {deg_str}")
        print("\n  Target Type Breakdown:")
        for ttype, stats in metrics["target_type_breakdown"].items():
            if "recall" in stats:
                print(f"    - {ttype:32s}: {stats['detected']}/{stats['total']} (Recall: {stats['recall']:.2f})")
            else:
                print(f"    - {ttype:32s}: {stats['detected']}/{stats['total']} (Nuisance Trigger Rate: {stats['nuisance_trigger_rate']:.2f})")

    print("\nBenchmark completed successfully.")


if __name__ == "__main__":
    main()
