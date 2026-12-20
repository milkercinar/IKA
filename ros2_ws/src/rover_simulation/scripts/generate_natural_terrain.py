#!/usr/bin/env python3
"""Generate the natural-terrain test world (simulation only) and its ground-truth manifest.

Oğuzhan 2026-12-12: real mountains have no flat ramps; everything goes up and down, with stones and other rises.
Reads config/natural_terrain.yaml; writes
- <out>/natural_terrain.sdf: a Fortress world (entity name ika_survey_field, the same physics/sensor systems as
  rough_terrain.sdf) with several natural terrains far apart on a flat plain. Each terrain is a heightfield mesh
  (multi-scale band-limited noise on a domain-warped massif: ridges, valleys, mounds and small bumps, no flat
  plane anywhere except a small spawn pad), tiled into tile_m meshes, plus half-buried rounded stones in three
  size classes and trees;
- <out>/natural_terrain_manifest.yaml: per terrain the start pose, truth-reachable goals (summit, traverse), the
  stones/boulders/trees and the grid file;
- <out>/natural_terrain_<name>.npz: the ground-truth height grid (x0, y0, step, heights).

Goals are searched on the ground truth: cells reachable from the start over cells whose 1 m-scale slope is at most
truth.max_slope_deg and that keep truth.clearance_m from stones, boulders and trees (Dijkstra, 8-neighbour).
rough_terrain.sdf is not touched. Deterministic: the same config gives byte-identical output.
"""

import argparse
import math
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import binary_erosion, gaussian_filter, label, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_rough_terrain as grt  # noqa: E402  (World, materials, meshes; same directory)

HEADER_NOTE = ("MVP R16 rough-terrain test world (simulation only), generated from\n"
               "  rover_simulation/config/rough_terrain.yaml by scripts/generate_rough_terrain.py.")
TEX_PREFIX = "texn_"
NATURAL_NOTE = ("Natural-terrain test world (simulation only), generated from\n"
                "  rover_simulation/config/natural_terrain.yaml by scripts/generate_natural_terrain.py.")


def band(rng, shape, step, wavelength):
    """Unit-rms band-limited noise around `wavelength` (difference of two gaussian blurs of white noise)."""
    w = rng.standard_normal(shape)
    z = gaussian_filter(w, wavelength / 6.0 / step, mode="wrap") - gaussian_filter(w, wavelength / 3.0 / step, mode="wrap")
    return z / (z.std() + 1e-12)


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def massif_heights(m, X, Y):
    """One gaussian massif on the (warped) grid. sigma_m: one value (round) or [along, across] with yaw_deg (a long
    ridge or flank, natural_terrain_2 scree)."""
    cx, cy = m["centre"]
    sig = m["sigma_m"]
    if np.isscalar(sig):
        return m["height_m"] * np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * sig ** 2))
    yaw = math.radians(m.get("yaw_deg", 0.0))
    u = (X - cx) * math.cos(yaw) + (Y - cy) * math.sin(yaw)
    v = -(X - cx) * math.sin(yaw) + (Y - cy) * math.cos(yaw)
    return m["height_m"] * np.exp(-(u ** 2) / (2 * sig[0] ** 2) - (v ** 2) / (2 * sig[1] ** 2))


def terraced(t, rng, shape, step, Z):
    """Benches every t["step_m"] of height: flat for bench_share of each step, then a riser (smoothstep). Where a
    band-limited mask (break_wavelength_m) is below its break_share quantile the natural surface stays (breaks:
    the ways up between the benches)."""
    q = (Z - Z.min()) / t["step_m"]
    k = np.floor(q)
    rise = np.clip((q - k - t["bench_share"]) / (1.0 - t["bench_share"]), 0.0, 1.0)
    benches = Z.min() + (k + smoothstep(rise)) * t["step_m"]
    mask = band(rng, shape, step, t["break_wavelength_m"])
    cut = np.quantile(mask, t["break_share"])
    w = smoothstep((mask - cut) / t.get("break_blend", 0.5))
    return w * benches + (1.0 - w) * Z


