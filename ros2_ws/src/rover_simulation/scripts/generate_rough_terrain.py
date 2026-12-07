#!/usr/bin/env python3
"""Generate the MVP R16 rough-terrain test world and its ground-truth manifest.

Reads config/rough_terrain.yaml; writes
- <out>/rough_terrain.sdf: a Fortress world (entity name ika_survey_field, same
  physics/sensor systems as the canonical world) with real collision geometry:
  ramps, steps, stairs with an open side and a wall, a raised plateau with a pit,
  a trench and cliff edges plus an access ramp, and a seeded rock field;
- <out>/rough_terrain_manifest.yaml: every course's structures and hazards as
  world-frame polygons (pit/trench interiors, ramps with their angle, stair
  flights), and the spawn starts. Tests read it; nothing is copied by hand.

With --textured (R17 colour demo, 2026-12-07): the same world with matte procedural textures on every surface,
written as <out>/rough_terrain_textured.sdf. Its generated models carry the prefix TEX_PREFIX so both worlds
install side by side; the geometry and the manifest are identical. The test world stays untextured.

Deterministic: the same config gives byte-identical output. Simulation only.
"""

import argparse
import math
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import minimum_filter
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim_textures  # noqa: E402  (next to this script)

HEADER = """<?xml version="1.0"?>
<!--
  MVP R16 rough-terrain test world (simulation only), generated from
  rover_simulation/config/rough_terrain.yaml by scripts/generate_rough_terrain.py.
  Generic placeholder geometry, not a surveyed site. Entity name stays
  ika_survey_field so the spawn and target tools work unchanged.
-->
<sdf version="1.8">
  <world name="ika_survey_field">
    <physics name="4ms" type="ignored">
      <max_step_size>0.004</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>
    <plugin filename="ignition-gazebo-physics-system" name="ignition::gazebo::systems::Physics"/>
    <plugin filename="ignition-gazebo-user-commands-system" name="ignition::gazebo::systems::UserCommands"/>
    <plugin filename="ignition-gazebo-scene-broadcaster-system" name="ignition::gazebo::systems::SceneBroadcaster"/>
    <plugin filename="ignition-gazebo-sensors-system" name="ignition::gazebo::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>
    <plugin filename="ignition-gazebo-imu-system" name="ignition::gazebo::systems::Imu"/>
    <plugin filename="ignition-gazebo-navsat-system" name="ignition::gazebo::systems::NavSat"/>
    <spherical_coordinates>
      <surface_model>EARTH_WGS84</surface_model>
      <world_frame_orientation>ENU</world_frame_orientation>
      <latitude_deg>41.0082</latitude_deg>
      <longitude_deg>28.9784</longitude_deg>
      <elevation>30.0</elevation>
      <heading_deg>0.0</heading_deg>
    </spherical_coordinates>
    <scene>
      <ambient>0.6 0.6 0.6 1</ambient>
      <background>0.70 0.80 0.90 1</background>
      <shadows>true</shadows>
    </scene>
    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 20 0 0 0</pose>
      <diffuse>0.85 0.85 0.85 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.4 0.2 -0.9</direction>
    </light>
"""
FOOTER = "  </world>\n</sdf>\n"
COLORS = {"bark": "0.30 0.22 0.15", "leaves": "0.20 0.34 0.15", "ground": "0.55 0.52 0.45", "ramp": "0.50 0.45 0.38", "plateau": "0.47 0.42 0.35",
          "stair": "0.60 0.60 0.62", "wall": "0.45 0.45 0.50", "rock": "0.42 0.40 0.37", "step": "0.55 0.55 0.58",
          "soil": "0.50 0.44 0.36", "gravel": "0.58 0.56 0.52", "grass": "0.36 0.48 0.20", "mud": "0.38 0.31 0.24"}


TEXTURES = {"enabled": False, "px": 512, "tile_m": 2.0}  # set from config["textures"] in generate()


def material(color: str) -> str:
    """Visual material of a world colour: a matte texture (sim_textures, R17 2026-12-07) or the flat colour."""
    if TEXTURES["enabled"]:
        return sim_textures.material_xml(color)
    rgb = COLORS[color]
    return f"<material><ambient>{rgb} 1</ambient><diffuse>{rgb} 1</diffuse></material>"


def uv(x, y):
    """Planar texture coordinates of a world (or model-frame) point: one texture tile per tile_m."""
    t = TEXTURES["tile_m"]
    return x / t, y / t


MOUNTAIN = "ika_rough_mountain"
MODEL_CONFIG = """<?xml version="1.0"?>
<model>
  <name>{name}</name>
  <version>1.0</version>
  <sdf version="1.8">model.sdf</sdf>
  <description>Simulation-only rough-terrain mountain (rover_simulation/config/rough_terrain.yaml).</description>
</model>
"""


