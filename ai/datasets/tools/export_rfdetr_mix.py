#!/usr/bin/env python3
"""Build an RF-DETR COCO folder layout that mixes splits of several versioned datasets.

The mix spec (YAML) lists, per RF-DETR folder (train/valid/test), which dataset splits go in
and how many images of each (all, or a seeded subset). Images are relative symlinks into each
dataset's raw/images; image and annotation ids are renumbered; category ids must agree across
the datasets. The output is a training input, not a new dataset version: its exact composition
is written to <out>/mix_manifest.json and recorded with the experiment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import shutil

import yaml


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path, help="e.g. ai/experiments/EXP_AI_008/mix.yaml")
    parser.add_argument("--data-root", default=os.environ.get("IKA_DATA_ROOT", "~/ika_data"))
    args = parser.parse_args()

    root = Path(args.data_root).expanduser()
    spec = yaml.safe_load(args.spec.read_text(encoding="utf-8"))
    out_root = root / spec["output_dir"]
    if out_root.exists():
        shutil.rmtree(out_root)
    manifest = {"spec": str(args.spec), "seed": spec["seed"], "folders": {}}
    categories = None
    for folder, parts in spec["folders"].items():
        target = out_root / folder
        target.mkdir(parents=True)
        merged = {"images": [], "annotations": [], "categories": None, "info": {"mix": spec["name"]}}
        entries = []
        for part in parts:
            config = yaml.safe_load((Path(part["definition"]) / "build_config.yaml").read_text(encoding="utf-8"))
            dataset_dir = root / config["output"]["dataset_dir"]
            annotation_file = dataset_dir / "annotated" / f"{part['split']}.json"
            coco = json.loads(annotation_file.read_text(encoding="utf-8"))
            cats = [(c["id"], c["name"]) for c in coco["categories"]]
            if categories is None:
                categories = cats
            if cats != categories:
                raise SystemExit(f"category mismatch in {part['definition']} {part['split']}")
            images = sorted(coco["images"], key=lambda i: i["id"])
            if part.get("take", "all") != "all":
                images = sorted(random.Random(f"{spec['seed']}/{folder}/{part['definition']}/{part['split']}")
                                .sample(images, int(part["take"])), key=lambda i: i["id"])
            by_image = {}
            for annotation in coco["annotations"]:
                by_image.setdefault(annotation["image_id"], []).append(annotation)
            for image in images:
                new_id = len(merged["images"]) + 1
                link = target / image["file_name"]
                if link.exists() or link.is_symlink():
                    raise SystemExit(f"file name collision {image['file_name']}")
                link.symlink_to(os.path.relpath(dataset_dir / "raw" / "images" / image["file_name"], target))
                if not link.exists():
                    raise SystemExit(f"broken image link {link}")
                merged["images"].append({**image, "id": new_id})
                for annotation in by_image.get(image["id"], []):
                    merged["annotations"].append({**annotation, "id": len(merged["annotations"]) + 1, "image_id": new_id})
            entries.append({"dataset": config["dataset_version"], "split": part["split"], "images": len(images),
                            "annotation_sha256": hashlib.sha256(annotation_file.read_bytes()).hexdigest()})
        merged["categories"] = coco["categories"]
        text = json.dumps(merged, separators=(",", ":"))
        (target / "_annotations.coco.json").write_text(text, encoding="utf-8")
        manifest["folders"][folder] = {"parts": entries, "images": len(merged["images"]),
                                       "annotations": len(merged["annotations"]),
                                       "annotations_sha256": hashlib.sha256(text.encode()).hexdigest()}
        print(f"{folder}: {len(merged['images'])} images, {len(merged['annotations'])} annotations")
    (out_root / "mix_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