def terrain_heights(cfg):
    """(xs, ys, Z): world grid of one terrain. A domain-warped gaussian massif plus octaves of band-limited
    noise (rms slope per octave; the long ones ridged), lifted so its lowest point is 0, eased to a pad at the
    start and tapered to 0 at the border (it meets the plain)."""
    ox, oy = cfg["origin"]
    half = cfg["size_m"] / 2
    step = cfg["grid_m"]
    n = int(round(cfg["size_m"] / step)) + 1
    xs = np.linspace(ox - half, ox + half, n)
    ys = np.linspace(oy - half, oy + half, n)
    X, Y = np.meshgrid(xs, ys)
    rng = np.random.default_rng(cfg["seed"])
    m = cfg["massif"]
    wl = m.get("warp_wavelength_m", 40.0)
    wx = band(rng, X.shape, step, wl) * m["warp_m"]
    wy = band(rng, X.shape, step, wl) * m["warp_m"]
    Z = massif_heights(m, X + wx, Y + wy)
    for extra in cfg.get("extra_massifs", []):   # natural_terrain_2: saddles (two summits), more relief
        Z += massif_heights(extra, X + wx, Y + wy)
    sign = cfg.get("ridged_sign", 1.0)
    for wavelength, slope in cfg["octaves"]:
        nz = band(rng, X.shape, step, wavelength)
        if wavelength >= cfg.get("ridged_from_m", 16.0):
            nz = sign * ((1 - np.abs(nz)) - 0.6)
        Z += slope * wavelength / (2 * math.pi * 0.7) * nz
    if cfg.get("terraces"):                   # natural_terrain_3: rock benches (step + riser), broken in places
        Z = terraced(cfg["terraces"], rng, X.shape, step, Z)
    edge = np.minimum.reduce([X - xs[0], xs[-1] - X, Y - ys[0], ys[-1] - Y])
    inner = edge > cfg["edge_taper_m"]
    Z -= Z[inner].min()
    Z *= smoothstep(edge / cfg["edge_taper_m"])
    sx, sy = cfg["start"]                     # the pad after the taper: the start may sit on the skirt
    r = np.hypot(X - sx, Y - sy)
    pad_r = cfg["start_flat_m"]
    pad = float(Z[r <= pad_r].mean())
    w = 1.0 - smoothstep((r - pad_r) / pad_r)
    Z = w * pad + (1 - w) * Z - 0.01          # the border 1 cm under the plain (no z-fighting)
    return xs, ys, Z


def surface_tiles(w, prefix, xs, ys, Z, tile_m, color):
    """The heightfield as one static model per tile (shared border vertices; normals from the whole grid, so
    tiles meet without a crease). Returns the model names."""
    step = xs[1] - xs[0]
    gy, gx = np.gradient(Z, step)
    norm = np.sqrt(gx * gx + gy * gy + 1.0)
    per = max(1, int(round(tile_m / step)))
    names = []
    tex = grt.TEXTURES["enabled"]
    for ti, i0 in enumerate(range(0, len(ys) - 1, per)):
        for tj, j0 in enumerate(range(0, len(xs) - 1, per)):
            i1, j1 = min(i0 + per, len(ys) - 1), min(j0 + per, len(xs) - 1)
            model = f"{prefix}_t{ti}{tj}"
            ny, nx = i1 - i0 + 1, j1 - j0 + 1
            lines = [f"o {model}"]
            lines += [f"v {xs[j]:.3f} {ys[i]:.3f} {Z[i, j]:.4f}" for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]
            lines += [f"vn {-gx[i, j] / norm[i, j]:.5f} {-gy[i, j] / norm[i, j]:.5f} {1 / norm[i, j]:.5f}"
                      for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]
            if tex:
                lines += ["vt {:.4f} {:.4f}".format(*grt.uv(xs[j], ys[i]))
                          for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]
            for i in range(ny - 1):
                for j in range(nx - 1):
                    a = i * nx + j + 1
                    b, c, d = a + 1, a + nx, a + nx + 1
                    if tex:
                        lines.append(f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}")
                        lines.append(f"f {b}/{b}/{b} {d}/{d}/{d} {c}/{c}/{c}")
                    else:
                        lines.append(f"f {a}//{a} {b}//{b} {c}//{c}")
                        lines.append(f"f {b}//{b} {d}//{d} {c}//{c}")
            geo = f"<geometry><mesh><uri>model://{model}/meshes/{model}.obj</uri></mesh></geometry>"
            w.files[f"models/{model}/meshes/{model}.obj"] = "\n".join(lines) + "\n"
            w.files[f"models/{model}/model.config"] = grt.MODEL_CONFIG.format(name=model).replace(
                "rough-terrain mountain (rover_simulation/config/rough_terrain.yaml)",
                "natural terrain (rover_simulation/config/natural_terrain.yaml)")
            w.files[f"models/{model}/model.sdf"] = (
                f"<?xml version=\"1.0\"?>\n<sdf version=\"1.8\"><model name=\"{model}\"><static>true</static>"
                f"<link name=\"link\"><collision name=\"collision\">{geo}{w.friction()}</collision>"
                f"<visual name=\"visual\">{geo}{grt.material(color)}</visual></link></model></sdf>\n")
            w.parts.append(f"    <include><uri>model://{model}</uri><name>{model}</name></include>\n")
            names.append(model)
    return names