class World:
    def __init__(self, mu: float):
        self.parts = [HEADER]
        self.files = {}        # relative path -> text (extra model files)
        self.mu = mu
        self.count = 0
        self.structures = []   # traversable raised surfaces (for reference)
        self.hazards = []      # ground-truth hazard polygons

    def friction(self):
        return f"<surface><friction><ode><mu>{self.mu}</mu><mu2>{self.mu}</mu2></ode></friction></surface>"

    def box(self, name, xyz, rpy, size, color):
        self.count += 1
        x, y, z = xyz
        r, p, w = rpy
        geo = f"<geometry><box><size>{size[0]:.4f} {size[1]:.4f} {size[2]:.4f}</size></box></geometry>"
        self.parts.append(
            f"    <model name=\"{name}\"><static>true</static>"
            f"<pose>{x:.4f} {y:.4f} {z:.4f} {r:.5f} {p:.5f} {w:.5f}</pose><link name=\"link\">"
            f"<collision name=\"collision\">{geo}{self.friction()}</collision>"
            f"<visual name=\"visual\">{self.box_visual(name, xyz, size, geo)}{material(color)}"
            f"</visual></link></model>\n")

    def box_visual(self, name, xyz, size, geo):
        """A box's visual geometry. Textured and larger than TEXTURES['box_mesh_m']: the same box as a mesh with
        texture coordinates in metres (a <box> stretches one texture over each face: 18 m of plateau per texture).
        Coordinates are offset by the box position, so neighbouring boxes continue the pattern."""
        if not TEXTURES["enabled"] or max(size) <= TEXTURES.get("box_mesh_m", 1.5):
            return geo
        h = np.asarray(size, float) / 2.0
        off = np.asarray(xyz, float)
        lines = [f"o {name}"]
        faces, k = [], 0
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for sign in (-1.0, 1.0):
                quad = []
                for ua, ub in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    c = np.zeros(3)
                    c[axis], c[a], c[b] = sign * h[axis], ua * h[a], ub * h[b]
                    quad.append(c)
                nrm = np.zeros(3)
                nrm[axis] = sign
                if np.dot(np.cross(quad[1] - quad[0], quad[2] - quad[0]), nrm) < 0:
                    quad = quad[::-1]                       # counter-clockwise seen from outside
                for c in quad:
                    lines.append(f"v {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}")
                    lines.append("vt {:.4f} {:.4f}".format(*uv(c[a] + off[a], c[b] + off[b])))
                lines.append(f"vn {nrm[0]:.0f} {nrm[1]:.0f} {nrm[2]:.0f}")
                k += 1
                i0 = 4 * (k - 1) + 1
                faces.append(f"f {i0}/{i0}/{k} {i0 + 1}/{i0 + 1}/{k} {i0 + 2}/{i0 + 2}/{k}")
                faces.append(f"f {i0}/{i0}/{k} {i0 + 2}/{i0 + 2}/{k} {i0 + 3}/{i0 + 3}/{k}")
        self.files[f"models/ika_box_visuals/meshes/{name}.obj"] = "\n".join(lines + faces) + "\n"
        self.files["models/ika_box_visuals/model.config"] = MODEL_CONFIG.format(name="ika_box_visuals")
        return f"<geometry><mesh><uri>model://ika_box_visuals/meshes/{name}.obj</uri></mesh></geometry>"

    def ground(self, size_m=200.0):
        """Flat ground plane; its visual must cover every course (the GPU LiDAR sees visuals only)."""
        self.parts.append(
            "    <model name=\"ground_plane\"><static>true</static><link name=\"link\">"
            f"<collision name=\"collision\"><geometry><plane><normal>0 0 1</normal><size>{size_m:g} {size_m:g}</size></plane>"
            f"</geometry>{self.friction()}</collision>"
            f"<visual name=\"visual\">{self.ground_visual(size_m)}{material('ground')}</visual>"
            "</link></model>\n")

    def ground_visual(self, size_m):
        """The ground's visual geometry. Textured: the same z = 0 square as a mesh with tiled texture coordinates
        (a <plane>'s texture spans the whole plane, 800 m per texture), split into cells so no triangle is huge."""
        if not TEXTURES["enabled"]:
            return f"<geometry><plane><normal>0 0 1</normal><size>{size_m:g} {size_m:g}</size></plane></geometry>"
        n, h = 32, size_m / 2.0
        xs = np.linspace(-h, h, n + 1)
        lines = ["o ika_ground"]
        lines += [f"v {x:.3f} {y:.3f} 0" for y in xs for x in xs]
        lines += ["vt {:.4f} {:.4f}".format(*uv(x, y)) for y in xs for x in xs]
        lines.append("vn 0 0 1")
        for i in range(n):
            for j in range(n):
                a = i * (n + 1) + j + 1
                b, c, d = a + 1, a + n + 1, a + n + 2
                lines.append(f"f {a}/{a}/1 {b}/{b}/1 {d}/{d}/1")
                lines.append(f"f {a}/{a}/1 {d}/{d}/1 {c}/{c}/1")
        self.files["models/ika_ground/meshes/ika_ground.obj"] = "\n".join(lines) + "\n"
        self.files["models/ika_ground/model.config"] = MODEL_CONFIG.format(name="ika_ground")
        return "<geometry><mesh><uri>model://ika_ground/meshes/ika_ground.obj</uri></mesh></geometry>"

    def ramp(self, name, x_low, y, z_low, rise, theta, width, ascending=True, thick=None, bury=0.3):
        """Solid wedge-like slab whose top face goes from (x_low, z_low) up (or down, ascending=False)
        by rise over rise/tan(theta) along +x. Returns the x where it ends. The slab is thick enough
        that its underside meets the ground everywhere: a thin slab left a hollow under the high end
        and the LiDAR saw the ground beneath the ramp (EXP_TERRAIN_003 r2: ramp cells 'obstacle')."""
        run = rise / math.tan(theta)
        c, s = math.cos(theta), math.sin(theta)
        if thick is None:
            thick = (rise + z_low) * c + 0.3
        if ascending:
            a, b, n, pitch = (x_low - bury * c, z_low - bury * s), (x_low + run, z_low + rise), (-s, c), -theta
        else:
            a, b, n, pitch = (x_low, z_low + rise), (x_low + run + bury * c, z_low - bury * s), (s, c), theta
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        length = rise / s + bury
        self.box(name, (mx - n[0] * thick / 2, y, mz - n[1] * thick / 2), (0, pitch, 0), (length, width, thick), "ramp")
        return x_low + run

    def cylinder(self, name, xyz, radius, length, color, collide=True):
        self.count += 1
        geo = f"<geometry><cylinder><radius>{radius:.4f}</radius><length>{length:.4f}</length></cylinder></geometry>"
        col = f"<collision name=\"collision\">{geo}{self.friction()}</collision>" if collide else ""
        self.parts.append(
            f"    <model name=\"{name}\"><static>true</static><pose>{xyz[0]:.4f} {xyz[1]:.4f} {xyz[2]:.4f} 0 0 0</pose>"
            f"<link name=\"link\">{col}<visual name=\"visual\">{geo}{material(color)}"
            f"</visual></link></model>\n")

    def sphere_visual(self, name, xyz, radius, color):
        self.parts.append(
            f"    <model name=\"{name}\"><static>true</static><pose>{xyz[0]:.4f} {xyz[1]:.4f} {xyz[2]:.4f} 0 0 0</pose>"
            f"<link name=\"link\"><visual name=\"visual\"><geometry><sphere><radius>{radius:.4f}</radius></sphere>"
            f"</geometry>{material(color)}</visual>"
            f"</link></model>\n")

    def end(self):
        self.parts.append(FOOTER)
        return "".join(self.parts)


def rect(x0, x1, y0, y1):
    return [[round(x0, 4), round(y0, 4)], [round(x1, 4), round(y0, 4)], [round(x1, 4), round(y1, 4)],
            [round(x0, 4), round(y1, 4)]]


def slopes(w: World, cfg):
    ox, oy = cfg["origin"]
    h, width, plat = cfg["height_m"], cfg["lane_width_m"], cfg["platform_m"]
    angles = cfg["angles_deg"]
    for k, deg in enumerate(angles):
        y = oy + (k - (len(angles) - 1) / 2) * cfg["lane_spacing_m"]
        th = math.radians(deg)
        x_top = w.ramp(f"slope_{deg}_up", ox, y, 0.0, h, th, width)
        w.box(f"slope_{deg}_top", (x_top + plat / 2, y, h / 2), (0, 0, 0), (plat, width, h), "plateau")
        x_end = w.ramp(f"slope_{deg}_down", x_top + plat, y, 0.0, h, th, width, ascending=False)
        w.structures.append({"id": f"slope_{deg}", "kind": "ramp_lane", "deg": deg, "height_m": h,
                             "polygon": rect(ox, x_end, y - width / 2, y + width / 2),
                             "x_up": [ox, round(x_top, 4)], "x_top": [round(x_top, 4), round(x_top + plat, 4)],
                             "x_down": [round(x_top + plat, 4), round(x_end, 4)], "y": y})


def steps(w: World, cfg):
    ox, oy = cfg["origin"]
    heights = cfg["heights_m"]
    for k, h in enumerate(heights):
        y = oy + (k - (len(heights) - 1) / 2) * cfg["lane_spacing_m"]
        L, width = cfg["length_m"], cfg["lane_width_m"]
        w.box(f"step_{int(round(h * 100))}", (ox + L / 2, y, h / 2), (0, 0, 0), (L, width, h), "step")
        w.structures.append({"id": f"step_{int(round(h * 100))}", "kind": "step", "height_m": h, "y": y,
                             "polygon": rect(ox, ox + L, y - width / 2, y + width / 2)})


