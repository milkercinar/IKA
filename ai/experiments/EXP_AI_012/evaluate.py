#!/usr/bin/env python3
"""Evaluate EXP_AI_012 with the EXP_FUSION_003/005 metrics (ai/eval/eval_perception_motion.py detection_run),
one scene per terrain (static rover; objects with ground z). Run in ika-dev-ai:
    python3 ai/experiments/EXP_AI_012/evaluate.py /data/ika/experiments/EXP_AI_012 --out ai/experiments/EXP_AI_012/metrics.json
"""
import argparse
import datetime
import json
from pathlib import Path
import sys

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "eval"))
from eval_perception_motion import detection_run  # noqa: E402

ELIGIBILITY = {"range_m": {"person": [2.0, 10.5], "backpack": [2.0, 7.0]}, "edge_margin_px": 10}   # EXP_FUSION_003
EDGE_FA = {"min_inside_share": 0.5}                                                                 # EXP_FUSION_005
MIN_ELIGIBLE = 20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    sc = yaml.safe_load((HERE / "scenario.yaml").read_text())
    result = {"experiment": "EXP_AI_012", "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
              "terrains": {}, "targets": {}}
    for name, t in sc["terrains"].items():
        scene = {"objects": t["objects"], "models": sc["models"], "eligibility": ELIGIBILITY, "edge_fa": EDGE_FA}
        det = detection_run(a.root / name / "detections", scene)
        result["terrains"][name] = det
        tg = {}
        for cls, c in det["by_class"].items():
            enough = c["eligible_scans"] >= MIN_ELIGIBLE
            tg[f"D1_{cls}_recall_ge_0.90"] = (c["recall"] >= 0.90) if enough else "NOT_ENOUGH_DATA"
        rate = det["edge_false_alarms"]["per_100_scans"]
        tg["F1e_edge_false_alarms_per_100_le_1"] = rate is not None and rate <= 1
        result["targets"][name] = tg
    a.out.write_text(json.dumps(result, indent=2) + "\n")
    for name, det in result["terrains"].items():
        print(name, "scans", det["scans"], {c: (v["eligible_scans"], v["recall"], v["horizontal_error_m"].get("median")) for c, v in det["by_class"].items()},
              "edgeFA", det["edge_false_alarms"]["count"], [(i["class"], i["score"], i["touches_edge"]) for i in det["edge_false_alarms"]["items"]][:6])
    print(json.dumps(result["targets"], indent=1))


if __name__ == "__main__":
    main()