class Ground:
    """Bilinear ground-truth height and 1 m-scale slope of one terrain grid."""

    def __init__(self, xs, ys, Z, smooth_m):
        self.x0, self.y0, self.step = xs[0], ys[0], xs[1] - xs[0]
        self.Z = Z
        gy, gx = np.gradient(gaussian_filter(Z, smooth_m / self.step), self.step)
        self.slope = np.degrees(np.arctan(np.hypot(gx, gy)))

    def _ij(self, x, y):
        return [(np.atleast_1d(y) - self.y0) / self.step, (np.atleast_1d(x) - self.x0) / self.step]

    def z(self, x, y):
        return map_coordinates(self.Z, self._ij(x, y), order=1, mode="nearest")

    def slope_at(self, x, y):
        return map_coordinates(self.slope, self._ij(x, y), order=1, mode="nearest")


def place_rocks(w, prefix, cfg, ground, rng, start):
    """Half-buried rounded stones (grt.dome_triangles) sunk so their rim stays under the sloped ground; one
    mesh per class. Returns [(kind, x, y, radius_m, height_m)] of all classes."""
    ox, oy = cfg["origin"]
    half = cfg["size_m"] / 2 - cfg["edge_taper_m"] * 0.5
    placed = []
    for rc in cfg["rocks"]:
        kind = rc["kind"]
        big = kind == "boulder"
        tris, k = [], 0
        tries = 0
        while k < rc["count"] and tries < rc["count"] * 50:
            tries += 1
            x, y = rng.uniform(ox - half, ox + half), rng.uniform(oy - half, oy + half)
            r = rng.uniform(*rc["radius_m"])
            if math.hypot(x - start[0], y - start[1]) < cfg["start_clearance_m"] + r:
                continue
            if kind != "pebble" and any(math.hypot(x - p[1], y - p[2]) < r + p[3] + 0.1 for p in placed
                                        if p[0] != "pebble"):
                continue
            b = r * rng.uniform(0.6, 1.0)
            c = r * rng.uniform(*rc["height_share"])
            yaw = rng.uniform(0, math.pi)
            s = math.tan(math.radians(float(ground.slope_at(x, y)[0])))
            sink = 0.01 + r * s * 1.2
            dome = grt.dome_triangles(r, b, c + sink, x, y, yaw, sink=0.0,
                                      n_az=12 if big else 8, n_el=4 if big else 3)
            dome[..., 2] += float(ground.z(x, y)[0]) - sink
            tris.append(dome)
            placed.append((kind, x, y, r, c))
            k += 1
        if tris:
            grt.mesh_model(w, f"{prefix}_{kind}s", np.concatenate(tris), "gravel" if kind == "pebble" else "rock",
                           collision=rc.get("collision", True))
            w.parts.append(f"    <include><uri>model://{prefix}_{kind}s</uri><name>{prefix}_{kind}s</name></include>\n")
    return placed


