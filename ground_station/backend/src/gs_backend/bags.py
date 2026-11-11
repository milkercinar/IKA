"""Kayitlar (rosbag) klasorunu okur: bag listesi + CSV/Excel dosyalari.

Klasor yapisi (varsayilan ~/ika_bags, GS_BAGS_DIR ile degisir):

    ~/ika_bags/
      demo_drive_20261108/          bag (metadata.yaml + .db3/.mcap)
      demo_drive_20261108_csv/      ground_station/tools/bag_to_csv.py ciktisi

Backend bag'in icini okumaz (ROS/rosbags gerekmez); yalniz metadata.yaml'daki
ozeti ve hazir CSV/Excel dosyalarini sunar. Cevirme isi bag_to_csv.py'dedir.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path

import yaml

EXPORT_SUFFIX = "_csv"
DOWNLOADABLE = {".csv", ".xlsx"}


def default_bags_dir() -> Path:
    return Path(os.environ.get("GS_BAGS_DIR") or "~/ika_bags").expanduser()


def read_bag(bag_dir: Path) -> dict | None:
    """Bir bag klasorunun ozeti; metadata.yaml yoksa/bozuksa None."""
    meta_path = bag_dir / "metadata.yaml"
    try:
        info = yaml.safe_load(meta_path.read_text())["rosbag2_bagfile_information"]
    except (OSError, yaml.YAMLError, KeyError, TypeError):
        return None

    start_ns = info.get("starting_time", {}).get("nanoseconds_since_epoch", 0)
    topics = [
        {
            "name": t["topic_metadata"]["name"],
            "type": t["topic_metadata"]["type"],
            "message_count": t.get("message_count", 0),
        }
        for t in info.get("topics_with_message_count", [])
    ]
    topics.sort(key=lambda t: t["name"])

    export_dir = bag_dir.with_name(bag_dir.name + EXPORT_SUFFIX)
    exports = sorted(
        p.name for p in export_dir.glob("*") if p.is_file() and p.suffix in DOWNLOADABLE
    ) if export_dir.is_dir() else []

    return {
        "name": bag_dir.name,
        "start_time": datetime.fromtimestamp(start_ns / 1e9, timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z"),
        "duration_s": round(info.get("duration", {}).get("nanoseconds", 0) / 1e9, 1),
        "message_count": info.get("message_count", 0),
        "storage": info.get("storage_identifier", ""),
        "size_bytes": sum(p.stat().st_size for p in bag_dir.iterdir() if p.is_file()),
        "topics": topics,
        "exports": exports,
    }


def list_bags(root: Path) -> list[dict]:
    """root altindaki tum bag'ler, en yenisi once."""
    if not root.is_dir():
        return []
    bags = [read_bag(p) for p in root.iterdir() if p.is_dir()]
    return sorted((b for b in bags if b), key=lambda b: b["start_time"], reverse=True)


def export_file(root: Path, bag_name: str, filename: str) -> Path | None:
    """Indirilecek dosyanin yolu. Klasor disina cikmaya (../) izin vermez."""
    export_dir = (root / (bag_name + EXPORT_SUFFIX)).resolve()
    path = (export_dir / filename).resolve()
    if path.parent != export_dir or path.suffix not in DOWNLOADABLE or not path.is_file():
        return None
    return path