def stairs(w: World, cfg):
    ox, oy = cfg["origin"]
    width, landing, wall_h = cfg["width_m"], cfg["landing_m"], cfg["wall_height_m"]
    for k, flight in enumerate(cfg["flights"]):
        y = oy + k * cfg["lane_spacing_m"]
        rise, tread, n = flight["rise_m"], flight["tread_m"], flight["steps"]
        top = rise * n
        for i in range(n):
            hz = rise * (i + 1)
            w.box(f"stair{k}_up_{i}", (ox + tread * i + tread / 2, y, hz / 2), (0, 0, 0), (tread, width, hz), "stair")
        x_land = ox + tread * n
        w.box(f"stair{k}_landing", (x_land + landing / 2, y, top / 2), (0, 0, 0), (landing, width, top), "stair")
        x_down = x_land + landing
        for i in range(n - 1):
            hz = top - rise * (i + 1)
            w.box(f"stair{k}_down_{i}", (x_down + tread * i + tread / 2, y, hz / 2), (0, 0, 0), (tread, width, hz),
                  "stair")
        x_end = x_down + tread * n
        # Wall on +y along the whole stair; -y is open (a drop of up to `top` beside the flight).
        wall_len = x_end - ox
        w.box(f"stair{k}_wall", (ox + wall_len / 2, y + width / 2 + 0.1, (top + wall_h) / 2), (0, 0, 0),
              (wall_len, 0.2, top + wall_h), "wall")
        w.structures.append({"id": f"stair_{k}", "kind": "stair", "rise_m": rise, "tread_m": tread, "steps": n,
                             "deg": round(math.degrees(math.atan2(rise, tread)), 1), "top_m": round(top, 4),
                             "polygon": rect(ox, x_end, y - width / 2, y + width / 2),
                             "x_landing": [round(x_land, 4), round(x_down, 4)], "y": y, "open_side": "-y"})
        w.hazards.append({"id": f"stair_{k}_open_side", "kind": "stair_open_side", "drop_m": round(top, 4),
                          "polygon": rect(ox + tread, x_end - tread, y - width / 2 - 1.0, y - width / 2)})


def plateau(w: World, cfg):
    ox, oy = cfg["origin"]
    sx, sy = cfg["size_m"]
    h, tile = cfg["height_m"], cfg["tile_m"]
    x0, y0 = ox - sx / 2, oy - sy / 2
    nx, ny = int(round(sx / tile)), int(round(sy / tile))
    pit, trench = cfg["pit"], cfg["trench"]
    px0, px1 = pit["center"][0] - pit["size_m"][0] / 2, pit["center"][0] + pit["size_m"][0] / 2
    py0, py1 = pit["center"][1] - pit["size_m"][1] / 2, pit["center"][1] + pit["size_m"][1] / 2
    tx0, tx1 = trench["x_m"] - trench["width_m"] / 2, trench["x_m"] + trench["width_m"] / 2
    ty0, ty1 = trench["y_from_m"], trench["y_to_m"]

    for edge, base in ((px0, x0), (px1, x0), (tx0, x0), (tx1, x0), (py0, y0), (py1, y0), (ty0, y0), (ty1, y0)):
        if abs((edge - base) / tile - round((edge - base) / tile)) > 1e-6:
            raise ValueError(f"plateau hole edge {edge} is not on the {tile} m tile grid")

    def hole(cx, cy):
        return (px0 < cx < px1 and py0 < cy < py1) or (tx0 < cx < tx1 and ty0 < cy < ty1)

    # Row runs of solid tiles, then vertically merged runs: few large boxes and no seam under most of
    # the top (EXP_TERRAIN_002 r10: 1 m strips gave ~10 % of the scans a 0.1-0.3 m low tail).
    rows = []
    for j in range(ny):
        cy = y0 + (j + 0.5) * tile
        runs, i = [], 0
        while i < nx:
            if hole(x0 + (i + 0.5) * tile, cy):
                i += 1
                continue
            start = i
            while i < nx and not hole(x0 + (i + 0.5) * tile, cy):
                i += 1
            runs.append((start, i))
        rows.append(runs)
    j = 0
    while j < ny:
        k = j
        while k + 1 < ny and rows[k + 1] == rows[j]:
            k += 1
        for start, stop in rows[j]:
            run_x, run_y = (stop - start) * tile, (k - j + 1) * tile
            w.box(f"plateau_{j}_{start}", (x0 + start * tile + run_x / 2, y0 + j * tile + run_y / 2, h / 2), (0, 0, 0),
                  (run_x, run_y, h), "plateau")
        j = k + 1
    ramp_cfg = cfg["access_ramp"]
    assert ramp_cfg["side"] == "east"
    x_end = w.ramp("plateau_access", x0 + sx, ramp_cfg["center_y_m"], 0.0, h, math.radians(ramp_cfg["deg"]),
                   ramp_cfg["width_m"], ascending=False)
    w.structures.append({"id": "plateau", "kind": "plateau", "height_m": h, "polygon": rect(x0, x0 + sx, y0, y0 + sy)})
    w.structures.append({"id": "plateau_access", "kind": "ramp", "deg": ramp_cfg["deg"],
                         "polygon": rect(x0 + sx, x_end, ramp_cfg["center_y_m"] - ramp_cfg["width_m"] / 2,
                                         ramp_cfg["center_y_m"] + ramp_cfg["width_m"] / 2)})
    w.hazards.append({"id": "plateau_pit", "kind": "pit", "depth_m": h, "polygon": rect(px0, px1, py0, py1)})
    w.hazards.append({"id": "plateau_trench", "kind": "trench", "depth_m": h, "polygon": rect(tx0, tx1, ty0, ty1)})
    w.hazards.append({"id": "plateau_cliff", "kind": "cliff_edge", "drop_m": h,
                      "polygon": rect(x0, x0 + sx, y0, y0 + sy), "note": "leaving this polygon off the access ramp "
                      "while on top is a fall"})


def rocks(w: World, cfg):
    ox, oy = cfg["origin"]
    sx, sy = cfg["size_m"]
    rng = np.random.default_rng(cfg["seed"])
    lo, hi = cfg["size_range_m"]
    corridor = cfg["keep_clear_corridor_m"] / 2
    placed = 0
    while placed < cfg["count"]:
        x = ox + rng.uniform(-sx / 2, sx / 2)
        y = oy + rng.uniform(-sy / 2, sy / 2)
        size = rng.uniform(lo, hi)
        yaw = rng.uniform(0, math.pi)
        if abs(y - oy) < corridor + size:
            continue
        h = size * rng.uniform(0.4, 0.8)
        w.box(f"rock_{placed}", (x, y, h / 2), (0, 0, yaw), (size, size * rng.uniform(0.6, 1.0), h), "rock")
        placed += 1
    w.structures.append({"id": "rocks", "kind": "rock_field", "polygon": rect(ox - sx / 2, ox + sx / 2, oy - sy / 2,
                                                                                oy + sy / 2),
                         "corridor_y": [oy - corridor, oy + corridor]})


def mountain_heights(cfg):
    """Seeded smooth hills + a ridge, tapered to 0 at the border. Returns (xs, ys, Z) world grid."""
    ox, oy = cfg["origin"]
    half = cfg["size_m"] / 2
    n = int(round(cfg["size_m"] / cfg["grid_m"])) + 1
    xs = np.linspace(ox - half, ox + half, n)
    ys = np.linspace(oy - half, oy + half, n)
    X, Y = np.meshgrid(xs, ys)
    rng = np.random.default_rng(cfg["seed"])
    Z = np.zeros_like(X)
    hills = cfg["hills"]
    for _ in range(hills["count"]):
        cx, cy = rng.uniform(ox - half * 0.6, ox + half * 0.6), rng.uniform(oy - half * 0.6, oy + half * 0.6)
        h, s = rng.uniform(*hills["height_m"]), rng.uniform(*hills["sigma_m"])
        Z += h * np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * s * s))
    r = cfg["ridge"]
    (ax, ay), (bx, by) = r["from"], r["to"]
    abx, aby = bx - ax, by - ay
    t = np.clip(((X - ax) * abx + (Y - ay) * aby) / (abx * abx + aby * aby), 0, 1)
    d2 = (X - (ax + t * abx)) ** 2 + (Y - (ay + t * aby)) ** 2
    Z += r["height_m"] * np.exp(-d2 / (2 * r["sigma_m"] ** 2))
    edge = np.minimum.reduce([X - xs[0], xs[-1] - X, Y - ys[0], ys[-1] - Y])
    taper = np.clip(edge / cfg["edge_taper_m"], 0, 1)
    Z *= taper * taper * (3 - 2 * taper)   # smoothstep to 0 at the border
    return xs, ys, Z


