#!/usr/bin/env python3
"""
eval_ground_classifier_b6.py — Train & evaluate B6 ML nuisance classifier (EXP_GROUND_003).

Protocol (strictly zero test peeking):
1. Extract consolidated clusters (merge_radius_m=0.55) from `train`, `val`, `test`.
2. Fit pure-NumPy L2 Logistic Regression (`GroundAnomalyClassifier`) ONLY on `train`.
3. Select operating threshold ONLY on `val` (maximizing Inert F1 with zero recall loss on `val`).
4. Evaluate once on unseen `test` and save model + metrics to `ai/experiments/EXP_GROUND_003/`.

Safety invariant: Low-priority clusters are flagged as geological nuisance candidates,
never erased from raw logs and never labeled "safe" or "cleared".
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
PKG = ROOT / "ros2_ws" / "src" / "rover_ground_anomaly"
if str(PKG) not in sys.path:
    sys.path.insert(0, str(PKG))

from ai.eval.eval_ground_anomaly_baseline import (
    NUISANCE_TARGET_TYPE,
    _greedy_match,
    _loc_stats,
    load_ground_truth,
    load_scenario,
    resolve_raw_dir,
)
from rover_ground_anomaly.ground_classifier import (
    FEATURE_NAMES,
    GroundAnomalyClassifier,
    extract_cluster_features,
)
from rover_ground_anomaly.ground_clustering import (
    HEALTH_OK,
    DeterministicGroundFilter,
    GroundAnomalyCluster,
    SpatialTemporalClusterer,
)


def collect_split_clusters(
    dataset_dir: Path,
    raw_dir: Path,
    split_name: str,
    merge_radius_m: float = 0.55,
) -> List[Dict[str, Any]]:
    """Runs B3/EXP_GROUND_002 clustering on every scenario in a split."""
    sc_ids = [
        l.strip()
        for l in (dataset_dir / "splits" / f"{split_name}.txt").read_text(encoding="utf-8").splitlines()
        if l.strip()
    ]
    out: List[Dict[str, Any]] = []
    for sc in sc_ids:
        readings = load_scenario(raw_dir / f"{sc}.jsonl")
        gt = load_ground_truth(raw_dir / f"{sc}_ground_truth.json")
        flt = DeterministicGroundFilter(0.28, 0.50, HEALTH_OK)
        passed = [r for r in readings if flt.process(r)]
        clust = SpatialTemporalClusterer(0.45, 4, 2.0, 0.20, merge_radius_m=merge_radius_m)
        clusters = clust.cluster(passed, sc)

        all_t = gt["ground_truth_targets"]
        inert_t = [t for t in all_t if t["target_type"] != NUISANCE_TARGET_TYPE]
        pocket_t = [t for t in all_t if t["target_type"] == NUISANCE_TARGET_TYPE]

        _, inert_mc, _ = _greedy_match(clusters, inert_t, 0.50)
        labels = [1 if i in inert_mc else 0 for i in range(len(clusters))]
        feats = [extract_cluster_features(c) for c in clusters]

        out.append({
            "scenario_id": sc,
            "area_m2": float(gt.get("survey_area_m2", 144.0)),
            "inert_targets": inert_t,
            "pocket_targets": pocket_t,
            "all_targets": all_t,
            "clusters": clusters,
            "labels": labels,
            "features": feats,
        })
    return out


def evaluate_with_classifier(
    split_records: List[Dict[str, Any]],
    clf: GroundAnomalyClassifier,
    split_name: str,
) -> Dict[str, Any]:
    """Evaluates high-priority suspected_hazard clusters selected by clf."""
    total_inert = 0
    total_pockets = 0
    total_area = 0.0
    tp_inert = 0
    fp_spurious = 0
    nuisance_clusters = 0
    pockets_triggered = 0
    dups_inert = 0
    total_high_prio = 0
    total_flagged_nuisance = 0
    all_pairs: List[Dict[str, Any]] = []

    for rec in split_records:
        total_inert += len(rec["inert_targets"])
        total_pockets += len(rec["pocket_targets"])
        total_area += rec["area_m2"]

        high_prio: List[GroundAnomalyCluster] = []
        for c, f in zip(rec["clusters"], rec["features"]):
            prob = float(clf.predict_proba(f.reshape(1, -1))[0])
            if prob >= clf.threshold:
                high_prio.append(c)
            else:
                total_flagged_nuisance += 1

        total_high_prio += len(high_prio)
        inert_at, inert_mc, pairs = _greedy_match(high_prio, rec["inert_targets"], 0.50)
        pock_at, pock_mc, _ = _greedy_match(high_prio, rec["pocket_targets"], 0.50)
        _, all_mc, _ = _greedy_match(high_prio, rec["all_targets"], 0.50)

        tp = len(inert_at)
        tp_inert += tp
        dups_inert += len(inert_mc) - tp
        nuisance_clusters += len(pock_mc - inert_mc)
        pockets_triggered += len(pock_at)
        fp_spurious += len(high_prio) - len(all_mc)
        all_pairs.extend(pairs)

    fn_inert = total_inert - tp_inert
    fp_inert = fp_spurious + nuisance_clusters
    prec = tp_inert / (tp_inert + fp_inert) if (tp_inert + fp_inert) > 0 else 0.0
    rec_rate = tp_inert / (tp_inert + fn_inert) if (tp_inert + fn_inert) > 0 else 0.0
    f1 = 2.0 * prec * rec_rate / (prec + rec_rate) if (prec + rec_rate) > 0 else 0.0
    screen_prec = tp_inert / total_high_prio if total_high_prio > 0 else 0.0
    nuisance_rate = pockets_triggered / total_pockets if total_pockets > 0 else 0.0

    return {
        "schema_version": "1.0",
        "experiment_id": "EXP_GROUND_003",
        "split": split_name,
        "evaluated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "classifier_threshold": round(clf.threshold, 4),
        "summary": {
            "total_scenarios": len(split_records),
            "surveyed_area_total_m2": round(total_area, 2),
            "inert_targets_total": total_inert,
            "nuisance_pockets_total": total_pockets,
            "high_priority_markers": total_high_prio,
            "flagged_low_priority_nuisance": total_flagged_nuisance,
            "markers_per_inert_target": round(total_high_prio / max(total_inert, 1), 4),
            "true_positives_inert": tp_inert,
            "false_positives_inert_total": fp_inert,
            "false_positives_spurious_only": fp_spurious,
            "nuisance_clusters_mineralized_pocket": nuisance_clusters,
            "false_negatives_inert": fn_inert,
            "duplicate_clusters_inert": dups_inert,
        },
        "primary_metrics": {
            "event_precision": round(prec, 4),
            "event_recall": round(rec_rate, 4),
            "event_f1": round(f1, 4),
            "operator_screen_precision": round(screen_prec, 4),
            "nuisance_alarm_trigger_rate": round(nuisance_rate, 4),
            "nuisance_pockets_triggered": pockets_triggered,
        },
        "localization_metrics": _loc_stats(all_pairs),
        "operational_metrics": {
            "duplicate_cluster_ratio_inert": round(dups_inert / max(tp_inert, 1), 4),
            "false_positive_density_inert_per_m2": round(fp_inert / total_area, 6) if total_area > 0 else 0.0,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate B6 ML nuisance classifier (EXP_GROUND_003)")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=ROOT / "ai" / "datasets" / "ground_anomaly_dataset_v0.1",
    )
    parser.add_argument("--data-root", type=Path, default=None)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "ai" / "experiments" / "EXP_GROUND_003",
    )
    args = parser.parse_args()

    raw_dir = resolve_raw_dir(args.dataset, args.data_root)
    train_recs = collect_split_clusters(args.dataset, raw_dir, "train", merge_radius_m=0.55)
    val_recs = collect_split_clusters(args.dataset, raw_dir, "val", merge_radius_m=0.55)
    test_recs = collect_split_clusters(args.dataset, raw_dir, "test", merge_radius_m=0.55)

    X_train = np.vstack([f for r in train_recs for f in r["features"]])
    y_train = np.array([y for r in train_recs for y in r["labels"]], dtype=np.float64)

    clf = GroundAnomalyClassifier().fit(X_train, y_train, l2_reg=0.5, lr=0.15, epochs=2000)

    # Select threshold strictly on VAL: maximize Inert F1 while keeping max VAL inert recall
    best_thr = 0.50
    best_key = (-1.0, -1.0)
    for thr in np.linspace(0.20, 0.85, 66):
        clf.threshold = float(thr)
        m = evaluate_with_classifier(val_recs, clf, "val")
        key = (m["primary_metrics"]["event_recall"], m["primary_metrics"]["event_f1"])
        if key > best_key:
            best_key = key
            best_thr = float(thr)

    clf.threshold = round(best_thr, 4)

    val_metrics = evaluate_with_classifier(val_recs, clf, "val")
    test_metrics = evaluate_with_classifier(test_recs, clf, "test")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    clf.save(args.output_dir / "model_b6_logreg_v0.1.json")
    (args.output_dir / "metrics_b6_val.json").write_text(json.dumps(val_metrics, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "metrics_b6_test.json").write_text(json.dumps(test_metrics, indent=2) + "\n", encoding="utf-8")

    print("=== EXP_GROUND_003 — B6 ML Nuisance Classifier ===")
    print(f"Train clusters: {len(y_train)} ({int(np.sum(y_train==1))} inert, {int(np.sum(y_train==0))} nuisance/FP)")
    print(f"Val-selected threshold: {clf.threshold:.4f}")
    print("Learned weights:", {k: round(float(v), 3) for k, v in zip(FEATURE_NAMES, clf.weights)})
    for name, m in [("VAL", val_metrics), ("TEST", test_metrics)]:
        pm = m["primary_metrics"]
        sm = m["summary"]
        lm = m["localization_metrics"]
        print(f"\n[{name}] Inert TP={sm['true_positives_inert']}/{sm['inert_targets_total']}, "
              f"FP={sm['false_positives_inert_total']} (spurious={sm['false_positives_spurious_only']}, nuisance={sm['nuisance_clusters_mineralized_pocket']}), "
              f"Flagged Nuisance={sm['flagged_low_priority_nuisance']}")
        print(f"  Precision={pm['event_precision']:.4f} | Recall={pm['event_recall']:.4f} | F1={pm['event_f1']:.4f} | ScreenP={pm['operator_screen_precision']:.4f}")
        print(f"  Nuisance Trigger Rate={pm['nuisance_alarm_trigger_rate']:.4f} ({pm['nuisance_pockets_triggered']}/{sm['nuisance_pockets_total']})")
        print(f"  Markers={sm['high_priority_markers']} ({sm['markers_per_inert_target']:.2f}/inert) | CLE={lm['centroid_localization_error_mean_m']:.4f} m | Cal={lm['uncertainty_calibration_ratio']:.4f}")


if __name__ == "__main__":
    main()
