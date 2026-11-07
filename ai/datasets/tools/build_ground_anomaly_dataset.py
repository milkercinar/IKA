#!/usr/bin/env python3
"""Build synthetic reproducible ground anomaly dataset for offline evaluation.

Produces JSONL scenario sequences containing GroundDetectorReading time series
along with test-only ground truth inert target positions.

All generation parameters come from the dataset's build_config.yaml and
metadata/target_types.yaml; the detector mount origin comes from the single
sandbox source config/simulation/sandbox_dimensions.yaml. Fault semantics match
the Rover Core R3 synthetic detector (dropout = reading not emitted, false spike
adds an amplitude, degraded keeps the signal with reduced quality).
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

import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
SANDBOX_FILE = REPO_ROOT / "config" / "simulation" / "sandbox_dimensions.yaml"


class GroundAnomalyDatasetBuilder:
    def __init__(self, dataset_dir: Path, output_data_dir: Path, seed: int | None = None):
        self.dataset_dir = dataset_dir
        self.output_data_dir = output_data_dir
        self.config = yaml.safe_load((dataset_dir / "build_config.yaml").read_text(encoding="utf-8"))
        self.seed = self.config["master_seed"] if seed is None else seed
        self.rng = random.Random(self.seed)

        catalog = yaml.safe_load((dataset_dir / "metadata" / "target_types.yaml").read_text(encoding="utf-8"))
        self.target_catalog = [
            {"id": item["id"], "typical_peak": item["typical_peak"], "typical_sigma_m": item["typical_sigma_m"]}
            for item in catalog["target_types"]
        ]
        sandbox = yaml.safe_load(SANDBOX_FILE.read_text(encoding="utf-8"))
        self.mount_xyz = [float(v) for v in sandbox["sensor_mounts"]["ground_detector_link"]["xyz"]]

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

            depth = round(self.rng.uniform(0.04, 0.18), 3)
            targets.append({
                "target_id": f"inert_target_{idx+1:02d}",
                "target_type": ttype["id"],
                "position_map": {
                    "x_m": round(tx, 3),
                    "y_m": round(ty, 3),
                    "z_m": -depth,
                },
                "sigma_m": round(sigma, 3),
                "peak_amplitude": round(peak, 3),
                "depth_m": depth,
            })

        return targets

    def build_all(self) -> dict:
        self.output_data_dir.mkdir(parents=True, exist_ok=True)
        raw_dir = self.output_data_dir / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)

        cfg = self.config
        hw = cfg["hardware_interface"]
        sim = cfg["sensor_simulation_defaults"]
        splits_info = {
            split: [f"{rules['scenario_prefix']}{i:02d}" for i in range(1, rules["count"] + 1)]
            for split, rules in cfg["splits"].items()
        }

        stats = {
            "dataset_version": cfg["dataset_version"],
            "seed": self.seed,
            # Fixed definition date instead of wall-clock time so rebuilds are byte-identical.
            "created_utc": cfg["created_date"],
            "splits": {},
            "total_scenarios": 0,
            "total_observations": 0,
            "total_targets": 0,
        }

        provenance_rows = []
        checksum_entries = []

        mount_x, mount_y, mount_z = self.mount_xyz  # ground_detector_link in base_link (sandbox)
        base_epoch_ns = 1793500000000000000  # arbitrary fixed start epoch for repeatability

        for split, scenario_ids in splits_info.items():
            split_obs = 0
            split_targets = 0

            rules = cfg["splits"][split]
            faults = rules.get("fault_probabilities", {})
            for scen_id in scenario_ids:
                w = float(rules["area_bounds_m"]["width"])
                l = float(rules["area_bounds_m"]["length"])
                num_targets = self.rng.randint(*rules["targets_per_scenario_range"])
                speed = self.rng.uniform(*rules["speed_range_mps"])
                noise = self.rng.uniform(*rules["noise_range"])
                allow_fault = bool(rules["allow_fault_injection"])

                targets = self.generate_targets(w, l, num_targets)
                trajectory = self.generate_scenario_trajectory(
                    width_m=w,
                    length_m=l,
                    transect_spacing_m=float(rules["transect_spacing_m"]),
                    speed_mps=speed,
                    rate_hz=float(hw["rate_hz"]),
                )
                written = 0

                scen_file = raw_dir / f"{scen_id}.jsonl"

                with open(scen_file, "w", encoding="utf-8", newline="\n") as f:
                    for idx, pt in enumerate(trajectory):
                        # R3 dropout semantics: the reading is simply not emitted.
                        if allow_fault and self.rng.random() < faults.get("dropout_prob", 0.0):
                            continue
                        t_ns = base_epoch_ns + int(pt["t"] * 1e9)
                        t_iso = datetime.datetime.fromtimestamp(
                            t_ns / 1e9, tz=datetime.timezone.utc
                        ).isoformat()

                        # Sensor position in map
                        det_x = pt["x"] + mount_x * math.cos(pt["yaw"]) - mount_y * math.sin(pt["yaw"])
                        det_y = pt["y"] + mount_x * math.sin(pt["yaw"]) + mount_y * math.cos(pt["yaw"])
                        det_z = mount_z  # flat-terrain assumption: base_link at z=0 in map

                        # Signal model: sum of Gaussians + noise
                        signal_sum = 0.0
                        for tgt in targets:
                            tx = tgt["position_map"]["x_m"]
                            ty = tgt["position_map"]["y_m"]
                            dist_sq = (det_x - tx) ** 2 + (det_y - ty) ** 2
                            sig = tgt["sigma_m"]
                            signal_sum += tgt["peak_amplitude"] * math.exp(-dist_sq / (2.0 * sig * sig))

                        signal = signal_sum + self.rng.gauss(0.0, noise)
                        health = 1  # HEALTH_OK
                        quality = float(sim["nominal_quality"])
                        # Fault injection (R3 semantics), test split only
                        if allow_fault:
                            if self.rng.random() < faults.get("false_spike_prob", 0.0):
                                signal += float(sim["false_spike_amplitude"])
                            if self.rng.random() < faults.get("degraded_prob", 0.0):
                                health = 2  # HEALTH_DEGRADED
                                quality = float(sim["degraded_quality"])
                        norm_signal = max(0.0, min(1.0, signal))

                        record = {
                            "type": "observation",
                            "scenario_id": scen_id,
                            "split": split,
                            "index": idx,
                            "timestamp_ns": t_ns,
                            "timestamp_iso": t_iso,
                            "detector_id": hw["detector_id"],
                            "frame_id": hw["frame_id"],
                            "normalized_signal": round(norm_signal, 4),
                            "signal_quality": round(quality, 4),
                            "health": health,
                            "source_mode": hw["source_mode"],
                            "normalization_version": hw["normalization_version"],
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
                        written += 1

                # Compute exact SHA-256 from written file bytes
                file_hash = hashlib.sha256(scen_file.read_bytes()).hexdigest()

                # Write separate test ground truth metadata file
                gt_file = raw_dir / f"{scen_id}_ground_truth.json"
                gt_data = {
                    "scenario_id": scen_id,
                    "split": split,
                    "survey_area_m2": round(w * l, 1),
                    "observation_count": written,
                    "trajectory_samples": len(trajectory),
                    "ground_truth_targets": targets,
                }
                gt_bytes = json.dumps(gt_data, indent=2).encode("utf-8")
                with open(gt_file, "wb") as gtf:
                    gtf.write(gt_bytes)
                checksum_entries.append((f"raw/{scen_id}.jsonl", file_hash))
                gt_hash = hashlib.sha256(gt_bytes).hexdigest()
                checksum_entries.append((f"raw/{scen_id}_ground_truth.json", gt_hash))

                split_obs += written
                split_targets += len(targets)

                provenance_rows.append({
                    "scenario_id": scen_id,
                    "split": split,
                    "width_m": w,
                    "length_m": l,
                    "area_m2": w * l,
                    "targets_count": len(targets),
                    "observations_count": written,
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
                lineterminator="\n",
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
    parser.add_argument("--seed", type=int, default=None, help="Override build_config.yaml master_seed (testing only)")

    args = parser.parse_args()

    out_dir = args.output_data_dir
    if out_dir is None:
        data_root = os.environ.get("IKA_DATA_ROOT")
        if data_root:
            out_dir = Path(data_root) / "datasets" / "ground_anomaly_dataset_v0.1"
        else:
            out_dir = args.dataset_dir / "data"

    print("Building ground_anomaly_dataset_v0.1 from build_config.yaml...")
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
