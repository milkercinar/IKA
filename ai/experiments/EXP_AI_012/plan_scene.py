#!/usr/bin/env python3
"""Place the test person and backpack in front of the rover's start on Rover Core's natural terrains
(EXP_AI_012). For each terrain: object positions in the rover start frame -> world, ground z from the
terrain height grid (bilinear), clearance to manifest rocks/trees, and an unobstructed straight line of
sight from the front camera (start ground z + camera height) to the object's centre over the height grid.
Tries a small list of candidate offsets and keeps the first that passes. Writes scenario.yaml.

    python3 ai/experiments/EXP_AI_012/plan_scene.py <rover_simulation share dir>
"""
import math
from pathlib import Path
import sys

import numpy as np
import yaml

SHARE = Path(sys.argv[1]) if len(sys.argv) > 1 else None
HERE = Path(__file__).resolve().parent
TERRAINS = [("natural_terrain_textured.sdf", "natural_terrain_manifest.yaml", "hills"),
            ("natural_terrain_textured.sdf", "natural_terrain_manifest.yaml", "rocky"),
            ("natural_terrain_2_textured.sdf", "natural_terrain_2_manifest.yaml", "forest")]
CAMERA_HEIGHT_M = 0.52          # simulation-only mount, as in dataset_v0.2 (config/simulation)
OBJECTS = {"person": {"height_m": 1.7, "half_width_m": 0.35, "candidates": [(6, 1), (6, -1), (5, 1.5), (7, 0.5), (5, -1.5), (8, 1), (8, -1), (9, 0.5), (10, 1), (10, -1)]},
           "backpack": {"height_m": 0.45, "half_width_m": 0.25, "candidates": [(4, -1), (4, 1), (3.5, -1.5), (4.5, 0.5), (3.5, 1.5)]}}
CLEARANCE_M = 1.0


def height_at(grid, x, y):
    h, x0, y0, step = grid["heights"], float(grid["x0"]), float(grid["y0"]), float(grid["step"])
    fx, fy = (x - x0) / step, (y - y0) / step
    i, j = int(math.floor(fx)), int(math.floor(fy))
    if not (0 <= i < h.shape[0] - 1 and 0 <= j < h.shape[1] - 1):
        return None
    ax, ay = fx - i, fy - j
    # heights indexed [ix, iy]; checked below against the manifest start ground z
    return float((1 - ax) * (1 - ay) * h[i, j] + ax * (1 - ay) * h[i + 1, j] + (1 - ax) * ay * h[i, j + 1] + ax * ay * h[i + 1, j + 1])


def main():
    out = {"terrains": {}}
    for world, manifest_file, name in TERRAINS:
        manifest = yaml.safe_load((SHARE / "config" / manifest_file).read_text())
        terrain = next(t for t in manifest["terrains"] if t["name"] == name)
        grid = np.load(SHARE / "config" / terrain["grid_file"])
        sx, sy, sz, syaw = terrain["start"]
        # Index order of the height grid: take the order whose height at the manifest start matches the
        # manifest's ground z (first version accepted 0.3 m and picked the wrong order on hills: objects floated).
        options = [{k: grid[k] for k in grid.files}, {k: (grid[k].T if k == "heights" else grid[k]) for k in grid.files}]
        errors = [abs((height_at(g, sx, sy) or 1e9) - sz) for g in options]
        grid = options[int(np.argmin(errors))]
        assert min(errors) <= 0.05, f"{name}: grid height at start differs from manifest z by {min(errors):.3f} m"
        cam = np.array([sx, sy, sz + CAMERA_HEIGHT_M])
        obstacles = [(r["xy"], r["radius_m"]) for r in terrain.get("rocks", [])] + \
                    [(t["xy"], t["trunk_radius_m"]) for t in terrain.get("trees", [])]
        placed = {}
        for cls, spec in OBJECTS.items():
            for fwd, left in spec["candidates"]:
                x = sx + fwd * math.cos(syaw) - left * math.sin(syaw)
                y = sy + fwd * math.sin(syaw) + left * math.cos(syaw)
                z = height_at(grid, x, y)
                if z is None:
                    continue
                if min((math.hypot(x - ox, y - oy) - r for (ox, oy), r in obstacles), default=99) < CLEARANCE_M:
                    continue
                # whole object inside the camera's view: horizontal camera, 90 deg HFOV, 1280x720 -> VFOV +-29.4 deg
                dist = math.hypot(x - sx, y - sy)
                bearing = math.degrees(math.remainder(math.atan2(y - sy, x - sx) - syaw, 2 * math.pi))
                top = math.degrees(math.atan2(z + spec["height_m"] - cam[2], dist))
                foot = math.degrees(math.atan2(z - cam[2], dist))
                if abs(bearing) > 35 or top > 24 or foot < -24:
                    continue
                target = np.array([x, y, z + spec["height_m"] / 2])
                blocked = False
                for s in np.linspace(0.05, 0.95, 60):       # straight line of sight over the terrain surface
                    p = cam + s * (target - cam)
                    g = height_at(grid, p[0], p[1])
                    if g is not None and g > p[2] - 0.05:
                        blocked = True
                        break
                if blocked:
                    continue
                placed[cls] = [round(x, 3), round(y, 3), round(z, 3)]
                break
            if cls not in placed:
                raise SystemExit(f"{name}: no clear placement for {cls}")
        out["terrains"][name] = {"world": world, "start": [sx, sy, sz, syaw], "objects": placed}
        print(name, "start", terrain["start"], "objects", placed)
    out["models"] = {
        "person": {"uri": "https://fuel.gazebosim.org/1.0/OpenRobotics/models/Casual female/4", "class_id": "person",
                   "height_m": 1.7, "half_width_m": 0.35},
        "backpack": {"uri": "https://fuel.gazebosim.org/1.0/OpenRobotics/models/JanSport Backpack Red/6", "class_id": "backpack",
                     "height_m": 0.45, "half_width_m": 0.25}}
    (HERE / "scenario.yaml").write_text("# Generated by plan_scene.py (EXP_AI_012); world coordinates, ground z from the height grid.\n"
                                        + yaml.safe_dump(out, sort_keys=False))


if __name__ == "__main__":
    main()
