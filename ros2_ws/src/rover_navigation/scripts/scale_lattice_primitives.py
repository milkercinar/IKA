#!/usr/bin/env python3
"""Scale a Nav2 Smac State Lattice control set to a coarser grid (development tool, not installed).

Nav2 Humble ships control sets for 5 cm grids only; the global costmap here is 0.2 m. Scaling every length of a
set by k = new_resolution / old_resolution keeps the heading set (it depends only on grid directions), puts every
primitive end on the new grid, keeps rotate-in-place primitives and multiplies the turning radius by k.

usage: scale_lattice_primitives.py INPUT_JSON OUTPUT_JSON NEW_RESOLUTION_M
"""
import json
import sys


def scale(data, new_res):
    meta = data["lattice_metadata"]
    k = new_res / meta["grid_resolution"]
    meta["grid_resolution"] = new_res
    meta["turning_radius"] = round(meta["turning_radius"] * k, 6)
    for prim in data["primitives"]:
        for key in ("trajectory_radius", "trajectory_length", "arc_length", "straight_length"):
            prim[key] = round(prim[key] * k, 6)
        prim["poses"] = [[round(x * k, 6), round(y * k, 6), yaw] for x, y, yaw in prim["poses"]]
    data["scaled_from"] = {"grid_resolution": new_res / k, "factor": k}
    return data


if __name__ == "__main__":
    src, dst, res = sys.argv[1], sys.argv[2], float(sys.argv[3])
    with open(src) as f:
        out = scale(json.load(f), res)
    with open(dst, "w") as f:
        json.dump(out, f, indent=1)