def heightfield(w: World, model: str, xs, ys, Z, color: str, mu=None):
    """A static triangle-mesh surface (OBJ with vertex normals) as its own model; returns (gx, gy)."""
    step = xs[1] - xs[0]
    gy, gx = np.gradient(Z, step)
    norm = np.sqrt(gx * gx + gy * gy + 1.0)
    nx, ny = len(xs), len(ys)
    lines = [f"o {'mountain' if model == MOUNTAIN else model}"]
    for i in range(ny):
        for j in range(nx):
            lines.append(f"v {xs[j]:.3f} {ys[i]:.3f} {Z[i, j]:.4f}")
    for i in range(ny):
        for j in range(nx):
            lines.append(f"vn {-gx[i, j] / norm[i, j]:.5f} {-gy[i, j] / norm[i, j]:.5f} {1 / norm[i, j]:.5f}")
    tex = TEXTURES["enabled"]
    if tex:
        lines += ["vt {:.4f} {:.4f}".format(*uv(xs[j], ys[i])) for i in range(ny) for j in range(nx)]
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
    mesh = "mountain.obj" if model == MOUNTAIN else f"{model}.obj"
    geo = f"<geometry><mesh><uri>model://{model}/meshes/{mesh}</uri></mesh></geometry>"
    friction = w.friction() if mu is None else World(mu).friction()
    w.files[f"models/{model}/meshes/{mesh}"] = "\n".join(lines) + "\n"
    w.files[f"models/{model}/model.config"] = MODEL_CONFIG.format(name=model)
    w.files[f"models/{model}/model.sdf"] = (
        f"<?xml version=\"1.0\"?>\n<sdf version=\"1.8\"><model name=\"{model}\"><static>true</static>"
        f"<link name=\"link\"><collision name=\"collision\">{geo}{friction}</collision>"
        f"<visual name=\"visual\">{geo}{material(color)}"
        f"</visual></link></model></sdf>\n")
    return gx, gy


def rot_xyz(roll: float, pitch: float, yaw: float) -> np.ndarray:
    """SDF pose rotation (fixed-axis roll, pitch, yaw): Rz @ Ry @ Rx."""
    cr, sr, cp, sp, cy, sy = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)
    return (np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
            @ np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]]))


def dome_triangles(a: float, b: float, c: float, x: float, y: float, yaw: float, sink: float = 0.01,
                   n_az: int = 8, n_el: int = 3) -> np.ndarray:
    """A half-buried rounded stone: the upper half of an ellipsoid (semi-axes a, b along its yaw, height c)
    on the ground at (x, y), its rim sink below the ground. Smooth contact normals: static boxes with
    vertical faces jammed the TrackedVehicle tracks (contact normal against the motion, no drive), the
    rover stood still for minutes on 2-6 cm gravel with full track command (EXP_ROBUST_003 explore)."""
    az = np.linspace(0, 2 * math.pi, n_az, endpoint=False)
    rings = []
    for el in np.linspace(0, math.pi / 2, n_el + 1)[:-1]:
        rings.append(np.stack([a * math.cos(el) * np.cos(az), b * math.cos(el) * np.sin(az),
                               np.full(n_az, c * math.sin(el))], axis=1))
    rings[0][:, 2] = -sink
    top = np.array([0.0, 0.0, c])
    tris = []
    for lo, hi in zip(rings[:-1], rings[1:]):
        for i in range(n_az):
            j = (i + 1) % n_az
            tris += [[lo[i], lo[j], hi[i]], [lo[j], hi[j], hi[i]]]
    for i in range(n_az):
        tris.append([rings[-1][i], rings[-1][(i + 1) % n_az], top])
    rot = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
    return np.asarray(tris) @ rot.T + [x, y, 0.0]


def prism_triangles(radius: float, length: float, pose) -> np.ndarray:
    """(6, 3, 3) side triangles of a triangular prism (a thin blade) along z, centred at `pose`."""
    ang = np.array([0.0, 2 * math.pi / 3, 4 * math.pi / 3])
    ring = np.stack([radius * np.cos(ang), radius * np.sin(ang), np.zeros(3)], axis=1)
    lo, hi = ring - [0, 0, length / 2], ring + [0, 0, length / 2]
    tris = []
    for i in range(3):
        j = (i + 1) % 3
        tris += [[lo[i], lo[j], hi[i]], [lo[j], hi[j], hi[i]]]
    return np.asarray(tris) @ rot_xyz(*pose[3:]).T + np.asarray(pose[:3])


def mesh_model(w: World, model: str, tris: np.ndarray, color: str, collision: bool, mu=None):
    """A static model of one triangle-soup OBJ mesh (flat face normals). One mesh renders and collides
    far faster than many small shapes: 2016 blade cylinders and 720 stone boxes as separate shapes cut
    the real-time factor of the whole world from ~0.44 to 0.13 (R18, 2026-11-30)."""
    v = tris.reshape(-1, 3)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    lines = [f"o {model}"] + [f"v {x:.4f} {y:.4f} {z:.4f}" for x, y, z in v]
    lines += [f"vn {x:.4f} {y:.4f} {z:.4f}" for x, y, z in n]
    if TEXTURES["enabled"]:
        # planar texture coordinates from the dominant axis of each face's normal (blades are vertical)
        ax = np.argmax(np.abs(n), axis=1)
        for k, t in enumerate(tris):
            i0, i1 = [(1, 2), (0, 2), (0, 1)][ax[k]]
            lines += ["vt {:.4f} {:.4f}".format(*uv(p[i0], p[i1])) for p in t]
        lines += [f"f {3 * k + 1}/{3 * k + 1}/{k + 1} {3 * k + 2}/{3 * k + 2}/{k + 1} {3 * k + 3}/{3 * k + 3}/{k + 1}"
                  for k in range(len(tris))]
    else:
        lines += [f"f {3 * k + 1}//{k + 1} {3 * k + 2}//{k + 1} {3 * k + 3}//{k + 1}" for k in range(len(tris))]
    geo = f"<geometry><mesh><uri>model://{model}/meshes/{model}.obj</uri></mesh></geometry>"
    friction = w.friction() if mu is None else World(mu).friction()
    w.files[f"models/{model}/meshes/{model}.obj"] = "\n".join(lines) + "\n"
    w.files[f"models/{model}/model.config"] = MODEL_CONFIG.format(name=model)
    w.files[f"models/{model}/model.sdf"] = (
        f"<?xml version=\"1.0\"?>\n<sdf version=\"1.8\"><model name=\"{model}\"><static>true</static><link name=\"link\">"
        + (f"<collision name=\"collision\">{geo}{friction}</collision>" if collision else "")
        + f"<visual name=\"visual\">{geo}{material(color)}"
        f"</visual></link></model></sdf>\n")


def mountain(w: World, cfg):
    xs, ys, Z = mountain_heights(cfg)
    step = xs[1] - xs[0]
    n = len(xs)
    gx, gy = heightfield(w, MOUNTAIN, xs, ys, Z, "plateau")
    w.parts.append(f"    <include><uri>model://{MOUNTAIN}</uri><name>mountain</name></include>\n")
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    half = cfg["size_m"] / 2
    ox, oy = cfg["origin"]
    w.structures.append({"id": "mountain", "kind": "mountain", "polygon": rect(ox - half, ox + half, oy - half, oy + half),
                         "max_height_m": round(float(Z.max()), 3), "max_slope_deg": round(float(slope.max()), 1),
                         "share_above_20_deg": round(float((slope > 20).mean()), 3),
                         "share_above_30_deg": round(float((slope > 30).mean()), 3),
                         "grid": {"x0": round(float(xs[0]), 3), "y0": round(float(ys[0]), 3), "step_m": round(float(step), 3),
                                  "n": n, "heights_m": [[round(float(v), 3) for v in row] for row in Z]}})


