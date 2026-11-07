#!/usr/bin/env python3
"""Fine-tune RF-DETR on a dataset's RF-DETR COCO layout and record the exact run configuration.

Requires the pinned experiment env (ai/eval/requirements-exp-ai-003.lock.txt) via PYTHONUSERBASE
and the layout from ai/datasets/tools/export_rfdetr_layout.py. Checkpoints and logs are written
under <data root>/experiments/<experiment>/<run>/ (outside Git); `run_config.json` there records
arguments, versions and git state.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys

import torch
import yaml


def git_state(repo: Path) -> dict:
    def run(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True).stdout.strip()

    return {"commit": run("rev-parse", "HEAD"), "branch": run("rev-parse", "--abbrev-ref", "HEAD"),
            "dirty": bool(run("status", "--porcelain"))}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dataset", type=Path, required=True, help="dataset definition dir")
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--run", required=True, help="run name, e.g. nano_e10_b4x4")
    parser.add_argument("--variant", default="nano", choices=["nano", "small"])
    parser.add_argument("--epochs", type=int, required=True)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--grad-accum-steps", type=int, default=4)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--lr-encoder", type=float, default=1.5e-4)
    parser.add_argument("--num-workers", type=int, default=2)
    parser.add_argument("--seed", type=int, default=20261021)
    parser.add_argument("--data-root", default=os.environ.get("IKA_DATA_ROOT", "~/ika_data"))
    parser.add_argument("--layout", type=Path, help="prebuilt RF-DETR layout (e.g. export_rfdetr_mix.py output) "
                        "instead of the dataset's processed/rfdetr_coco")
    args = parser.parse_args()

    import rfdetr

    repo = Path(__file__).resolve().parents[2]
    root = Path(args.data_root).expanduser()
    config = yaml.safe_load((args.dataset / "build_config.yaml").read_text(encoding="utf-8"))
    layout = args.layout or root / config["output"]["dataset_dir"] / "processed" / "rfdetr_coco"
    if not (layout / "train" / "_annotations.coco.json").is_file():
        raise SystemExit(f"missing {layout}; run ai/datasets/tools/export_rfdetr_layout.py first")
    output_dir = root / "experiments" / args.experiment / args.run
    output_dir.mkdir(parents=True, exist_ok=True)

    train_kwargs = {
        "dataset_dir": str(layout), "output_dir": str(output_dir), "epochs": args.epochs,
        "batch_size": args.batch_size, "grad_accum_steps": args.grad_accum_steps, "lr": args.lr,
        "lr_encoder": args.lr_encoder, "num_workers": args.num_workers, "seed": args.seed,
    }
    record = {
        "experiment": args.experiment, "run": args.run,
        "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "dataset_version": config["dataset_version"], "variant": args.variant, "train_kwargs": train_kwargs,
        "layout_manifest": json.loads((layout / "mix_manifest.json").read_text()) if (layout / "mix_manifest.json").is_file() else None,
        "versions": {"python": sys.version.split()[0], "torch": torch.__version__,
                     "rfdetr": getattr(rfdetr, "__version__", "1.11.2")},
        "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "git": git_state(repo), "hardware": "none",
    }
    (output_dir / "run_config.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    model_class = {"nano": rfdetr.RFDETRNano, "small": rfdetr.RFDETRSmall}[args.variant]
    model = model_class()
    model.train(**train_kwargs)

    record["finished_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    if torch.cuda.is_available():
        record["peak_vram_mb"] = round(torch.cuda.max_memory_allocated() / 2**20, 1)
    (output_dir / "run_config.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