def place_trees(w, prefix, cfg, ground, rng, start, rocks):
    tc = cfg["trees"]
    ox, oy = cfg["origin"]
    half = cfg["size_m"] / 2 - cfg["edge_taper_m"] * 0.5
    trees, tries = [], 0
    while len(trees) < tc["count"] and tries < tc["count"] * 200:
        tries += 1
        x, y = rng.uniform(ox - half, ox + half), rng.uniform(oy - half, oy + half)
        r = rng.uniform(*tc["trunk_radius_m"])
        h = rng.uniform(*tc["height_m"])
        if math.hypot(x - start[0], y - start[1]) < cfg["start_clearance_m"] + 2.0:
            continue
        if float(ground.slope_at(x, y)[0]) > tc["max_slope_deg"]:
            continue
        if any(math.hypot(x - p[1], y - p[2]) < r + p[3] + 0.3 for p in rocks if p[0] != "pebble"):
            continue
        if any(math.hypot(x - t[0], y - t[1]) < 3.0 for t in trees):
            continue
        zg = float(ground.z(x, y)[0])
        name = f"{prefix}_tree_{len(trees):02d}"
        w.cylinder(name, (x, y, zg + (h - 0.5) / 2), r, h + 0.5, "bark")
        w.sphere_visual(name + "_crown", (x, y, zg + h), 0.35 * h, "leaves")
        trees.append((x, y, r, h))
    return trees