def micro_relief_heights(cfg, x0, x1, y0, y1):
    """Seeded rough soil: per [wavelength, amplitude] scale, six random-direction plane waves (normalised
    to that amplitude), summed; lifted to >= 0, tapered to the ground at the border and sunk sink_m so
    no surface lies coplanar with the ground plane (EXP_TERRAIN_004 mesh-border lesson)."""
    g = cfg["grid_m"]
    xs = np.arange(x0, x1 + g / 2, g)
    ys = np.arange(y0, y1 + g / 2, g)
    X, Y = np.meshgrid(xs, ys)
    rng = np.random.default_rng(cfg["seed"])
    Z = np.zeros_like(X)
    for wavelength, amplitude in cfg["waves"]:
        part = np.zeros_like(X)
        for _ in range(6):
            a = rng.uniform(0, math.pi)
            part += np.sin(2 * math.pi / wavelength * (X * math.cos(a) + Y * math.sin(a)) + rng.uniform(0, 2 * math.pi))
        Z += amplitude * part / np.abs(part).max()
    edge = np.minimum.reduce([X - xs[0], xs[-1] - X, Y - ys[0], ys[-1] - Y])
    taper = np.clip(edge / cfg["edge_taper_m"], 0, 1)
    return xs, ys, taper * taper * (3 - 2 * taper) * (Z - Z.min()) - cfg["sink_m"]


def rough_field(w: World, cfg):
    """R18.3 Z1 + Z2 lane along +x from origin (lane centre, west end): micro-relief soil, a gap, then
    gravel (small static half-buried rounded stones in one mesh). Simulation placeholders, not a site survey."""
    ox, oy = cfg["origin"]
    half = cfg["lane_width_m"] / 2
    mr, gr = cfg["micro_relief"], cfg["gravel"]
    x1 = ox + mr["length_m"]
    xs, ys, Z = micro_relief_heights(mr, ox, x1, oy - half, oy + half)
    gx, gy = heightfield(w, "ika_micro_relief", xs, ys, Z, "soil")
    w.parts.append("    <include><uri>model://ika_micro_relief</uri><name>micro_relief</name></include>\n")
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    w.structures.append({"id": "micro_relief", "kind": "micro_relief", "polygon": rect(ox, x1, oy - half, oy + half),
                         "edge_taper_m": mr["edge_taper_m"], "peak_to_peak_m": round(float(Z.max() - Z.min()), 3),
                         "max_slope_deg": round(float(slope.max()), 1)})
    g0 = x1 + cfg["gap_m"]
    g1 = g0 + gr["length_m"]
    rng = np.random.default_rng(gr["seed"])
    n = int(round(gr["density_per_m2"] * gr["length_m"] * cfg["lane_width_m"]))
    tris = []
    for _ in range(n):
        st = rng.uniform(*gr["size_m"])
        x, y = rng.uniform(g0, g1), rng.uniform(oy - half, oy + half)
        width, height = st * rng.uniform(0.6, 1.0), st * rng.uniform(0.4, 0.7)
        rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)       # former box tilt: drawn to keep the seed stream
        yaw = rng.uniform(0, math.pi)
        tris.append(dome_triangles(st / 2, width / 2, st * 0.15 + height / 2, x, y, yaw))
    mesh_model(w, "ika_gravel", np.concatenate(tris), "gravel", collision=True)
    w.parts.append("    <include><uri>model://ika_gravel</uri><name>gravel_patch</name></include>\n")
    w.structures.append({"id": "gravel", "kind": "gravel", "polygon": rect(g0, g1, oy - half, oy + half),
                         "stones": n, "size_m": gr["size_m"]})
    gx_end = g1 + cfg["goal_beyond_m"]
    w.structures.append({"id": "rough_field_goal", "kind": "goal", "xy": [round(gx_end, 3), oy],
                         "polygon": rect(g1, gx_end + 1.0, oy - half, oy + half)})


def grass_field(w: World, cfg):
    """R18.4 Z3: a grass lane. Tufts of thin blades as visuals only (no collision): the GPU LiDAR sees
    them, the tracks drive through. Gazebo cannot bend or part grass; this only approximates the
    returns of a porous cover. Simulation placeholders."""
    ox, oy = cfg["origin"]
    half = cfg["lane_width_m"] / 2
    x1 = ox + cfg["length_m"]
    rng = np.random.default_rng(cfg["seed"])
    n = int(round(cfg["tufts_per_m2"] * cfg["length_m"] * cfg["lane_width_m"]))
    tris = []
    for _ in range(n):
        tx, ty = rng.uniform(ox, x1), rng.uniform(oy - half, oy + half)
        h = rng.uniform(*cfg["height_m"])
        for _ in range(cfg["blades_per_tuft"]):
            bx, by = tx + rng.normal(0, cfg["tuft_radius_m"]), ty + rng.normal(0, cfg["tuft_radius_m"])
            bh = h * rng.uniform(0.6, 1.0)
            lean_r, lean_p = rng.normal(0, 0.15), rng.normal(0, 0.15)
            tris.append(prism_triangles(cfg["blade_radius_m"], bh, (bx, by, bh / 2, lean_r, lean_p, 0.0)))
    mesh_model(w, "ika_grass", np.concatenate(tris), "grass", collision=False)
    w.parts.append("    <include><uri>model://ika_grass</uri><name>grass_patch</name></include>\n")
    w.structures.append({"id": "grass", "kind": "grass", "polygon": rect(ox, x1, oy - half, oy + half),
                         "tufts": n, "height_m": cfg["height_m"], "collision": False})
    gx_end = x1 + cfg["goal_beyond_m"]
    w.structures.append({"id": "grass_field_goal", "kind": "goal", "xy": [round(gx_end, 3), oy],
                         "polygon": rect(x1, gx_end + 1.0, oy - half, oy + half)})


