"""Colored 3D point cloud files for the 3D view (read only).

How 3D clouds travel from the rover is not decided yet (TBD: not MQTT, maybe
an API/artifact with chunks, versions and checksums). Until then the backend
serves the AI team's shared sample folder (ai/samples/ground_station_v0.1):
- manifest.json says what is inside, including "simulated": true
- colorized_scan.ply  one LiDAR scan, only the points the front camera sees
- colorized_map.ply   117 scans merged in the "map" frame (10 cm cells)

Only the file names in CLOUD_FILES can be downloaded, so a request can never
reach another file on the computer.
"""

from __future__ import annotations

import json
from pathlib import Path

CLOUD_FILES = {
    "colorized_scan.ply": "tek tarama",
    "colorized_map.ply": "birleşik harita",
}


def cloud_info(folder: Path | None) -> dict:
    """What the 3D view needs to know before it downloads a file."""
    manifest_path = folder / "manifest.json" if folder else None
    if manifest_path is None or not manifest_path.is_file():
        return {"available": False, "files": []}
    manifest = json.loads(manifest_path.read_text())
    cloud = manifest.get("colorized_cloud", {})
    files = [
        {"name": name, "label": label, "size_bytes": (folder / name).stat().st_size}
        for name, label in CLOUD_FILES.items()
        if (folder / name).is_file()
    ]
    return {
        "available": bool(files),
        "package": manifest.get("package"),
        # Missing means "we do not know", which the screen must treat as simulated too.
        "simulated": manifest.get("simulated", True),
        "frame": cloud.get("frame"),
        "axes": cloud.get("axes"),
        "transport": manifest.get("transport"),
        "files": files,
    }


def cloud_file(folder: Path | None, name: str) -> Path | None:
    """Path of an allowed file, or None (unknown name or missing file)."""
    if folder is None or name not in CLOUD_FILES:
        return None
    path = folder / name
    return path if path.is_file() else None
