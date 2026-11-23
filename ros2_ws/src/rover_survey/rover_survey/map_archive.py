"""Per-mission map archive (MVP R13, carried over from R6): save and restore, no ROS.

One directory per finished survey: the 2D map, the 2.5D traversability grid,
the survey evidence grid, the suspected-hazard zones and the live 3D voxel
points, each with its topic, message type, frame and stamp, plus a manifest
with SHA-256 checksums. Loading verifies every checksum and refuses a
tampered or incomplete archive.

The archive is a record of what the rover had mapped and observed under the
recorded policy, in the archived session's `map` frame. It is not a clearance
certificate (evidence semantics as in /mapping/survey_state) and restoring it
does not relocalize a new session against it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import io
from pathlib import Path
import re
import time

import numpy as np
import yaml

FORMAT = "ika-mission-map-v1"
GRID_LAYERS = ("map", "traversability", "survey_state")


class ArchiveError(RuntimeError):
    pass


@dataclass
class Grid:
    """An OccupancyGrid-like layer (row-major [iy, ix], int8 cells)."""
    topic: str
    msg_type: str
    frame_id: str
    stamp_s: float
    resolution: float
    origin_xy: tuple[float, float]
    data: np.ndarray
    extra: dict = field(default_factory=dict)  # e.g. survey policy_version


@dataclass
class Points:
    topic: str
    msg_type: str
    frame_id: str
    stamp_s: float
    xyz: np.ndarray  # (N, 3) float32


def safe_name(text: str) -> str:
    """A mission id as a directory name: unsafe characters replaced, never empty."""
    name = re.sub(r"[^A-Za-z0-9._-]", "_", text).strip("._") or "mission"
    return name[:64]


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _npz_bytes(**arrays) -> bytes:
    buffer = io.BytesIO()
    np.savez_compressed(buffer, **arrays)
    return buffer.getvalue()


def save_archive(root: Path, mission: dict, grids: dict[str, Grid], points: Points | None,
                 zones: list[dict] | None, now_utc: float | None = None) -> Path:
    """Write one archive directory and return it.

    mission: mission_id, phase, completion_code, detail (from SurveyStatus).
    grids: any of GRID_LAYERS; points and zones may be missing (recorded as such).
    """
    now_utc = time.time() if now_utc is None else now_utc
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(now_utc))
    target = Path(root) / safe_name(mission["mission_id"]) / stamp
    suffix = 1
    while target.exists():
        target = Path(root) / safe_name(mission["mission_id"]) / f"{stamp}_{suffix}"
        suffix += 1
    target.mkdir(parents=True)
    layers: dict[str, dict] = {}
    for name, grid in grids.items():
        if name not in GRID_LAYERS:
            raise ArchiveError(f"unknown grid layer {name}")
        if grid.data.dtype != np.int8 or grid.data.ndim != 2:
            raise ArchiveError(f"{name}: data must be a 2-D int8 array")
        blob = _npz_bytes(data=grid.data)
        (target / f"{name}.npz").write_bytes(blob)
        layers[name] = {
            "file": f"{name}.npz", "sha256": _sha256(blob), "topic": grid.topic, "type": grid.msg_type,
            "frame_id": grid.frame_id, "stamp_s": float(grid.stamp_s), "resolution_m": float(grid.resolution),
            "origin_xy_m": [float(grid.origin_xy[0]), float(grid.origin_xy[1])],
            "width": int(grid.data.shape[1]), "height": int(grid.data.shape[0]), **grid.extra,
        }
    if points is not None:
        xyz = np.asarray(points.xyz, dtype=np.float32).reshape(-1, 3)
        blob = _npz_bytes(xyz=xyz)
        (target / "points.npz").write_bytes(blob)
        layers["points"] = {"file": "points.npz", "sha256": _sha256(blob), "topic": points.topic,
                            "type": points.msg_type, "frame_id": points.frame_id, "stamp_s": float(points.stamp_s),
                            "count": int(xyz.shape[0])}
    if zones is not None:
        blob = yaml.safe_dump({"zones": zones}, sort_keys=False).encode("utf-8")
        (target / "hazard_zones.yaml").write_bytes(blob)
        layers["hazard_zones"] = {"file": "hazard_zones.yaml", "sha256": _sha256(blob),
                                  "topic": "/mapping/hazard_zones", "type": "rover_interfaces/msg/HazardZoneArray",
                                  "frame_id": "map", "count": len(zones)}
    manifest = {
        "format": FORMAT,
        "mission_id": mission["mission_id"],
        "outcome": {"phase": mission.get("phase", ""), "completion_code": mission.get("completion_code", ""),
                    "detail": mission.get("detail", "")},
        "saved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now_utc)),
        "frame_id": "map",
        "frame_note": "map frame of the archived session; not aligned to any later session",
        "semantics": "mapped and observed under the recorded policy; not a clearance certificate",
        "layers": layers,
        "missing": sorted(set(GRID_LAYERS + ("points", "hazard_zones")) - set(layers)),
    }
    (target / "manifest.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
    return target


def load_archive(path: Path) -> tuple[dict, dict[str, Grid], Points | None, list[dict] | None]:
    """Read and verify an archive: (manifest, grids, points, zones). Raises ArchiveError."""
    path = Path(path)
    manifest_file = path / "manifest.yaml"
    if not manifest_file.is_file():
        raise ArchiveError(f"no manifest in {path}")
    manifest = yaml.safe_load(manifest_file.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("format") != FORMAT:
        raise ArchiveError(f"unsupported archive format {manifest.get('format') if isinstance(manifest, dict) else None}")
    blobs: dict[str, bytes] = {}
    for name, layer in manifest["layers"].items():
        file = path / layer["file"]
        if not file.is_file():
            raise ArchiveError(f"{name}: {layer['file']} missing")
        blob = file.read_bytes()
        if _sha256(blob) != layer["sha256"]:
            raise ArchiveError(f"{name}: checksum mismatch")
        blobs[name] = blob
    grids: dict[str, Grid] = {}
    for name in GRID_LAYERS:
        if name not in blobs:
            continue
        layer = manifest["layers"][name]
        data = np.load(io.BytesIO(blobs[name]))["data"]
        if data.shape != (layer["height"], layer["width"]):
            raise ArchiveError(f"{name}: shape {data.shape} != manifest")
        known = {"file", "sha256", "topic", "type", "frame_id", "stamp_s", "resolution_m", "origin_xy_m", "width",
                 "height"}
        grids[name] = Grid(layer["topic"], layer["type"], layer["frame_id"], layer["stamp_s"], layer["resolution_m"],
                           tuple(layer["origin_xy_m"]), data, {k: v for k, v in layer.items() if k not in known})
    points = None
    if "points" in blobs:
        layer = manifest["layers"]["points"]
        xyz = np.load(io.BytesIO(blobs["points"]))["xyz"]
        if xyz.shape != (layer["count"], 3):
            raise ArchiveError("points: count != manifest")
        points = Points(layer["topic"], layer["type"], layer["frame_id"], layer["stamp_s"], xyz)
    zones = yaml.safe_load(blobs["hazard_zones"].decode("utf-8"))["zones"] if "hazard_zones" in blobs else None
    return manifest, grids, points, zones


def latest_archive(root: Path, mission_id: str | None = None) -> Path | None:
    """Newest archive directory (optionally of one mission), by saved time in its name."""
    root = Path(root)
    pattern = f"{safe_name(mission_id)}/*/manifest.yaml" if mission_id else "*/*/manifest.yaml"
    found = sorted(root.glob(pattern), key=lambda p: p.parent.name)
    return found[-1].parent if found else None