def tall_grass_field(w: World, cfg, name="tall_grass"):
    """V2 (docs/15_research/VEGETATION_TRAVERSABILITY.md): tall, dense grass (visual only, the tracks drive
    through) with rigid stakes hidden in it (collision cylinders). The rover must be able to cross the grass
    and must still treat every stake as an obstacle. Gazebo cannot bend grass; simulation placeholders.
    name: the lane's model/structure prefix (also used for the low grass lane, EXP_VEG_002)."""
    ox, oy = cfg["origin"]
    half = cfg["lane_width_m"] / 2
    x1 = ox + cfg["length_m"]
    rng = np.random.default_rng(cfg["seed"])
    n = int(round(cfg["tufts_per_m2"] * cfg["length_m"] * cfg["lane_width_m"]))
    tris = []
    for _ in range(n):
        tx, ty = rng.uniform(ox, x1), rng.uniform(oy - half, oy + half)
        h = rng.uniform(*cfg["height_m"])
        for _ in range(cfg["blades_per_tuft"]):
            bx, by = tx + rng.normal(0, cfg["tuft_radius_m"]), ty + rng.normal(0, cfg["tuft_radius_m"])
            bh = h * rng.uniform(0.6, 1.0)
            lean_r, lean_p = rng.normal(0, 0.2), rng.normal(0, 0.2)
            tris.append(prism_triangles(cfg["blade_radius_m"], bh, (bx, by, bh / 2, lean_r, lean_p, 0.0)))
    mesh_model(w, f"ika_{name}", np.concatenate(tris), "grass", collision=False)
    w.parts.append(f"    <include><uri>model://ika_{name}</uri><name>{name}_patch</name></include>\n")
    w.structures.append({"id": name, "kind": name, "polygon": rect(ox, x1, oy - half, oy + half),
                         "tufts": n, "height_m": cfg["height_m"], "collision": False})
    st = cfg["stakes"]
    srng = np.random.default_rng(cfg["seed"] + 1)
    for k, (sx, sy) in enumerate(st["xy"]):
        r = float(srng.uniform(*st["radius_m"]))
        h = float(srng.uniform(*st["height_m"]))
        w.cylinder(f"{name}_stake_{k}", (sx, sy, h / 2), r, h, "bark")
        w.hazards.append({"id": f"{name}_stake_{k}", "kind": "stake", "xy": [sx, sy], "radius_m": round(r, 4),
                          "height_m": round(h, 3), "polygon": rect(sx - r, sx + r, sy - r, sy + r)})
    gx_end = x1 + cfg["goal_beyond_m"]
    w.structures.append({"id": f"{name}_field_goal", "kind": "goal", "xy": [round(gx_end, 3), oy],
                         "polygon": rect(x1, gx_end + 1.0, oy - half, oy + half)})
    enc = cfg.get("enclosure")
    if enc:
        # Low walls around the lane, the start and the goal: going round the grass is impossible, the only way
        # to the goal is through it (in a real meadow the grass is wider than any detour).
        ex0, ex1 = ox - enc["west_m"], gx_end + enc["east_m"]
        ey0, ey1 = oy - half - enc["side_gap_m"], oy + half + enc["side_gap_m"]
        t, h = enc["thickness_m"], enc["height_m"]
        for side, cx, cy, sx, sy in (("s", (ex0 + ex1) / 2, ey0 - t / 2, ex1 - ex0 + 2 * t, t),
                                     ("n", (ex0 + ex1) / 2, ey1 + t / 2, ex1 - ex0 + 2 * t, t),
                                     ("w", ex0 - t / 2, (ey0 + ey1) / 2, t, ey1 - ey0),
                                     ("e", ex1 + t / 2, (ey0 + ey1) / 2, t, ey1 - ey0)):
            w.box(f"{name}_wall_{side}", (cx, cy, h / 2), (0.0, 0.0, 0.0), (sx, sy, h), "wall")
        w.structures.append({"id": f"{name}_enclosure", "kind": "enclosure", "height_m": h,
                             "polygon": rect(ex0 - t, ex1 + t, ey0 - t, ey1 + t)})


def ditch_field(w: World, cfg):
    """EXP_TERRAIN_009 (Oğuzhan 2026-12-03: "çukuru da aynı şekilde", as far as the rover can): a raised deck lane
    (access ramp up from the ground) cut by a narrow trench the 1.3 m tracks bridge and by a dip with sloped walls
    the rover drives down into and up out of. Both reach the ground plane (deck height deep). The deck ends in a
    drop-off beyond the goal, the dip is walled at its sides (no way in from the ground): the only way to the goal
    is across the trench and through the dip. Simulation placeholders, not a vehicle capability claim."""
    ox, oy = cfg["origin"]
    h, width = cfg["deck_height_m"], cfg["lane_width_m"]
    half = width / 2
    x = w.ramp("ditch_access", ox, oy, 0.0, h, math.radians(cfg["access_ramp_deg"]), width)
    w.structures.append({"id": "ditch_access", "kind": "ramp", "deg": cfg["access_ramp_deg"],
                         "polygon": rect(ox, x, oy - half, oy + half)})
    a1 = x + cfg["deck_a_m"]
    w.box("ditch_deck_a", ((x + a1) / 2, oy, h / 2), (0, 0, 0), (a1 - x, width, h), "plateau")
    t1 = a1 + cfg["trench_width_m"]
    w.hazards.append({"id": "ditch_trench", "kind": "narrow_trench", "depth_m": h, "width_m": cfg["trench_width_m"],
                      "polygon": rect(a1, t1, oy - half, oy + half)})
    w.structures.append({"id": "ditch_trench", "kind": "ditch_trench", "polygon": rect(a1, t1, oy - half, oy + half)})
    b1 = t1 + cfg["deck_b_m"]
    w.box("ditch_deck_b", ((t1 + b1) / 2, oy, h / 2), (0, 0, 0), (b1 - t1, width, h), "plateau")
    dip = cfg["dip"]
    theta = math.radians(dip["deg"])
    run = h / math.tan(theta)
    # down: the slab's top face falls from deck height at b1 to the ground; up: rises from the bottom back to the deck
    w.ramp("ditch_dip_down", b1, oy, 0.0, h, theta, width, ascending=False)
    bottom1 = b1 + run + dip["bottom_m"]
    c0 = w.ramp("ditch_dip_up", bottom1, oy, 0.0, h, theta, width)
    wt = dip["wall_thickness_m"]
    if "enclosure" not in cfg:     # v0.9: walls at deck height beside the dip only
        for side, sy in (("s", oy - half - wt / 2), ("n", oy + half + wt / 2)):
            w.box(f"ditch_dip_wall_{side}", ((b1 + c0) / 2, sy, h / 2), (0, 0, 0), (c0 - b1, wt, h), "wall")
    w.structures.append({"id": "ditch_dip", "kind": "ditch_dip", "deg": dip["deg"], "depth_m": h,
                         "polygon": rect(b1, c0, oy - half, oy + half),
                         "x_down": [round(b1, 4), round(b1 + run, 4)], "x_bottom": [round(b1 + run, 4), round(bottom1, 4)],
                         "x_up": [round(bottom1, 4), round(c0, 4)]})
    c1 = c0 + cfg["deck_c_m"]
    w.box("ditch_deck_c", ((c0 + c1) / 2, oy, h / 2), (0, 0, 0), (c1 - c0, width, h), "plateau")
    w.structures.append({"id": "ditch_deck", "kind": "deck", "height_m": h, "polygon": rect(x, c1, oy - half, oy + half)})
    w.structures.append({"id": "ditch_field_goal", "kind": "goal", "xy": [round(c1 - cfg["goal_from_end_m"], 3), oy],
                         "polygon": rect(c0, c1, oy - half, oy + half)})
    enc = cfg.get("enclosure")
    if enc is None:
        w.hazards.append({"id": "ditch_deck_edge", "kind": "cliff_edge", "drop_m": h,
                          "polygon": rect(x, c1, oy - half, oy + half),
                          "note": "leaving the deck sideways or past its east end is a fall"})
        return
    # v0.10 (EXP_TERRAIN_012): v0.9's open deck sides let the rover drive around the deck on the ground and stop
    # beside the goal (the 5 m nearest-reachable fallback), and the open plain left GLIM degenerate. Walls
    # enclose the start pocket and the whole lane flush with the deck sides and its east end: the only ground
    # the rover reaches is the start pocket, ~17 m from the goal, and the walls give LiDAR features.
    x_w = ox - enc["pocket_m"]
    hw, ew = enc["height_m"], enc["thickness_m"]
    for side, sy in (("s", oy - half - ew / 2), ("n", oy + half + ew / 2)):
        w.box(f"ditch_wall_{side}", ((x_w + c1) / 2, sy, hw / 2), (0, 0, 0), (c1 - x_w, ew, hw), "wall")
    for side, sx in (("w", x_w - ew / 2), ("e", c1 + ew / 2)):
        w.box(f"ditch_wall_{side}", (sx, oy, hw / 2), (0, 0, 0), (ew, width + 2 * ew, hw), "wall")
    w.structures.append({"id": "ditch_enclosure", "kind": "wall", "height_m": hw,
                         "polygon": rect(x_w - ew, c1 + ew, oy - half - ew, oy + half + ew)})