def truth_goals(cfg, tcfg, ground, rocks, trees, start):
    """Reachable cells on the truth grid and the goals: the highest gentle reachable cell (summit) and the
    gentle reachable cell farthest east of the start (traverse), with route lengths (Dijkstra, 3D steps)."""
    stride = max(1, int(round(tcfg["grid_m"] / ground.step)))
    Z = ground.Z[::stride, ::stride]
    slope = ground.slope[::stride, ::stride]
    step = ground.step * stride
    ny, nx = Z.shape
    xs = ground.x0 + np.arange(nx) * step
    ys = ground.y0 + np.arange(ny) * step
    X, Y = np.meshgrid(xs, ys)
    ok = slope <= tcfg["max_slope_deg"]
    edge = np.minimum.reduce([X - xs[0], xs[-1] - X, Y - ys[0], ys[-1] - Y])
    ok &= edge >= tcfg["edge_m"]
    ok &= np.hypot(X - start[0], Y - start[1]) <= tcfg.get("route_max_dist_m", np.inf)
    clear = tcfg["clearance_m"]
    for kind, x, y, r, _ in rocks:
        if kind == "pebble":
            continue
        ok &= np.hypot(X - x, Y - y) > r + clear
    for x, y, r, _ in trees:
        ok &= np.hypot(X - x, Y - y) > r + clear
    # Optional (natural_terrain_3, 2026-12-13): the body is wider than a point. Truth-traversable cells keep
    # body_halfwidth_m from every non-traversable cell, so a goal and its route fit the vehicle (NAT_012: the ridge
    # summit sat at the edge of > 27 deg flanks, reachable for a point only). 0/absent = point reachability.
    body = float(tcfg.get("body_halfwidth_m", 0.0))
    if body > 0.0:
        r = int(math.floor(body / step + 1e-9))
        di, dj = np.mgrid[-r - 1:r + 2, -r - 1:r + 2]
        disk = np.hypot(di, dj) * step <= body
        ok = binary_erosion(ok, structure=disk, border_value=0)
    si, sj = int(round((start[1] - ys[0]) / step)), int(round((start[0] - xs[0]) / step))
    lab, _ = label(ok, structure=np.ones((3, 3)))
    if not lab[si, sj]:
        raise SystemExit(f"{cfg['name']}: start cell not on the truth-traversable grid")
    reach = lab == lab[si, sj]
    idx = -np.ones(Z.shape, int)
    idx[reach] = np.arange(reach.sum())
    rows, cols, vals = [], [], []
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = reach[max(0, -di):ny - max(0, di), max(0, -dj):nx - max(0, dj)]
        b = reach[max(0, di):, max(0, dj):][:a.shape[0], :a.shape[1]]
        both = a & b
        ia = idx[max(0, -di):ny - max(0, di), max(0, -dj):nx - max(0, dj)][both]
        ib = idx[max(0, di):, max(0, dj):][:a.shape[0], :a.shape[1]][both]
        za = Z[max(0, -di):ny - max(0, di), max(0, -dj):nx - max(0, dj)][both]
        zb = Z[max(0, di):, max(0, dj):][:a.shape[0], :a.shape[1]][both]
        d = np.sqrt((step * math.hypot(di, dj)) ** 2 + (za - zb) ** 2)
        rows += [ia, ib]
        cols += [ib, ia]
        vals += [d, d]
    graph = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                       shape=(reach.sum(),) * 2).tocsr()
    dist, pred = dijkstra(graph, indices=idx[si, sj], return_predecessors=True)
    cells = np.argwhere(reach)

    def route(i, j):
        k, out = idx[i, j], []
        while k >= 0:
            ci, cj = cells[k]
            out.append((float(xs[cj]), float(ys[ci])))
            k = pred[k]
        return out[::-1]

    def goal(name, i, j):
        path = route(i, j)
        zp = ground.z(np.array([p[0] for p in path]), np.array([p[1] for p in path]))
        return {"name": name, "xy": [round(float(xs[j]), 2), round(float(ys[i]), 2)], "z_m": round(float(Z[i, j]), 2),
                "route_m": round(float(dist[idx[i, j]]), 1), "straight_m": round(math.hypot(xs[j] - start[0], ys[i] - start[1]), 1),
                "climb_m": round(float(np.sum(np.clip(np.diff(zp), 0, None))), 1),
                "route_max_slope_deg": round(float(ground.slope_at(np.array([p[0] for p in path]),
                                                                   np.array([p[1] for p in path])).max()), 1),
                "route": [[round(x, 1), round(y, 1)] for x, y in path[::max(1, len(path) // 40)]] + [
                    [round(path[-1][0], 1), round(path[-1][1], 1)]]}
    # goals stay on the real terrain, not on the tapered skirt where it meets the plain
    near = np.hypot(X - start[0], Y - start[1]) <= tcfg.get("goal_max_dist_m", np.inf)
    gentle = reach & (slope <= tcfg["summit_max_slope_deg"]) & (edge >= cfg["edge_taper_m"]) & near
    summit = np.unravel_index(np.argmax(np.where(gentle, Z, -np.inf)), Z.shape)
    oy = cfg["origin"][1]
    east = np.unravel_index(np.argmax(np.where(gentle, X - 0.5 * np.abs(Y - oy), -np.inf)), Z.shape)
    if math.hypot(X[east] - X[summit], Y[east] - Y[summit]) < 8.0:   # not the same place: the far side of the summit
        far = gentle & (np.hypot(X - X[summit], Y - Y[summit]) >= 8.0)
        east = np.unravel_index(np.argmax(np.where(far, X - 0.5 * np.abs(Y - oy), -np.inf)), Z.shape)
    stats = {"reachable_share": round(float(reach.mean()), 3), "traversable_share": round(float(ok.mean()), 3)}
    return [goal("summit", *summit), goal("traverse", *east)], stats


def terrain(w, cfg, tcfg, out_npz):
    xs, ys, Z = terrain_heights(cfg)
    prefix = f"ika_nat_{cfg['name']}"
    surface_tiles(w, prefix, xs, ys, Z, cfg["tile_m"], "soil")
    ground = Ground(xs, ys, Z, tcfg["slope_smooth_m"])
    rng = np.random.default_rng(cfg["seed"] + 7)
    start = cfg["start"]
    rocks = place_rocks(w, prefix, cfg, ground, rng, start)
    trees = place_trees(w, prefix, cfg, ground, rng, start, rocks)
    goals, reach = truth_goals(cfg, tcfg, ground, rocks, trees, start)
    X, Y = np.meshgrid(xs, ys)
    inner = np.minimum.reduce([X - xs[0], xs[-1] - X, Y - ys[0], ys[-1] - Y]) > cfg["edge_taper_m"]
    s = ground.slope[inner]
    zs = float(ground.z(*start)[0])
    gx, gy = goals[0]["xy"]
    out_npz[cfg["name"]] = {"x0": xs[0], "y0": ys[0], "step": xs[1] - xs[0], "heights": Z.astype(np.float32)}
    return {"name": cfg["name"], "origin": cfg["origin"], "size_m": cfg["size_m"],
            "start": [float(start[0]), float(start[1]), round(zs, 3),
                      round(math.atan2(gy - start[1], gx - start[0]), 3)],
            "grid_file": f"natural_terrain_{cfg['name']}.npz",
            "max_height_m": round(float(Z.max()), 2),
            "slope_1m_deg": {"p50": round(float(np.percentile(s, 50)), 1), "p90": round(float(np.percentile(s, 90)), 1),
                             "p99": round(float(np.percentile(s, 99)), 1),
                             "share_above_27": round(float((s > 27).mean()), 3)},
            **reach, "goals": goals,
            "rocks": [{"kind": k, "xy": [round(x, 2), round(y, 2)], "radius_m": round(r, 3), "height_m": round(c, 3)}
                      for k, x, y, r, c in rocks if k != "pebble"],
            "pebbles": sum(1 for p in rocks if p[0] == "pebble"),
            "trees": [{"xy": [round(x, 2), round(y, 2)], "trunk_radius_m": round(r, 3), "height_m": round(h, 2)}
                      for x, y, r, h in trees]}


def generate(config: dict, textured: bool = False):
    """(sdf, manifest, files, grids)."""
    grt.TEXTURES.update({"enabled": False, "px": 512, "tile_m": 2.0, "box_mesh_m": 1.5}, **(config.get("textures") or {}))
    if textured:
        grt.TEXTURES["enabled"] = True
    # own prefix: rough_terrain_textured installs tex_ika_ground / tex_ika_textures into the same models directory
    grt.TEX_PREFIX = TEX_PREFIX
    w = grt.World(config["friction_mu"])
    w.parts[0] = w.parts[0].replace(HEADER_NOTE, NATURAL_NOTE)
    w.ground(config.get("ground_size_m", 800.0))
    grids, terrains = {}, []
    for cfg in config["terrains"]:
        terrains.append(terrain(w, cfg, config["truth"], grids))
    manifest = {"revision": config["revision"], "status": config["status"],
                "evidence_source": config.get("evidence_source"), "truth": config["truth"], "terrains": terrains}
    if "world" in config:   # natural_terrain_2: its own world file and manifest
        manifest["world"] = f"{config['world']}.sdf"
    sdf, files = w.end(), w.files
    if grt.TEXTURES["enabled"]:
        sdf, files = grt.prefixed(sdf, files)
    return sdf, manifest, files, grids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config")
    parser.add_argument("out_dir")
    parser.add_argument("--textured", action="store_true", help="matte textures: natural_terrain_textured.sdf")
    args = parser.parse_args()
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    sdf, manifest, files, grids = generate(config, textured=args.textured)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    world = config.get("world", "natural_terrain")
    (out / (f"{world}_textured.sdf" if args.textured else f"{world}.sdf")).write_text(sdf, encoding="utf-8")
    if not args.textured:
        (out / f"{world}_manifest.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
        for name, g in grids.items():
            with open(out / f"natural_terrain_{name}.npz", "wb") as fh:
                np.savez_compressed(fh, **g)
    for rel, text in files.items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if grt.TEXTURES["enabled"]:
        grt.write_textures(out, grt.TEXTURES["px"])


if __name__ == "__main__":
    main()
