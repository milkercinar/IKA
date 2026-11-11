"""ROS 2 bag -> CSV (her topic icin bir dosya) + ozet.

ROS kurulu olmadan calisir (Mac dahil). Python `rosbags` kutuphanesini kullanir.

Kullanim (repo kokunden):
    python ground_station/tools/bag_to_csv.py <bag_klasoru> [--out <cikti_klasoru>] [--excel]

Ornek:
    python ground_station/tools/bag_to_csv.py ~/Downloads/demo_drive_20261108

Cikti (varsayilan <bag_klasoru>_csv/):
    localization_pose.csv, vehicle_status.csv, ...   her topic icin bir CSV
    summary.json                                      topic listesi, mesaj sayisi, sure
    <bag_adi>.xlsx                                    --excel verilirse, her topic bir sayfa

Notlar:
- sqlite3 (.db3) bag'ler mesaj tanimlarini icinde tasimaz. Projenin kendi
  mesaj tipleri (ornegin /vehicle/status) icin `ros2_ws/src` altindaki .msg
  dosyalari okunur (--msg-dir ile degistirilebilir).
- Buyuk diziler (nokta bulutu, harita hucreleri) CSV'ye acilmaz; yerine
  `<alan>.len` sutununa eleman sayisi yazilir. Kucuk diziler (<= --max-array)
  `alan.0`, `alan.1`, ... sutunlarina acilir.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from rosbags.highlevel import AnyReader
from rosbags.typesys import Stores, get_types_from_msg, get_typestore


def load_custom_types(msg_dir: Path) -> dict:
    """ros2_ws/src altindaki .msg dosyalarini rosbags tip tanimlarina cevirir."""
    types: dict = {}
    if not msg_dir.is_dir():
        return types
    for path in sorted(msg_dir.rglob("*.msg")):
        if path.parent.name != "msg":
            continue
        pkg = path.parent.parent.name
        name = f"{pkg}/msg/{path.stem}"
        try:
            types.update(get_types_from_msg(path.read_text(encoding="utf-8"), name))
        except Exception as exc:  # bozuk/eksik tanim tum isi durdurmasin
            print(f"uyari: {name} okunamadi: {exc}", file=sys.stderr)
    return types


def flatten(value, prefix: str, row: dict, max_array: int) -> None:
    """Ic ice mesaji tek satirlik sutunlara acar: pose.position.x gibi."""
    if hasattr(value, "__msgtype__"):
        for field in value.__dataclass_fields__:
            # __msgtype__ ic alandir; BUYUK_HARF adlar sabittir (veri degil)
            if field.startswith("__") or field.isupper():
                continue
            flatten(getattr(value, field), f"{prefix}.{field}" if prefix else field, row, max_array)
        return
    if isinstance(value, (bytes, bytearray)):
        row[f"{prefix}.len"] = len(value)
        return
    if hasattr(value, "tolist"):  # numpy dizisi
        value = value.tolist()
    if isinstance(value, (list, tuple)):
        if len(value) > max_array:
            row[f"{prefix}.len"] = len(value)
            return
        for i, item in enumerate(value):
            flatten(item, f"{prefix}.{i}", row, max_array)
        return
    row[prefix] = value


def topic_file_name(topic: str) -> str:
    return topic.strip("/").replace("/", "_") or "root"


def convert(bag: Path, out: Path, msg_dir: Path, max_array: int, excel: bool) -> dict:
    typestore = get_typestore(Stores.ROS2_HUMBLE)
    typestore.register(load_custom_types(msg_dir))

    out.mkdir(parents=True, exist_ok=True)
    rows: dict[str, list[dict]] = {}
    with AnyReader([bag], default_typestore=typestore) as reader:
        start_ns = reader.start_time
        summary = {
            "bag": bag.name,
            "start_ns": reader.start_time,
            "end_ns": reader.end_time,
            "duration_s": round((reader.end_time - reader.start_time) / 1e9, 3),
            "topics": [],
        }
        skipped: dict[str, str] = {}
        for conn, t_ns, raw in reader.messages():
            if conn.topic in skipped:
                continue
            try:
                msg = reader.deserialize(raw, conn.msgtype)
            except Exception as exc:
                skipped[conn.topic] = f"{conn.msgtype}: {exc}"
                continue
            row = {"t_s": round((t_ns - start_ns) / 1e9, 6), "bag_time_ns": t_ns}
            flatten(msg, "", row, max_array)
            rows.setdefault(conn.topic, []).append(row)

        for conn in sorted(reader.connections, key=lambda c: c.topic):
            entry = {
                "topic": conn.topic,
                "type": conn.msgtype,
                "count": conn.msgcount,
                "csv": None,
            }
            topic_rows = rows.get(conn.topic)
            if topic_rows:
                columns: list[str] = []
                for r in topic_rows:
                    for key in r:
                        if key not in columns:
                            columns.append(key)
                name = f"{topic_file_name(conn.topic)}.csv"
                with (out / name).open("w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=columns)
                    writer.writeheader()
                    writer.writerows(topic_rows)
                entry["csv"] = name
                entry["columns"] = len(columns)
            if conn.topic in skipped:
                entry["error"] = skipped[conn.topic]
            summary["topics"].append(entry)

    if excel:
        write_excel(out / f"{bag.name}.xlsx", rows)
        summary["xlsx"] = f"{bag.name}.xlsx"

    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def write_excel(path: Path, rows: dict[str, list[dict]]) -> None:
    from openpyxl import Workbook  # yalniz --excel icin gerekli

    wb = Workbook()
    wb.remove(wb.active)
    used: set[str] = set()
    for topic, topic_rows in sorted(rows.items()):
        title = topic_file_name(topic)[:31]  # Excel sayfa adi en fazla 31 karakter
        while title in used:
            title = title[:29] + f"_{len(used)}"
        used.add(title)
        ws = wb.create_sheet(title)
        columns: list[str] = []
        for r in topic_rows:
            for key in r:
                if key not in columns:
                    columns.append(key)
        ws.append(columns)
        for r in topic_rows:
            ws.append([r.get(c) for c in columns])
    wb.save(path)


def main() -> int:
    parser = argparse.ArgumentParser(description="ROS 2 bag -> CSV (ROS gerekmez)")
    parser.add_argument("bag", type=Path, help="bag klasoru (metadata.yaml + .db3/.mcap)")
    parser.add_argument("--out", type=Path, help="cikti klasoru (varsayilan <bag>_csv)")
    parser.add_argument("--msg-dir", type=Path, default=Path("ros2_ws/src"),
                        help="projenin .msg dosyalari (varsayilan ros2_ws/src)")
    parser.add_argument("--max-array", type=int, default=36,
                        help="bundan uzun diziler acilmaz, yalniz uzunlugu yazilir")
    parser.add_argument("--excel", action="store_true", help="ayrica tek .xlsx yaz")
    args = parser.parse_args()

    bag = args.bag.expanduser().resolve()
    if not (bag / "metadata.yaml").exists():
        print(f"hata: {bag} icinde metadata.yaml yok; bag klasorunu verin", file=sys.stderr)
        return 1
    out = (args.out or bag.with_name(bag.name + "_csv")).expanduser()

    summary = convert(bag, out, args.msg_dir, args.max_array, args.excel)
    print(f"{summary['bag']}: {summary['duration_s']} s, {len(summary['topics'])} topic -> {out}")
    for t in summary["topics"]:
        note = t["csv"] or f"ATLANDI ({t.get('error', 'mesaj yok')})"
        print(f"  {t['topic']:<28} {t['count']:>6}  {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