def slippery_field(w: World, cfg):
    """R18.5 Z4: a low-friction lane (mud / wet grass placeholder): a flat mesh slab cfg['raise_m'] above the
    ground with a tapered rim and friction cfg['mu'], so the tracks slip on it. Simulation placeholder."""
    ox, oy = cfg["origin"]
    half = cfg["lane_width_m"] / 2
    x1 = ox + cfg["length_m"]
    g = cfg["grid_m"]
    xs = np.arange(ox, x1 + g / 2, g)
    ys = np.arange(oy - half, oy + half + g / 2, g)
    X, Y = np.meshgrid(xs, ys)
    edge = np.minimum.reduce([X - xs[0], xs[-1] - X, Y - ys[0], ys[-1] - Y])
    taper = np.clip(edge / cfg["edge_taper_m"], 0, 1)
    Z = taper * (cfg["raise_m"] + cfg["sink_m"]) - cfg["sink_m"]
    heightfield(w, "ika_slippery_lane", xs, ys, Z, "mud", mu=cfg["mu"])
    w.parts.append("    <include><uri>model://ika_slippery_lane</uri><name>slippery_lane</name></include>\n")
    w.structures.append({"id": "slippery", "kind": "slippery", "polygon": rect(ox, x1, oy - half, oy + half),
                         "mu": cfg["mu"], "raise_m": cfg["raise_m"], "edge_taper_m": cfg["edge_taper_m"]})
    gx_end = x1 + cfg["goal_beyond_m"]
    w.structures.append({"id": "slippery_field_goal", "kind": "goal", "xy": [round(gx_end, 3), oy],
                         "polygon": rect(x1, gx_end + 1.0, oy - half, oy + half)})


def bbox(poly):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    return min(xs), max(xs), min(ys), max(ys)


def scatter(w: World, cfg, starts, prefix=""):
    """Seeded trees and boulders for localization features, clear of every course and start.

    cfg["margins"]: further areas with their own seed and counts (names prefixed), so a margin does not
    move the features already placed."""
    for k, margin in enumerate(cfg.get("margins", [])):
        scatter(w, {**cfg, **margin, "margins": []}, starts, prefix=f"{prefix}margin{k}_")
    rng = np.random.default_rng(cfg["seed"])
    keep = [bbox(s["polygon"]) for s in w.structures] + [bbox(h["polygon"]) for h in w.hazards]
    keep += [(s[0], s[0], s[1], s[1]) for s in starts.values()]
    c = cfg["clearance_m"]
    x0, x1, y0, y1 = cfg["area_m"]
    placed = []

    def free(x, y, r):
        if any(bx0 - c - r < x < bx1 + c + r and by0 - c - r < y < by1 + c + r for bx0, bx1, by0, by1 in keep):
            return False
        return all(math.hypot(x - px, y - py) >= cfg["min_spacing_m"] + r + pr for px, py, pr in placed)

    def sample(r_max, tries=20000):
        for _ in range(tries):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if free(x, y, r_max):
                return x, y
        raise RuntimeError("scatter: no free spot left; lower the counts or the clearance")

    trees = cfg["trees"]
    for k in range(trees["count"]):
        r = rng.uniform(*trees["trunk_radius_m"])
        h = rng.uniform(*trees["height_m"])
        x, y = sample(r)
        placed.append((x, y, r))
        w.cylinder(f"{prefix}tree_{k}", (x, y, h / 2), r, h, "bark")
        w.sphere_visual(f"{prefix}tree_{k}_canopy", (x, y, h), rng.uniform(*trees["canopy_radius_m"]), "leaves")
    boulders = cfg["boulders"]
    for k in range(boulders["count"]):
        s = rng.uniform(*boulders["size_m"])
        x, y = sample(s / 2)
        placed.append((x, y, s / 2))
        w.box(f"{prefix}boulder_{k}", (x, y, s * 0.35), (0, 0, rng.uniform(0, math.pi)), (s, s * rng.uniform(0.6, 1.0), s * 0.7),
              "rock")


def plateau_boulders(w: World, cfg, plateau_cfg):
    """Boulders on the plateau top at fixed spots (config), clear of the test routes."""
    h, size = plateau_cfg["height_m"], cfg["on_plateau"]["size_m"]
    for k, (x, y) in enumerate(cfg["on_plateau"]["at"]):
        w.box(f"plateau_boulder_{k}", (x, y, h + size * 0.35), (0, 0, 0.3 * k), (size, size * 0.8, size * 0.7), "rock")


def mountain_apron_trees(w: World, cfg, starts):
    """Seeded trees on the mountain's flat apron (inside its square, outside the hills)."""
    f = (cfg.get("features") or {}).get("apron_trees")
    if not f:
        return
    trees = cfg["features"]["trees"]
    xs, ys, Z = mountain_heights(cfg)
    step = xs[1] - xs[0]
    gy, gx = np.gradient(Z, step)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    iy, ix = np.nonzero((Z < f["max_height_m"]) & (slope < f["max_slope_deg"]))
    rng = np.random.default_rng(cfg["features"]["seed"] + 1)
    placed = [tuple(p[:2]) for p in (s for s in starts.values())]
    mount = next(s for s in w.structures if s["kind"] == "mountain")
    taken = [(it["xy"][0], it["xy"][1]) for it in mount.get("features", [])]
    k = 0
    for idx in rng.permutation(len(iy)):
        if k >= f["count"]:
            break
        x, y = float(xs[ix[idx]]), float(ys[iy[idx]])
        if any(math.hypot(x - sx, y - sy) < f["start_clearance_m"] for sx, sy in placed):
            continue
        if any(math.hypot(x - px, y - py) < f["spacing_m"] for px, py in taken):
            continue
        r, h = rng.uniform(*trees["trunk_radius_m"]), rng.uniform(*trees["height_m"])
        w.cylinder(f"mountain_apron_tree_{k}", (x, y, float(Z[iy[idx], ix[idx]]) + h / 2 - 0.05), r, h, "bark")
        taken.append((x, y))
        mount.setdefault("features", []).append({"kind": "apron_tree", "xy": [round(x, 2), round(y, 2)],
                                                 "radius_m": round(r, 2)})
        k += 1
    if k < f["count"]:
        raise RuntimeError("mountain_apron_trees: not enough free apron cells")


