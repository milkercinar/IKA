#!/usr/bin/env python3
"""Generate the RF-DETR COCO folder layout for a built dataset (reproducible processed/ output).

Creates <data root>/<dataset_dir>/processed/rfdetr_coco/{train,valid,test}/ containing
`_annotations.coco.json` (copied from annotated/<split>.json) and relative symlinks to
raw/images, so no image is duplicated. Re-running overwrites only this processed folder.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil

import yaml

SPLIT_DIRS = {"train": "train", "val": "valid", "test": "test"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("definition", type=Path, help="e.g. ai/datasets/dataset_v0.1")
    parser.add_argument("--data-root", default=os.environ.get("IKA_DATA_ROOT", "~/ika_data"))
    args = parser.parse_args()

    config = yaml.safe_load((args.definition / "build_config.yaml").read_text(encoding="utf-8"))
    dataset_dir = Path(args.data_root).expanduser() / config["output"]["dataset_dir"]
    out_root = dataset_dir / "processed" / "rfdetr_coco"
    if out_root.exists():
        shutil.rmtree(out_root)
    for split, folder in SPLIT_DIRS.items():
        target = out_root / folder
        target.mkdir(parents=True)
        coco = json.loads((dataset_dir / "annotated" / f"{split}.json").read_text(encoding="utf-8"))
        for image in coco["images"]:
            link = target / image["file_name"]
            link.symlink_to(Path("..", "..", "..", "raw", "images", image["file_name"]))
            if not link.exists():
                raise SystemExit(f"broken image link {link}")
        (target / "_annotations.coco.json").write_text(json.dumps(coco, separators=(",", ":")), encoding="utf-8")
        print(f"{folder}: {len(coco['images'])} images, {len(coco['annotations'])} annotations")


if __name__ == "__main__":
    main()
