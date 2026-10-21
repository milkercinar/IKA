#!/usr/bin/env python3
"""Build a versioned, reproducible COCO-derived detection subset.

Subcommands (run in order):
  build     verify the source archive, select images, write annotated COCO JSON
            (data root) plus split lists, provenance and stats (repository).
  download  fetch the selected images into <data root>/<dataset_dir>/raw/images.
  checksum  write metadata/checksums.sha256 for annotated JSON and images.

Large media stays under the data root (IKA_DATA_ROOT, default ~/ika_data);
only definitions/metadata live in the repository next to the config file.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import csv
import hashlib
import json
import os
from pathlib import Path
import random
import sys
import time
import urllib.request
import zipfile

import yaml

SPLITS = ("train", "val", "test")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def data_root(cli_value: str | None) -> Path:
    value = cli_value or os.environ.get("IKA_DATA_ROOT") or "~/ika_data"
    return Path(value).expanduser().resolve()


def load_config(config_path: Path) -> dict:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config["_definition_dir"] = config_path.parent.resolve()
    return config


def sample_id(source_split: str, image_id: int) -> str:
    return f"coco2017-{source_split}-{image_id:012d}"


def ensure_source(config: dict, root: Path) -> dict[str, Path]:
    source = config["source"]
    archive = root / source["archive"]
    if not archive.is_file():
        sys.exit(f"missing source archive {archive}; download {source['archive_url']}")
    actual = sha256_file(archive)
    if actual != source["archive_sha256"]:
        sys.exit(f"archive checksum mismatch: {actual} != {source['archive_sha256']}")
    paths = {
        "train2017": root / source["train_annotations"],
        "val2017": root / source["val_annotations"],
    }
    missing = [path for path in paths.values() if not path.is_file()]
    if missing:
        with zipfile.ZipFile(archive) as bundle:
            for path in missing:
                member = "annotations/" + path.name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(bundle.read(member))
    return paths


def load_classes(config: dict) -> list[dict]:
    classes_path = config["_definition_dir"] / config["classes_file"]
    return yaml.safe_load(classes_path.read_text(encoding="utf-8"))["classes"]


def index_source(annotation_path: Path, classes: list[dict], allowed_licenses: set[int]):
    """Return eligible images, their dataset-class annotations and license names."""
    coco = json.loads(annotation_path.read_text(encoding="utf-8"))
    source_to_class = {item["source"]["category_id"]: item for item in classes}
    licenses = {item["id"]: item["name"] for item in coco["licenses"]}
    images = {image["id"]: image for image in coco["images"]}
    annotations = collections.defaultdict(list)
    present = collections.defaultdict(set)
    for annotation in coco["annotations"]:
        target = source_to_class.get(annotation["category_id"])
        if target is None or images[annotation["image_id"]]["license"] not in allowed_licenses:
            continue
        annotations[annotation["image_id"]].append((annotation, target))
        if not annotation["iscrowd"]:
            present[annotation["image_id"]].add(target["class_id"])
    eligible = {image_id: images[image_id] for image_id in present}
    return eligible, annotations, present, licenses


def select_train_val(config: dict, present: dict[int, set[str]]) -> tuple[list[int], list[int]]:
    """Seeded greedy selection: satisfy rare-class minima first, then fill randomly."""
    rules = config["splits"]["train_val"]
    rng = random.Random(config["seed"])
    order = sorted(present)
    rng.shuffle(order)
    frequency = collections.Counter(name for names in present.values() for name in names)
    minima = rules["min_images_per_class"]
    selected: list[int] = []
    chosen: set[int] = set()
    counts: collections.Counter = collections.Counter()

    for class_id in sorted(minima, key=lambda name: (frequency[name], name)):
        for image_id in order:
            if counts[class_id] >= minima[class_id] or len(selected) >= rules["total_images"]:
                break
            if image_id not in chosen and class_id in present[image_id]:
                chosen.add(image_id)
                selected.append(image_id)
                counts.update(present[image_id])
    for image_id in order:
        if len(selected) >= rules["total_images"]:
            break
        if image_id not in chosen:
            chosen.add(image_id)
            selected.append(image_id)

    # Stratify val by each image's rarest class so rare classes appear in both splits.
    rank = {name: index for index, name in enumerate(sorted(frequency, key=lambda n: (frequency[n], n)))}
    groups: dict[str, list[int]] = collections.defaultdict(list)
    for image_id in selected:
        groups[min(present[image_id], key=lambda name: rank[name])].append(image_id)
    val_total = rules["val_images"]
    quotas = {key: val_total * len(ids) / len(selected) for key, ids in groups.items()}
    allocation = {key: int(quota) for key, quota in quotas.items()}
    remainder = val_total - sum(allocation.values())
    for key in sorted(quotas, key=lambda k: (-(quotas[k] - allocation[k]), k))[:remainder]:
        allocation[key] += 1
    val: list[int] = []
    for key in sorted(groups):
        ids = sorted(groups[key])
        rng.shuffle(ids)
        val.extend(ids[: allocation[key]])
    val_set = set(val)
    train = [image_id for image_id in selected if image_id not in val_set]
    return sorted(train), sorted(val)


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


def build(config: dict, root: Path) -> None:
    classes = load_classes(config)
    allowed = set(config["allowed_license_ids"])
    sources = ensure_source(config, root)
    indexed = {split: index_source(path, classes, allowed) for split, path in sources.items()}

    train_ids, val_ids = select_train_val(config, indexed["train2017"][2])
    plan = {
        "train": ("train2017", train_ids),
        "val": ("train2017", val_ids),
        "test": ("val2017", sorted(indexed["val2017"][0])),
    }

    definition = config["_definition_dir"]
    dataset_dir = root / config["output"]["dataset_dir"]
    categories = [{"id": item["id"], "name": item["class_id"], "supercategory": item["role"]} for item in classes]
    class_names = [item["class_id"] for item in classes]
    provenance_rows = []
    stats: dict = {"dataset_version": config["dataset_version"], "seed": config["seed"], "splits": {}}

    for split in SPLITS:
        source_split, image_ids = plan[split]
        eligible, annotations, _, licenses = indexed[source_split]
        images_out, annotations_out = [], []
        boxes = collections.Counter()
        crowd = collections.Counter()
        images_with = collections.Counter()
        license_counts = collections.Counter()
        for image_id in image_ids:
            image = eligible[image_id]
            sid = sample_id(source_split, image_id)
            images_out.append({
                "id": image_id,
                "sample_id": sid,
                "file_name": image["file_name"],
                "width": image["width"],
                "height": image["height"],
                "license": image["license"],
                "coco_url": image["coco_url"],
                "flickr_url": image["flickr_url"],
            })
            per_image = collections.Counter()
            for annotation, target in sorted(annotations[image_id], key=lambda pair: pair[0]["id"]):
                annotations_out.append({
                    "id": annotation["id"],
                    "image_id": image_id,
                    "category_id": target["id"],
                    "bbox": annotation["bbox"],
                    "area": annotation["area"],
                    "iscrowd": annotation["iscrowd"],
                    "segmentation": annotation["segmentation"],
                })
                if annotation["iscrowd"]:
                    crowd[target["class_id"]] += 1
                else:
                    per_image[target["class_id"]] += 1
            boxes.update(per_image)
            images_with.update(per_image.keys())
            license_counts[licenses[image["license"]]] += 1
            provenance_rows.append([
                sid, split, "coco2017", source_split, image_id, image["file_name"],
                image["width"], image["height"], image["license"], licenses[image["license"]],
                image["coco_url"], image["flickr_url"],
                *[per_image[name] for name in class_names],
            ])
        write_json(dataset_dir / "annotated" / f"{split}.json", {
            "info": {
                "dataset_version": config["dataset_version"],
                "split": split,
                "source": "COCO 2017 (annotations CC BY 4.0, COCO Consortium); images per Flickr license",
            },
            "licenses": [{"id": key, "name": licenses[key]} for key in sorted(allowed) if key in licenses],
            "categories": categories,
            "images": images_out,
            "annotations": annotations_out,
        })
        split_file = definition / "splits" / f"{split}.txt"
        split_file.parent.mkdir(parents=True, exist_ok=True)
        split_file.write_text(
            "".join(sample_id(source_split, image_id) + "\n" for image_id in image_ids), encoding="utf-8"
        )
        stats["splits"][split] = {
            "source_split": source_split,
            "images": len(image_ids),
            "images_with_class": {name: images_with[name] for name in class_names},
            "boxes_non_crowd": {name: boxes[name] for name in class_names},
            "boxes_crowd": {name: crowd[name] for name in class_names},
            "licenses": dict(sorted(license_counts.items())),
        }

    provenance_path = definition / "metadata" / "provenance.csv"
    with provenance_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([
            "sample_id", "ika_split", "source_dataset", "source_split", "source_image_id", "file_name",
            "width", "height", "license_id", "license_name", "coco_url", "flickr_url",
            *[f"boxes_{name}" for name in class_names],
        ])
        writer.writerows(provenance_rows)
    (definition / "metadata" / "stats.yaml").write_text(
        "# Generated by ai/datasets/tools/build_coco_subset.py build; do not edit by hand.\n"
        + yaml.safe_dump(stats, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    print(json.dumps({split: stats["splits"][split]["images"] for split in SPLITS}))


def read_provenance(config: dict) -> list[dict]:
    path = config["_definition_dir"] / "metadata" / "provenance.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def fetch(url: str, target: Path, attempts: int = 4) -> str:
    if target.is_file() and target.stat().st_size > 0:
        return "cached"
    temporary = target.with_suffix(target.suffix + ".part")
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                temporary.write_bytes(response.read())
            temporary.replace(target)
            return "downloaded"
        except OSError as error:
            if attempt == attempts:
                return f"failed: {error}"
            time.sleep(2 * attempt)
    return "failed"


def download(config: dict, root: Path, workers: int) -> None:
    image_dir = root / config["output"]["dataset_dir"] / "raw" / "images"
    image_dir.mkdir(parents=True, exist_ok=True)
    rows = read_provenance(config)
    results = collections.Counter()
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        jobs = {pool.submit(fetch, row["coco_url"], image_dir / row["file_name"]): row for row in rows}
        for done, job in enumerate(concurrent.futures.as_completed(jobs), start=1):
            outcome = job.result()
            results[outcome.split(":")[0]] += 1
            if outcome.startswith("failed"):
                failures.append((jobs[job]["sample_id"], outcome))
            if done % 1000 == 0:
                print(f"{done}/{len(rows)} {dict(results)}", flush=True)
    print(json.dumps(dict(results)))
    if failures:
        for sid, reason in failures[:20]:
            print(sid, reason, file=sys.stderr)
        sys.exit(f"{len(failures)} downloads failed; rerun to retry")


def checksum(config: dict, root: Path) -> None:
    dataset_dir = root / config["output"]["dataset_dir"]
    entries = [f"annotated/{split}.json" for split in SPLITS]
    entries += [f"raw/images/{row['file_name']}" for row in sorted(read_provenance(config), key=lambda r: r["file_name"])]
    lines = []
    for relative in entries:
        path = dataset_dir / relative
        if not path.is_file():
            sys.exit(f"missing {path}; run build and download first")
        lines.append(f"{sha256_file(path)}  {relative}\n")
    output = config["_definition_dir"] / "metadata" / "checksums.sha256"
    output.write_text("".join(lines), encoding="utf-8")
    print(f"wrote {len(lines)} checksums to {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["build", "download", "checksum"])
    parser.add_argument("config", type=Path)
    parser.add_argument("--data-root")
    parser.add_argument("--workers", type=int, default=16)
    args = parser.parse_args()
    config = load_config(args.config)
    root = data_root(args.data_root)
    if args.command == "build":
        build(config, root)
    elif args.command == "download":
        download(config, root, args.workers)
    else:
        checksum(config, root)


if __name__ == "__main__":
    main()