def mountain_summit_rocks(w: World, cfg):
    """Seeded boulders on the dome top, clear of the highest point (the summit goal)."""
    f = (cfg.get("features") or {}).get("summit_rocks")
    if not f:
        return
    xs, ys, Z = mountain_heights(cfg)
    step = xs[1] - xs[0]
    gy, gx = np.gradient(Z, step)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    ti, tj = np.unravel_index(np.argmax(Z), Z.shape)
    top = (float(xs[tj]), float(ys[ti]))
    iy, ix = np.nonzero((Z >= f["min_height_share"] * Z.max()) & (slope < f["max_slope_deg"]))
    rng = np.random.default_rng(cfg["features"]["seed"] + 2)
    mount = next(s for s in w.structures if s["kind"] == "mountain")
    taken = [(it["xy"][0], it["xy"][1]) for it in mount.get("features", [])]
    k = 0
    for idx in rng.permutation(len(iy)):
        if k >= f["count"]:
            break
        x, y = float(xs[ix[idx]]), float(ys[iy[idx]])
        if math.hypot(x - top[0], y - top[1]) < f["summit_clearance_m"]:
            continue
        if any(math.hypot(x - px, y - py) < f["spacing_m"] for px, py in taken):
            continue
        size = rng.uniform(*f["size_m"])
        sel = (np.abs(xs - x) <= size / 2 + step)[None, :] & (np.abs(ys - y) <= size / 2 + step)[:, None]
        z0 = float(Z[sel].min())
        if k < f.get("trees", 0):
            trees = cfg["features"]["trees"]
            r, h = rng.uniform(*trees["trunk_radius_m"]), rng.uniform(*trees["height_m"])
            w.cylinder(f"mountain_summit_tree_{k}", (x, y, z0 + h / 2 - 0.05), r, h, "bark")
            kind, radius = "summit_tree", r
        else:
            w.box(f"mountain_summit_rock_{k}", (x, y, z0 + size * 0.35), (0, 0, rng.uniform(0, math.pi)),
                  (size, size * rng.uniform(0.6, 1.0), size * 0.7), "rock")
            kind, radius = "summit_rock", size / 2
        taken.append((x, y))
        mount.setdefault("features", []).append({"kind": kind, "xy": [round(x, 2), round(y, 2)],
                                                 "radius_m": round(radius, 2)})
        k += 1
    if k < f["count"]:
        raise RuntimeError("mountain_summit_rocks: not enough free dome cells")


def mountain_features(w: World, cfg):
    """Seeded boulders and trees on the mountain's steep flanks (localization features). Each sits on the
    lowest surface point under its footprint, so it is partly buried on the slope, never floating."""
    f = cfg.get("features")
    if not f:
        return
    xs, ys, Z = mountain_heights(cfg)
    step = xs[1] - xs[0]
    gy, gx = np.gradient(Z, step)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    k = 2 * int(round(f.get("clear_radius_m", 0.0) / step)) + 1
    surroundings = minimum_filter(slope, size=k, mode="nearest")
    iy, ix = np.nonzero((slope >= f["min_slope_deg"]) & (surroundings >= f.get("clear_min_slope_deg", 0.0)))
    rng = np.random.default_rng(f["seed"])
    order = rng.permutation(len(iy))
    placed, items = [], []

    def ground_under(x, y, r):
        sel = (np.abs(xs - x) <= r + step)[None, :] & (np.abs(ys - y) <= r + step)[:, None]
        return float(Z[sel].min())

    wanted = [("boulder", k) for k in range(f["boulders"]["count"])] + [("tree", k) for k in range(f["trees"]["count"])]
    for kind, k in wanted:
        if kind == "boulder":
            size = rng.uniform(*f["boulders"]["size_m"])
            r = size / 2
        else:
            r, height = rng.uniform(*f["trees"]["trunk_radius_m"]), rng.uniform(*f["trees"]["height_m"])
        for idx in order:
            x, y = float(xs[ix[idx]]), float(ys[iy[idx]])
            if all(math.hypot(x - px, y - py) >= f["min_spacing_m"] + r + pr for px, py, pr in placed):
                break
        else:
            raise RuntimeError("mountain_features: no free steep cell left; lower the counts")
        placed.append((x, y, r))
        z0 = ground_under(x, y, r)
        if kind == "boulder":
            w.box(f"mountain_boulder_{k}", (x, y, z0 + size * 0.35), (0, 0, rng.uniform(0, math.pi)),
                  (size, size * rng.uniform(0.6, 1.0), size * 0.7), "rock")
        else:
            w.cylinder(f"mountain_tree_{k}", (x, y, z0 + height / 2), r, height, "bark")
        items.append({"kind": kind, "xy": [round(x, 2), round(y, 2)], "radius_m": round(r, 2)})
    mount = next(s for s in w.structures if s["kind"] == "mountain")
    mount["features"] = items


def generate(config: dict, textured: bool = False):
    """(sdf, manifest, files). textured: the R17 colour variant (textures on, models renamed with TEX_PREFIX)."""
    TEXTURES.update({"enabled": False, "px": 512, "tile_m": 2.0, "box_mesh_m": 1.5}, **(config.get("textures") or {}))
    if textured:
        TEXTURES["enabled"] = True
    w = World(config["friction_mu"])
    w.ground(config.get("ground_size_m", 200.0))
    courses = config["courses"]
    slopes(w, courses["slopes"])
    steps(w, courses["steps"])
    stairs(w, courses["stairs"])
    plateau(w, courses["plateau"])
    rocks(w, courses["rocks"])
    mountain(w, courses["mountain"])
    mountain_features(w, courses["mountain"])
    mountain_apron_trees(w, courses["mountain"], config["starts"])
    mountain_summit_rocks(w, courses["mountain"])
    if "rough_field" in courses:
        rough_field(w, courses["rough_field"])
    if "grass_field" in courses:
        grass_field(w, courses["grass_field"])
    if "slippery_field" in courses:
        slippery_field(w, courses["slippery_field"])
    if "tall_grass_field" in courses:
        tall_grass_field(w, courses["tall_grass_field"])
    if "low_grass_field" in courses:
        tall_grass_field(w, courses["low_grass_field"], name="low_grass")
    if "ditch_field" in courses:
        ditch_field(w, courses["ditch_field"])
    plateau_boulders(w, config["scatter"], courses["plateau"])
    scatter(w, config["scatter"], config["starts"])
    manifest = {"revision": config["revision"], "status": config["status"], "structures": w.structures,
                "hazards": w.hazards, "starts": config["starts"]}
    sdf, files = w.end(), w.files
    if TEXTURES["enabled"]:
        sdf, files = prefixed(sdf, files)
    return sdf, manifest, files


TEX_PREFIX = "tex_"


def prefixed(sdf: str, files: dict):
    """Rename every generated model (and the texture model) with TEX_PREFIX, in paths and model:// URIs."""
    names = sorted({rel.split("/")[1] for rel in files} | {sim_textures.TEXTURE_MODEL})

    def rename(text: str) -> str:
        for n in names:
            text = text.replace(f"model://{n}/", f"model://{TEX_PREFIX}{n}/").replace(
                f"model://{n}<", f"model://{TEX_PREFIX}{n}<")
        return text
    out = {}
    for rel, text in files.items():
        parts = rel.split("/")
        parts[1] = TEX_PREFIX + parts[1]
        out["/".join(parts)] = rename(text)
    return rename(sdf), out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config")
    parser.add_argument("out_dir")
    parser.add_argument("--textured", action="store_true", help="the R17 colour variant: rough_terrain_textured.sdf")
    args = parser.parse_args()
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    sdf, manifest, files = generate(config, textured=args.textured)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / ("rough_terrain_textured.sdf" if args.textured else "rough_terrain.sdf")).write_text(sdf, encoding="utf-8")
    (out / "rough_terrain_manifest.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
    for rel, text in files.items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if TEXTURES["enabled"]:
        write_textures(out, TEXTURES["px"])


def write_textures(out: Path, px: int):
    """One matte texture per world colour (sim_textures), under model://tex_ika_textures."""
    root = out / "models" / (TEX_PREFIX + sim_textures.TEXTURE_MODEL)
    (root / "materials" / "textures").mkdir(parents=True, exist_ok=True)
    (root / "model.config").write_text(MODEL_CONFIG.format(name=TEX_PREFIX + sim_textures.TEXTURE_MODEL),
                                       encoding="utf-8")
    for name, rgb in COLORS.items():
        img = sim_textures.texture(name, [float(v) for v in rgb.split()], px)
        (root / "materials" / "textures" / f"{name}.png").write_bytes(sim_textures.png_bytes(img))


if __name__ == "__main__":
    main()
