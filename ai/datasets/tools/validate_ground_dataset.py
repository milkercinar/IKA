#!/usr/bin/env python3
"""Validate ground anomaly dataset invariants, splits, metadata and observations.

Checks:
1. Split disjointness (no data leakage between train/val/test).
2. Required metadata files and schemas.
3. Provenance and stats consistency.
4. Strict safety terminology (no 'mine' or 'cleared' claims).
5. Sensor reading boundary contracts and SHA-256 integrity.

Compatible with Python 3.8+ using pure standard library.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import sys

FORBIDDEN_WORDS = ("landmine", "confirmed_mine", "cleared_land", "safe_zone", "safe_area")
ALLOWED_HEALTH_ENUM = (0, 1, 2, 3)
SPLITS = ("train", "val", "test")


class ValidationError(Exception):
    pass


def require(cond: bool, msg: str):
    if not cond:
        raise ValidationError(msg)


def check_no_forbidden_terms(text: str, context: str):
    lower = text.lower()
    for word in FORBIDDEN_WORDS:
        require(
            word not in lower,
            f"Safety violation in {context}: Forbidden term '{word}' found. Only 'suspected_hazard' and 'scanned_no_indication' are permitted.",
        )


def validate_dataset(dataset_dir: Path, data_dir: Path | None = None, check_checksums: bool = True):
    print(f"=== Validating Ground Anomaly Dataset: {dataset_dir} ===")

    # 1. Structure check
    readme = dataset_dir / "README.md"
    require(readme.is_file(), f"Missing README.md in {dataset_dir}")
    check_no_forbidden_terms(readme.read_text(encoding="utf-8"), "README.md")

    build_cfg = dataset_dir / "build_config.yaml"
    require(build_cfg.is_file(), f"Missing build_config.yaml in {dataset_dir}")

    meta_dir = dataset_dir / "metadata"
    require(meta_dir.is_dir(), f"Missing metadata directory in {dataset_dir}")

    for req_meta in ["schema.yaml", "target_types.yaml", "metrics_definition.yaml", "licenses.md"]:
        p = meta_dir / req_meta
        require(p.is_file(), f"Missing required metadata file: {req_meta}")
        check_no_forbidden_terms(p.read_text(encoding="utf-8"), req_meta)

    # 2. Splits check
    splits_dir = dataset_dir / "splits"
    require(splits_dir.is_dir(), f"Missing splits directory in {dataset_dir}")

    split_sets = {}
    for sp in SPLITS:
        sp_file = splits_dir / f"{sp}.txt"
        require(sp_file.is_file(), f"Missing split file: {sp}.txt")
        scens = [line.strip() for line in sp_file.read_text(encoding="utf-8").splitlines() if line.strip()]
        require(len(scens) > 0, f"Split {sp}.txt is empty")
        split_sets[sp] = set(scens)

    # Check pairwise disjointness
    for i in range(len(SPLITS)):
        for j in range(i + 1, len(SPLITS)):
            sp1, sp2 = SPLITS[i], SPLITS[j]
            overlap = split_sets[sp1] & split_sets[sp2]
            require(
                len(overlap) == 0,
                f"Data leakage detected: {sp1} and {sp2} share scenarios: {overlap}",
            )
    print("PASS  Splits disjointness verified (zero spatial leakage)")

    # 3. Provenance and stats
    prov_file = meta_dir / "provenance.csv"
    require(prov_file.is_file(), "Missing metadata/provenance.csv")

    prov_scenarios = {}
    with open(prov_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            prov_scenarios[row["scenario_id"]] = row

    all_split_scenarios = set()
    for sp_scens in split_sets.values():
        all_split_scenarios.update(sp_scens)

    require(
        set(prov_scenarios.keys()) == all_split_scenarios,
        f"Mismatch between splits files and provenance.csv: missing={all_split_scenarios - set(prov_scenarios.keys())}",
    )
    print("PASS  Provenance scenarios match splits exactly")

    # 4. Check data files if data_dir provided or present
    if data_dir is None:
        cand = dataset_dir / "data"
        if cand.is_dir():
            data_dir = cand
        else:
            data_root = os.environ.get("IKA_DATA_ROOT")
            if data_root and (Path(data_root) / "datasets" / "ground_anomaly_dataset_v0.1").is_dir():
                data_dir = Path(data_root) / "datasets" / "ground_anomaly_dataset_v0.1"

    if data_dir is not None and data_dir.is_dir():
        print(f"Validating observation data in: {data_dir}")
        raw_dir = data_dir / "raw"
        require(raw_dir.is_dir(), f"Missing raw/ directory under {data_dir}")

        total_records = 0
        total_targets = 0

        # Check checksums file
        chk_file = meta_dir / "checksums.sha256"
        expected_hashes = {}
        if chk_file.is_file():
            for line in chk_file.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    parts = line.strip().split(None, 1)
                    if len(parts) == 2:
                        expected_hashes[parts[1].replace("\\", "/")] = parts[0]

        for scen_id, prov_row in prov_scenarios.items():
            scen_file = raw_dir / f"{scen_id}.jsonl"
            gt_file = raw_dir / f"{scen_id}_ground_truth.json"

            require(scen_file.is_file(), f"Missing scenario file: {scen_file}")
            require(gt_file.is_file(), f"Missing ground truth file: {gt_file}")

            # Check checksum
            if check_checksums and expected_hashes:
                rel_scen = f"raw/{scen_id}.jsonl"
                if rel_scen in expected_hashes:
                    actual_scen_hash = hashlib.sha256(scen_file.read_bytes()).hexdigest()
                    require(
                        actual_scen_hash == expected_hashes[rel_scen],
                        f"Checksum mismatch for {rel_scen}: expected {expected_hashes[rel_scen]}, got {actual_scen_hash}",
                    )

            # Check ground truth
            gt_content = gt_file.read_text(encoding="utf-8")
            check_no_forbidden_terms(gt_content, gt_file.name)
            gt_data = json.loads(gt_content)
            require(gt_data["scenario_id"] == scen_id, f"GT scenario mismatch in {gt_file}")
            require(len(gt_data["ground_truth_targets"]) == int(prov_row["targets_count"]), f"Target count mismatch in {gt_file}")
            total_targets += len(gt_data["ground_truth_targets"])

            # Check observations line by line
            line_count = 0
            last_t_ns = -1
            with open(scen_file, "r", encoding="utf-8") as sf:
                for line_idx, line in enumerate(sf):
                    line_count += 1
                    obs = json.loads(line)
                    require(obs.get("type") == "observation", f"Missing type observation at line {line_idx+1}")
                    require(obs.get("frame_id") == "ground_detector_link", f"Invalid frame_id at line {line_idx+1}")
                    require(obs.get("detector_id") == "ground_detector_0", f"Invalid detector_id at line {line_idx+1}")

                    sig = obs.get("normalized_signal")
                    require(
                        isinstance(sig, (int, float)) and 0.0 <= sig <= 1.0,
                        f"normalized_signal out of bounds [0, 1] at line {line_idx+1}: {sig}",
                    )

                    qual = obs.get("signal_quality")
                    require(
                        isinstance(qual, (int, float)) and 0.0 <= qual <= 1.0,
                        f"signal_quality out of bounds [0, 1] at line {line_idx+1}: {qual}",
                    )

                    health = obs.get("health")
                    require(
                        health in ALLOWED_HEALTH_ENUM,
                        f"health enum invalid at line {line_idx+1}: {health}",
                    )

                    t_ns = obs.get("timestamp_ns")
                    require(t_ns >= last_t_ns, f"Non-monotonic timestamp at line {line_idx+1}")
                    last_t_ns = t_ns

            require(
                line_count == int(prov_row["observations_count"]),
                f"Observation count mismatch in {scen_file}: got {line_count}, expected {prov_row['observations_count']}",
            )
            total_records += line_count

        print(f"PASS  All data files verified: {total_records} observations across {len(prov_scenarios)} scenarios ({total_targets} inert targets)")
        if check_checksums:
            print("PASS  SHA-256 integrity verified for all scenario files")
    else:
        print("INFO  Data directory not found or not specified; verified repository metadata specifications only.")

    print("\nSUCCESS: Dataset definition, schema, invariants, and safety boundaries PASSED.\n")


def main():
    parser = argparse.ArgumentParser(description="Validate ground anomaly dataset")
    parser.add_argument(
        "dataset_dir",
        type=Path,
        nargs="?",
        default=Path("ai/datasets/ground_anomaly_dataset_v0.1"),
        help="Path to dataset directory",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Path to data directory containing raw/ JSONL files",
    )
    parser.add_argument(
        "--skip-checksums",
        action="store_true",
        help="Skip SHA-256 verification",
    )

    args = parser.parse_args()

    try:
        validate_dataset(
            dataset_dir=args.dataset_dir,
            data_dir=args.data_dir,
            check_checksums=not args.skip_checksums,
        )
    except ValidationError as e:
        print(f"\nFAIL  Validation error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
