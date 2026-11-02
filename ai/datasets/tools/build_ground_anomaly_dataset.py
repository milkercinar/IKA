#!/usr/bin/env python3
"""Build synthetic reproducible ground anomaly dataset for offline evaluation.

Produces JSONL scenario sequences containing GroundDetectorReading time series
along with test-only ground truth inert target positions.
Compatible with Python 3.8+ using pure standard library.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import random
import sys


def parse_simple_yaml(text: str) -> dict:
    """Minimal YAML parser for basic key-value, lists and nested dicts."""
    result = {}
    stack = [(result, -1)]
    lines = text.splitlines()

    for raw_line in lines:
        line = raw_line.rstrip()
        if not line or line.strip().startswith("#"):
            continue

        indent = len(line) - len(line.lstrip())
        stripped = line.strip()

        while len(stack) > 1 and indent <= stack[-1][1]:
            stack.pop()

        current_dict = stack[-1][0]

        if stripped.startswith("- "):
            item = stripped[2:].strip()
            # If list of simple values or inline dict
            if ":" in item and not item.startswith("{"):
                k, v = item.split(":", 1)
                k = k.strip()
                v = parse_val(v.strip())
                new_dict = {k: v}
                if not isinstance(current_dict, list):
                    # convert or find container
                    pass
            continue

        if ":" in stripped:
            k, v = stripped.split(":", 1)
            k = k.strip()
            v = v.strip()
            if not v:
                new_child = {}
                current_dict[k] = new_child
                stack.append((new_child, indent))
            else:
                current_dict[k] = parse_val(v)

    return result


def parse_val(val: str):
    if val.startswith('"') and val.endswith('"'):
        return val[1:-1]
    if val.startswith("'") and val.endswith("'"):
        return val[1:-1]
    if val.lower() == "true":
        return True
    if val.lower() == "false":
        return False
    if val.startswith("[") and val.endswith("]"):
        items = val[1:-1].split(",")
        return [parse_val(x.strip()) for x in items if x.strip()]
    if val.startswith("{") and val.endswith("}"):
        items = val[1:-1].split(",")
        d = {}
        for x in items:
            if ":" in x:
                sk, sv = x.split(":", 1)
                d[sk.strip()] = parse_val(sv.strip())
        return d
    try:
        if "." in val or "e" in val.lower():
            return float(val)
        return int(val)
    except ValueError:
        return val


class GroundAnomalyDatasetBuilder:
    def __init__(self, dataset_dir: Path, output_data_dir: Path, seed: int = 20261102):
        self.dataset_dir = dataset_dir
        self.output_data_dir = output_data_dir
        self.seed = seed
        self.rng = random.Random(seed)

        self.target_catalog = [
            {"id": "inert_metallic_cylinder", "typical_peak": 0.85, "typical_sigma_m": 0.25},
            {"id": "inert_metallic_sphere", "typical_peak": 0.75, "typical_sigma_m": 0.20},
            {"id": "inert_subsurface_void", "typical_peak": 0.60, "typical_sigma_m": 0.30},
            {"id": "shallow_anomaly", "typical_peak": 0.90, "typical_sigma_m": 0.18},
            {"id": "deep_weak_anomaly", "typical_peak": 0.55, "typical_sigma_m": 0.35},
            {"id": "background_mineralized_pocket", "typical_peak": 0.40, "typical_sigma_m": 0.40},
        ]

    def generate_scenario_trajectory(
        self,
        width_m: float,
        length_m: float,
        transect_spacing_m: float,
        speed_mps: float,
        rate_hz: float,
    ) -> list[dict]:
        """Generate a realistic lawnmower lawn-coverage trajectory in map frame."""
        points = []
        x_min, x_max = 0.0, width_m
        y_min, y_max = 0.0, length_m

        current_y = y_min + 0.5 * transect_spacing_m
        direction = 1  # 1: moving right (increasing x), -1: moving left

        current_x = x_min
        current_yaw = 0.0

        t = 0.0
        dt = 1.0 / rate_hz

        while current_y <= y_max:
            # Linear transect
            target_x = x_max if direction == 1 else x_min
            target_yaw = 0.0 if direction == 1 else math.pi

            dist_x = abs(target_x - current_x)
            steps = max(1, int(dist_x / (speed_mps * dt)))

            step_dx = (target_x - current_x) / steps

            for _ in range(steps):
                points.append({
                    "t": t,
                    "x": current_x,
                    "y": current_y,
                    "yaw": target_yaw,
                })
                current_x += step_dx
                t += dt

            # Turn to next transect
            next_y = current_y + transect_spacing_m
            if next_y > y_max:
                break

            turn_steps = max(1, int(transect_spacing_m / (speed_mps * dt)))
            step_dy = (next_y - current_y) / turn_steps
            turn_yaw = math.pi / 2.0

            for _ in range(turn_steps):
                points.append({
                    "t": t,
                    "x": current_x,
                    "y": current_y,
                    "yaw": turn_yaw,
                })
                current_y += step_dy
                t += dt

            direction *= -1

        return points

    def generate_targets(
        self,
        width_m: float,
        length_m: float,
        num_targets: int,
    ) -> list[dict]:
        targets = []
        margin = 1.0

        for idx in range(num_targets):
            ttype = self.rng.choice(self.target_catalog)
            tx = self.rng.uniform(margin, max(margin + 0.1, width_m - margin))
            ty = self.rng.uniform(margin, max(margin + 0.1, length_m - margin))
            sigma = ttype["typical_sigma_m"] * self.rng.uniform(0.9, 1.1)
            peak = ttype["typical_peak"] * self.rng.uniform(0.85, 1.05)
            peak = min(1.0, max(0.2, peak))

            targets.append({
                "target_id": f"inert_target_{idx+1:02d}",
                "target_type": ttype["id"],
                "position_map": {
                    "x_m": round(tx, 3),
                    "y_m": round(ty, 3),
                    "z_m": round(-self.rng.uniform(0.04, 0.18), 3),
                },
                "sigma_m": round(sigma, 3),
                "peak_amplitude": round(peak, 3),
                "depth_m": round(self.rng.uniform(0.04, 0.18), 3),
            })

        return targets

    def build_all(self) -> dict:
        self.output_data_dir.mkdir(parents=True, exist_ok=True)
        raw_dir = self.output_data_dir / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)

        splits_info = {
            "train": [f"scen_train_{i:02d}" for i in range(1, 13)],
            "val": [f"scen_val_{i:02d}" for i in range(1, 5)],
            "test": [f"scen_test_{i:02d}" for i in range(1, 7)],
        }

        stats = {
            "dataset_version": "ground_anomaly_dataset_v0.1",
            "seed": self.seed,
            "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "splits": {},
            "total_scenarios": 0,
            "total_observations": 0,
            "total_targets": 0,
        }

        provenance_rows = []
        checksum_entries = []

        mount_offset_x = 0.40  # ground_detector_link x offset in base_link
        base_epoch_ns = 1793500000000000000  # arbitrary fixed start epoch for repeatability

        for split, scenario_ids in splits_info.items():
            split_obs = 0
            split_targets = 0

            for scen_id in scenario_ids:
                if split == "train":
                    w, l = 10.0, 10.0
                    num_targets = self.rng.randint(2, 4)
                    speed = self.rng.uniform(0.25, 0.35)
                    noise = self.rng.uniform(0.02, 0.035)
                    allow_fault = False
                elif split == "val":
                    w, l = 12.0, 12.0
                    num_targets = self.rng.randint(3, 5)
                    speed = self.rng.uniform(0.25, 0.30)
                    noise = self.rng.uniform(0.03, 0.04)
                    allow_fault = False
                else:  # test
                    w, l = 15.0, 15.0
                    num_targets = self.rng.randint(3, 7)
                    speed = self.rng.uniform(0.20, 0.35)
                    noise = self.rng.uniform(0.02, 0.05)
                    allow_fault = True

                targets = self.generate_targets(w, l, num_targets)
                trajectory = self.generate_scenario_trajectory(
                    width_m=w,
                    length_m=l,
                    transect_spacing_m=0.50,
                    speed_mps=speed,
                    rate_hz=10.0,
                )

                scen_file = raw_dir / f"{scen_id}.jsonl"

                with open(scen_file, "w", encoding="utf-8", newline="\n") as f:
                    for idx, pt in enumerate(trajectory):
                        t_ns = base_epoch_ns + int(pt["t"] * 1e9)
                        t_iso = datetime.datetime.fromtimestamp(
                            t_ns / 1e9, tz=datetime.timezone.utc
                        ).isoformat()

                        # Sensor position in map
                        det_x = pt["x"] + mount_offset_x * math.cos(pt["yaw"])
                        det_y = pt["y"] + mount_offset_x * math.sin(pt["yaw"])
                        det_z = -0.05

                        # Signal model: sum of Gaussians + noise
                        signal_sum = 0.0
                        for tgt in targets:
                            tx = tgt["position_map"]["x_m"]
                            ty = tgt["position_map"]["y_m"]
                            dist_sq = (det_x - tx) ** 2 + (det_y - ty) ** 2
                            sig = tgt["sigma_m"]
                            signal_sum += tgt["peak_amplitude"] * math.exp(-dist_sq / (2.0 * sig * sig))

                        sample_noise = self.rng.gauss(0.0, noise)
                        norm_signal = max(0.0, min(1.0, signal_sum + sample_noise))
                        quality = max(0.5, min(1.0, 0.95 - sample_noise * 0.5))
                        health = 1  # HEALTH_OK

                        # Fault injection for test split
                        if allow_fault:
                            r_fault = self.rng.random()
                            if r_fault < 0.01:
                                health = 3  # HEALTH_FAULT
                                norm_signal = 0.0
                                quality = 0.0
                            elif r_fault < 0.025:
                                health = 2  # HEALTH_DEGRADED
                                quality = 0.35
                            elif r_fault < 0.03:
                                # false spike
                                norm_signal = min(1.0, norm_signal + 0.75)

                        record = {
                            "type": "observation",
                            "scenario_id": scen_id,
                            "split": split,
                            "index": idx,
                            "timestamp_ns": t_ns,
                            "timestamp_iso": t_iso,
                            "detector_id": "ground_detector_0",
                            "frame_id": "ground_detector_link",
                            "normalized_signal": round(norm_signal, 4),
                            "signal_quality": round(quality, 4),
                            "health": health,
                            "source_mode": "fake",
                            "normalization_version": "sim_synthetic_v0.1",
                            "rover_pose_map": {
                                "x_m": round(pt["x"], 3),
                                "y_m": round(pt["y"], 3),
                                "yaw_rad": round(pt["yaw"], 4),
                            },
                            "detector_pose_map": {
                                "x_m": round(det_x, 3),
                                "y_m": round(det_y, 3),
                                "z_m": round(det_z, 3),
                            },
                        }

                        line_str = json.dumps(record, separators=(",", ":")) + "\n"
                        f.write(line_str)

                # Compute exact SHA-256 from written file bytes
                file_hash = hashlib.sha256(scen_file.read_bytes()).hexdigest()

                # Write separate test ground truth metadata file
                gt_file = raw_dir / f"{scen_id}_ground_truth.json"
                gt_data = {
                    "scenario_id": scen_id,
                    "split": split,
                    "survey_area_m2": round(w * l, 1),
                    "observation_count": len(trajectory),
                    "ground_truth_targets": targets,
                }
                gt_bytes = json.dumps(gt_data, indent=2).encode("utf-8")
                with open(gt_file, "wb") as gtf:
                    gtf.write(gt_bytes)
                checksum_entries.append((f"raw/{scen_id}.jsonl", file_hash))
                gt_hash = hashlib.sha256(gt_bytes).hexdigest()
                checksum_entries.append((f"raw/{scen_id}_ground_truth.json", gt_hash))

                split_obs += len(trajectory)
                split_targets += len(targets)

                provenance_rows.append({
                    "scenario_id": scen_id,
                    "split": split,
                    "width_m": w,
                    "length_m": l,
                    "area_m2": w * l,
                    "targets_count": len(targets),
                    "observations_count": len(trajectory),
                    "duration_s": round(trajectory[-1]["t"], 1),
                    "sha256": file_hash,
                })

            stats["splits"][split] = {
                "scenarios": len(scenario_ids),
                "observations": split_obs,
                "targets": split_targets,
            }
            stats["total_scenarios"] += len(scenario_ids)
            stats["total_observations"] += split_obs
            stats["total_targets"] += split_targets

        # Write metadata/provenance.csv
        prov_file = self.dataset_dir / "metadata" / "provenance.csv"
        with open(prov_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "scenario_id",
                    "split",
                    "width_m",
                    "length_m",
                    "area_m2",
                    "targets_count",
                    "observations_count",
                    "duration_s",
                    "sha256",
                ],
            )
            writer.writeheader()
            writer.writerows(provenance_rows)

        # Write metadata/stats.yaml
        stats_file = self.dataset_dir / "metadata" / "stats.yaml"
        with open(stats_file, "w", encoding="utf-8") as f:
            f.write(f'schema_version: "1.0"\n')
            f.write(f'dataset_version: "{stats["dataset_version"]}"\n')
            f.write(f'seed: {stats["seed"]}\n')
            f.write(f'created_utc: "{stats["created_utc"]}"\n')
            f.write(f'total_scenarios: {stats["total_scenarios"]}\n')
            f.write(f'total_observations: {stats["total_observations"]}\n')
            f.write(f'total_targets: {stats["total_targets"]}\n')
            f.write("splits:\n")
            for sp_name, sp_data in stats["splits"].items():
                f.write(f"  {sp_name}:\n")
                f.write(f"    scenarios: {sp_data['scenarios']}\n")
                f.write(f"    observations: {sp_data['observations']}\n")
                f.write(f"    targets: {sp_data['targets']}\n")

        # Write metadata/checksums.sha256
        chk_file = self.dataset_dir / "metadata" / "checksums.sha256"
        with open(chk_file, "w", encoding="utf-8") as f:
            for rel_path, digest in sorted(checksum_entries):
                f.write(f"{digest}  {rel_path}\n")

        return stats


def main():
    parser = argparse.ArgumentParser(description="Build ground anomaly dataset v0.1")
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=Path("ai/datasets/ground_anomaly_dataset_v0.1"),
        help="Path to dataset metadata directory",
    )
    parser.add_argument(
        "--output-data-dir",
        type=Path,
        default=None,
        help="Path to write raw jsonl files (defaults to ${IKA_DATA_ROOT}/datasets/ground_anomaly_dataset_v0.1 or dataset-dir/data)",
    )
    parser.add_argument("--seed", type=int, default=20261102, help="Seed for reproducibility")

    args = parser.parse_args()

    out_dir = args.output_data_dir
    if out_dir is None:
        data_root = os.environ.get("IKA_DATA_ROOT")
        if data_root:
            out_dir = Path(data_root) / "datasets" / "ground_anomaly_dataset_v0.1"
        else:
            out_dir = args.dataset_dir / "data"

    print(f"Building ground_anomaly_dataset_v0.1 with seed {args.seed}...")
    print(f"Dataset dir: {args.dataset_dir}")
    print(f"Output data dir: {out_dir}")

    builder = GroundAnomalyDatasetBuilder(args.dataset_dir, out_dir, seed=args.seed)
    stats = builder.build_all()

    print("\nDataset Generation Completed Successfully:")
    print(f"  Total Scenarios:    {stats['total_scenarios']}")
    print(f"  Total Observations: {stats['total_observations']}")
    print(f"  Total Targets:      {stats['total_targets']}")
    for sp, d in stats["splits"].items():
        print(f"    {sp:5s}: {d['scenarios']} scenarios, {d['observations']} observations, {d['targets']} targets")


if __name__ == "__main__":
    main()
