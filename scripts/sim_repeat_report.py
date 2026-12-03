#!/usr/bin/env python3
"""Summarise repeated Gazebo acceptance runs (MVP R18.1, scripts/run_sim_repeats.sh).

Usage: python3 scripts/sim_repeat_report.py <repeat dir> [--csv out.csv]

Per test: runs, passed, pass rate and, for each metric the test prints (EXP_* lines), mean, p95 and
worst over the runs. A metric missing in a run (the test stopped before printing it) is counted in
`n` of that metric only. Simulation evidence only: no detector-performance, safety or clearance claim.
"""

import argparse
import csv
import math
import re
from pathlib import Path

NUM = r"([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)"

# (metric, regex, how to combine several matches in one log, worse is higher?)
METRICS = {
    "test_sim_terrain_mountain": [
        ("summit_goal_m", rf"a_summit: status \d+.*?{NUM} m from the goal", "last", True),
        ("back_goal_m", rf"b_back: status \d+.*?{NUM} m from the goal", "last", True),
        ("max_map_err_m", rf"map->base err {NUM} m", "max", True),
    ],
    "test_sim_terrain_slopes": [
        ("a15_goal_m", rf"a_15deg_top: status \d+.*?{NUM} m from the goal", "last", True),
        ("back_start_m", rf"EXP_TERRAIN_003 b_back: status \d+.*?{NUM} m from the start", "last", True),
        ("c25_highest_z_m", rf"c_25deg_top: .*?highest base z on that ramp {NUM} m", "last", True),
    ],
    "test_sim_terrain_negative": [
        ("max_loc_err_m", rf"localization error vs truth .*?= {NUM} m", "max", True),
        ("min_pit_dist_m", rf"'plateau_pit': {NUM}\}}?", "last", False),
        ("min_trench_dist_m", rf"'plateau_trench': {NUM}\}}", "last", False),
        ("falls", r"falls \[[^\]]*\] \((\d+)\)", "last", True),
    ],
    "test_sim_survey_lidar": [
        ("err_after_return_m", rf"30 s after the LiDAR returned \({NUM}", "last", True),
        ("err_end_m", rf"map pose error at the end \({NUM}", "last", True),
        ("survey_wall_s", rf"EXP_SURVEY_006: {NUM} s wall", "last", True),
    ],
    "test_sim_mapping": [
        ("position_err_m", rf"position_error={NUM} m", "max", True),
        ("recall", rf"recall={NUM}", "last", False),
        ("precision", rf" precision={NUM}", "last", False),
    ],
    "test_sim_terrain_plain": [
        ("max_corner_err_m", rf"EXP_ROBUST_002 corner_\d+: .*?map->base err {NUM} m", "max", True),
        ("end_err_m", rf"EXP_ROBUST_002 corner_3: .*?map->base err {NUM} m", "last", True),
        ("max_glim_odom_err_m", rf"GLIM odometry err {NUM} m", "max", True),
        ("min_observability", rf"observability min {NUM}", "min", False),
    ],
    "test_sim_survey": [
        ("areas_completed", r"EXP_SURVEY_001: status \d+ phase (completed)", "count", False),
        ("areas_reported", r"EXP_SURVEY_001: status \d+ phase (\w+)", "count", False),
    ],
}


def lane_metrics(tag, patches):
    """R18 lane tests (lane_course.py)."""
    out = [("lane_end_goal_m", rf"{tag} a_lane_end: status \d+.*?{NUM} m from the goal", "last", True),
           ("back_goal_m", rf"{tag} b_back: status \d+.*?{NUM} m from the goal", "last", True)]
    out += [(f"{p}_lethal_share", rf"{tag} lethal share: .*?{p} {NUM} of", "last", True) for p in patches]
    return out + [("max_map_err_m", rf"{tag}: max map pose error {NUM} m", "last", True),
                  ("max_tilt_deg", rf"{tag}: .*?max \|roll\|/\|pitch\| {NUM} deg", "last", True)]


METRICS["test_sim_terrain_rough"] = lane_metrics("EXP_ROBUST_003", ("micro_relief", "gravel"))
METRICS["test_sim_terrain_grass"] = lane_metrics("EXP_ROBUST_004", ("grass",))
METRICS["test_sim_terrain_slippery"] = lane_metrics("EXP_ROBUST_005", ("slippery",))


def extract(text, regex, how):
    found = re.findall(regex, text)
    if not found:
        return None
    if how == "count":
        return float(len(found))
    values = [float(v) for v in found]
    if how == "max":
        return max(values)
    if how == "min":
        return min(values)
    return values[-1]


def p95(values):
    s = sorted(values)
    if len(s) == 1:
        return s[0]
    k = (len(s) - 1) * 0.95
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repeat_dir", type=Path)
    ap.add_argument("--csv", type=Path)
    args = ap.parse_args()
    runs = {}
    tsv = args.repeat_dir / "runs.tsv"
    for row in tsv.read_text().splitlines() if tsv.exists() else []:
        test, i, result, wall, _ = (row.split("\t") + [""] * 5)[:5]
        runs.setdefault(test, []).append((int(i), result, float(wall or 0)))
    rows = []
    print(f"# Repeats: {args.repeat_dir}\n")
    for test, entries in runs.items():
        passed = sum(1 for _, r, _ in entries if r == "PASSED")
        walls = [w for _, _, w in entries]
        print(f"## {test}: {passed}/{len(entries)} PASSED ({100.0 * passed / len(entries):.0f} %), "
              f"wall mean {sum(walls) / len(walls):.0f} s")
        fails = [f"#{i} {r}" for i, r, _ in entries if r != "PASSED"]
        if fails:
            print(f"- not passed: {', '.join(fails)}")
        print("\n| metric | n | mean | p95 | worst | per run |\n|---|---|---|---|---|---|")
        for name, regex, how, higher_worse in METRICS.get(test, []):
            per = []
            for i, _, _ in entries:
                log = args.repeat_dir / test / f"{i}.log"
                v = extract(log.read_text(errors="replace"), regex, how) if log.exists() else None
                per.append(v)
            vals = [v for v in per if v is not None]
            if not vals:
                print(f"| {name} | 0 | — | — | — | — |")
                continue
            worst = max(vals) if higher_worse else min(vals)
            q = p95(vals) if higher_worse else -p95([-v for v in vals])
            print(f"| {name} | {len(vals)} | {sum(vals) / len(vals):.3f} | {q:.3f} | {worst:.3f} | "
                  + " ".join("—" if v is None else f"{v:.3g}" for v in per) + " |")
            rows.append([test, name, len(vals), sum(vals) / len(vals), q, worst])
        print()
    if args.csv:
        with args.csv.open("w", newline="") as f:
            csv.writer(f).writerows([["test", "metric", "n", "mean", "p95", "worst"]] + rows)


if __name__ == "__main__":
    main()
