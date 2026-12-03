"""Fake live 3D map for the Fake Rover (ADR 2026-12-03, MQTT contract 1.2.0 `mapping_cloud`).

Parity with the Gazebo Gateway (ros2_ws/src/rover_gateway/rover_gateway/map_cloud.py): the same
`data` fields, the same packing and the same limits. What the points are is made up:
- a gently rolling ground (one point per 0.2 m cell) everywhere the rover has been within
  SEE_RADIUS_M, so the map grows while the rover drives;
- a few fixed "rocks", a "wall" and a "tree trunk" as columns of voxels, so there is
  something standing up to look at.
The map is made up for screen tests only. It is never a survey, clearance or safety
product; an empty-looking area means "not seen", not "free" or "safe".

Plain Python (no numpy), like the rest of the Fake Rover.
"""

from __future__ import annotations

import base64
import math
import struct

ENCODING = "uint16le_xyz_cm"
SCALE_M = 0.01
VOXEL_M = 0.2               # Gateway map_cloud_voxel_m
MAX_POINTS = 40000          # Gateway map_cloud_max_points
PERIOD_S = 5.0              # Gateway map_cloud_period_s
SEE_RADIUS_M = 8.0          # fake "LiDAR range" around the rover
OBSERVE_EVERY_M = 1.0       # look around again after driving this far
MAX_SPAN_CM = 65535

# Fixed things standing on the fake ground: (name, x_m, y_m, size_x_m, size_y_m, height_m).
OBSTACLES = (
    ("rock", 6.0, 3.0, 0.8, 0.8, 0.6),
    ("rock", -3.0, 5.0, 1.2, 1.0, 0.8),
    ("wall", -5.0, -6.0, 3.0, 0.4, 1.2),
    ("trunk", 10.0, -4.0, 0.4, 0.4, 2.4),
)


def ground_z(x: float, y: float) -> float:
    """Height of the fake ground (metres): low, smooth hills."""
    return 0.3 * math.sin(x / 4.0) + 0.2 * math.cos(y / 5.0)


def cell(x: float, y: float) -> tuple[int, int]:
    return math.floor(x / VOXEL_M), math.floor(y / VOXEL_M)


def centre(i: int) -> float:
    return (i + 0.5) * VOXEL_M


class FakeLiveMap:
    """Cells the rover has "seen"; turns them into mapping_cloud data."""

    def __init__(self, see_radius_m: float = SEE_RADIUS_M, max_points: int = MAX_POINTS):
        self.see_radius_m = see_radius_m
        self.max_points = max_points
        self.seen: set[tuple[int, int]] = set()
        self.last_observed: tuple[float, float] | None = None

    def observe(self, x: float, y: float) -> bool:
        """Mark every cell within see_radius_m of (x, y) as seen. True if the map grew."""
        before = len(self.seen)
        r = int(math.ceil(self.see_radius_m / VOXEL_M))
        ci, cj = cell(x, y)
        r2 = self.see_radius_m ** 2
        for i in range(ci - r, ci + r + 1):
            dx = centre(i) - x
            for j in range(cj - r, cj + r + 1):
                dy = centre(j) - y
                if dx * dx + dy * dy <= r2:
                    self.seen.add((i, j))
        self.last_observed = (x, y)
        return len(self.seen) > before

    def maybe_observe(self, x: float, y: float) -> bool:
        """Look around only after the rover moved OBSERVE_EVERY_M (cheap to call every tick)."""
        last = self.last_observed
        if last is not None and math.hypot(x - last[0], y - last[1]) < OBSERVE_EVERY_M:
            return False
        return self.observe(x, y)

    def points(self) -> list[tuple[float, float, float]]:
        """Voxel centres of the seen part of the fake world (map frame, metres)."""
        pts = [(centre(i), centre(j), ground_z(centre(i), centre(j))) for i, j in sorted(self.seen)]
        for _name, ox, oy, sx, sy, h in OBSTACLES:
            i0, j0 = cell(ox - sx / 2, oy - sy / 2)
            i1, j1 = cell(ox + sx / 2, oy + sy / 2)
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    if (i, j) not in self.seen:
                        continue
                    base = ground_z(centre(i), centre(j))
                    for k in range(1, int(round(h / VOXEL_M)) + 1):
                        pts.append((centre(i), centre(j), base + k * VOXEL_M))
        return pts

    def data(self, map_stamp: str) -> dict:
        """mapping_cloud `data`, packed exactly like the Gateway's map_cloud.cloud_data."""
        pts = self.points()
        source = len(pts)
        truncated = source > self.max_points
        if truncated:  # an even stride down to max_points, like the Gateway
            step = (source - 1) / (self.max_points - 1)
            pts = [pts[round(n * step)] for n in range(self.max_points)]
        if pts:
            origin = tuple(round(min(p[k] for p in pts), 3) for k in range(3))
        else:
            origin = (0.0, 0.0, 0.0)
        packed = bytearray()
        count = 0
        for p in pts:
            q = [max(0, round((p[k] - origin[k]) / SCALE_M)) for k in range(3)]
            if max(q) > MAX_SPAN_CM:  # beyond a 655 m span: dropped, like the Gateway
                truncated = True
                continue
            packed += struct.pack("<HHH", *q)
            count += 1
        return {
            "frame_id": "map",
            "map_stamp": map_stamp,
            "voxel_size_m": VOXEL_M,
            "source_point_count": source,
            "point_count": count,
            "truncated": truncated,
            "encoding": ENCODING,
            "scale_m": SCALE_M,
            "origin": {"x_m": float(origin[0]), "y_m": float(origin[1]), "z_m": float(origin[2])},
            "points_b64": base64.b64encode(bytes(packed)).decode("ascii"),
        }


def decode_points(data: dict) -> list[tuple[float, float, float]]:
    """Inverse of data() for tests (same maths as the Gateway's decode_points)."""
    raw = base64.b64decode(data["points_b64"])
    o, s = data["origin"], data["scale_m"]
    return [
        (x * s + o["x_m"], y * s + o["y_m"], z * s + o["z_m"])
        for x, y, z in struct.iter_unpack("<HHH", raw)
    ]
