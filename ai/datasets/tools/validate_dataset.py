#!/usr/bin/env python3
"""Validate a versioned dataset definition and, optionally, its external data.

Repository-only checks (always): classes, split disjointness, provenance/split
agreement, license policy and stats consistency.
With --data-root: annotated COCO JSON matches splits/classes, boxes lie inside
images, per-image counts match provenance, and checksums.sha256 verifies
(annotated JSON always; images only with --check-images).
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import os
from pathlib import Path
import sys

import yaml

SPLITS = ("train", "val", "test")
BOX_TOLERANCE_PX = 1.0


class ValidationError(Exception):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_definition(definition: Path) -> tuple[dict, list[dict], dict[str, list[str]]]:
    config = yaml.safe_load((definition / "build_config.yaml").read_text(encoding="utf-8"))
    classes_doc = yaml.safe_load((definition / config["classes_file"]).read_text(encoding="utf-8"))
    require(classes_doc["dataset_version"] == config["dataset_version"], "classes/config version drift")
    require(definition.name == config["dataset_version"], "directory name must equal dataset_version")
    classes = classes_doc["classes"]
    ids = [item["id"] for item in classes]
    names = [item["class_id"] for item in classes]
    require(ids == list(range(1, len(ids) + 1)), "class ids must be 1..N in order")
    require(len(set(names)) == len(names), "duplicate class_id")
    for name in names:
        require(name.isascii() and name == name.lower() and " " not in name, f"bad class_id {name!r}")
    forbidden = ("mine", "explosive", "ordnance", "ied", "uxo")
    require(not any(word in name for name in names for word in forbidden), "hazardous class forbidden")

    splits: dict[str, list[str]] = {}
    for split in SPLITS:
        lines = (definition / "splits" / f"{split}.txt").read_text(encoding="utf-8").splitlines()
        require(len(lines) == len(set(lines)), f"duplicate sample in {split}")
        require(lines == sorted(lines), f"{split}.txt must be sorted")
        splits[split] = lines
    for index, first in enumerate(SPLITS):
        for second in SPLITS[index + 1:]:
            overlap = set(splits[first]) & set(splits[second])
            require(not overlap, f"{first}/{second} overlap: {sorted(overlap)[:3]}")

    with (definition / "metadata" / "provenance.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_split = collections.defaultdict(set)
    allowed = set(config["allowed_license_ids"])
    for row in rows:
        by_split[row["ika_split"]].add(row["sample_id"])
        require(int(row["license_id"]) in allowed, f"license not allowed: {row['sample_id']}")
        require(sum(int(row[f"boxes_{n}"]) for n in names) > 0, f"no non-crowd box: {row['sample_id']}")
    require(len(rows) == sum(len(v) for v in splits.values()), "provenance row count != split total")
    for split in SPLITS:
        require(by_split[split] == set(splits[split]), f"provenance/{split}.txt disagreement")

    test_source = config["splits"]["test"]["from"]
    train_source = config["splits"]["train_val"]["from"]
    require(test_source != train_source, "test must come from a different source split")
    for row in rows:
        expected = test_source if row["ika_split"] == "test" else train_source
        require(row["source_split"] == expected, f"source split leakage: {row['sample_id']}")

    stats = yaml.safe_load((definition / "metadata" / "stats.yaml").read_text(encoding="utf-8"))
    for split in SPLITS:
        split_rows = [row for row in rows if row["ika_split"] == split]
        entry = stats["splits"][split]
        require(entry["images"] == len(split_rows), f"stats image count drift: {split}")
        for name in names:
            boxes = sum(int(row[f"boxes_{name}"]) for row in split_rows)
            with_class = sum(1 for row in split_rows if int(row[f"boxes_{name}"]) > 0)
            require(entry["boxes_non_crowd"][name] == boxes, f"stats box drift: {split}/{name}")
            require(entry["images_with_class"][name] == with_class, f"stats image drift: {split}/{name}")
    return config, rows, splits


def validate_data(definition: Path, config: dict, rows: list[dict], root: Path, check_images: bool) -> int:
    dataset_dir = root / config["output"]["dataset_dir"]
    classes = yaml.safe_load((definition / config["classes_file"]).read_text(encoding="utf-8"))["classes"]
    id_to_name = {item["id"]: item["class_id"] for item in classes}
    provenance = {row["sample_id"]: row for row in rows}
    for split in SPLITS:
        coco = json.loads((dataset_dir / "annotated" / f"{split}.json").read_text(encoding="utf-8"))
        require(coco["info"]["dataset_version"] == config["dataset_version"], f"{split}: version drift")
        require({c["id"]: c["name"] for c in coco["categories"]} == id_to_name, f"{split}: category drift")
        images = {image["id"]: image for image in coco["images"]}
        sample_ids = {image["sample_id"] for image in images.values()}
        expected = {sid for sid, row in provenance.items() if row["ika_split"] == split}
        require(sample_ids == expected, f"{split}: annotated images differ from split list")
        counts = collections.defaultdict(collections.Counter)
        for annotation in coco["annotations"]:
            image = images.get(annotation["image_id"])
            require(image is not None, f"{split}: annotation {annotation['id']} has unknown image")
            require(annotation["category_id"] in id_to_name, f"{split}: bad category {annotation['category_id']}")
            x, y, width, height = annotation["bbox"]
            require(width > 0 and height > 0, f"{split}: empty box {annotation['id']}")
            require(x >= -BOX_TOLERANCE_PX and y >= -BOX_TOLERANCE_PX, f"{split}: box origin {annotation['id']}")
            require(x + width <= image["width"] + BOX_TOLERANCE_PX, f"{split}: box exceeds width {annotation['id']}")
            require(y + height <= image["height"] + BOX_TOLERANCE_PX, f"{split}: box exceeds height {annotation['id']}")
            if not annotation["iscrowd"]:
                counts[image["sample_id"]][id_to_name[annotation["category_id"]]] += 1
        for sid in expected:
            for name in id_to_name.values():
                require(counts[sid][name] == int(provenance[sid][f"boxes_{name}"]), f"{sid}: {name} count drift")

    manifest = definition / "metadata" / "checksums.sha256"
    require(manifest.is_file(), "metadata/checksums.sha256 missing; run build_coco_subset.py checksum")
    entries = [line.split("  ", 1) for line in manifest.read_text(encoding="utf-8").splitlines()]
    listed = {relative for _, relative in entries}
    expected_files = {f"annotated/{s}.json" for s in SPLITS} | {f"raw/images/{r['file_name']}" for r in rows}
    require(listed == expected_files, "checksum manifest does not match dataset files")
    verified = 0
    for digest, relative in entries:
        if relative.startswith("raw/") and not check_images:
            continue
        path = dataset_dir / relative
        require(path.is_file(), f"missing data file {relative}")
        require(sha256_file(path) == digest, f"checksum mismatch {relative}")
        verified += 1
    return verified


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("definition", type=Path, help="e.g. ai/datasets/dataset_v0.1")
    parser.add_argument("--data-root", help="external data root (default: IKA_DATA_ROOT or ~/ika_data)")
    parser.add_argument("--with-data", action="store_true", help="also validate external annotated data")
    parser.add_argument("--check-images", action="store_true", help="verify every image checksum")
    args = parser.parse_args()
    try:
        config, rows, splits = validate_definition(args.definition.resolve())
        summary = " ".join(f"{s}={len(splits[s])}" for s in SPLITS)
        if args.with_data or args.check_images:
            root = Path(args.data_root or os.environ.get("IKA_DATA_ROOT") or "~/ika_data").expanduser()
            verified = validate_data(args.definition.resolve(), config, rows, root, args.check_images)
            summary += f"; data checks passed, {verified} checksums verified"
    except ValidationError as error:
        sys.exit(f"INVALID {args.definition}: {error}")
    print(f"validated {config['dataset_version']}: {summary}")


if __name__ == "__main__":
    main()
