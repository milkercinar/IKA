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

Deterministic: the same config gives byte-identical output. Simulation only.
"""

import argparse
import math
from pathlib import Path

import numpy as np
import yaml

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
COLORS = {"ground": "0.55 0.52 0.45", "ramp": "0.50 0.45 0.38", "plateau": "0.47 0.42 0.35",
          "stair": "0.60 0.60 0.62", "wall": "0.45 0.45 0.50", "rock": "0.42 0.40 0.37", "step": "0.55 0.55 0.58"}


class World:
    def __init__(self, mu: float):
        self.parts = [HEADER]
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
        rgb = COLORS[color]
        self.parts.append(
            f"    <model name=\"{name}\"><static>true</static>"
            f"<pose>{x:.4f} {y:.4f} {z:.4f} {r:.5f} {p:.5f} {w:.5f}</pose><link name=\"link\">"
            f"<collision name=\"collision\">{geo}{self.friction()}</collision>"
            f"<visual name=\"visual\">{geo}<material><ambient>{rgb} 1</ambient><diffuse>{rgb} 1</diffuse>"
            f"</material></visual></link></model>\n")

    def ground(self):
        rgb = COLORS["ground"]
        self.parts.append(
            "    <model name=\"ground_plane\"><static>true</static><link name=\"link\">"
            "<collision name=\"collision\"><geometry><plane><normal>0 0 1</normal><size>200 200</size></plane>"
            f"</geometry>{self.friction()}</collision>"
            "<visual name=\"visual\"><geometry><plane><normal>0 0 1</normal><size>200 200</size></plane></geometry>"
            f"<material><ambient>{rgb} 1</ambient><diffuse>{rgb} 1</diffuse></material></visual>"
            "</link></model>\n")

    def ramp(self, name, x_low, y, z_low, rise, theta, width, ascending=True, thick=0.4, bury=0.3):
        """Slab whose top face goes from (x_low, z_low) up (or down, ascending=False) by rise over
        rise/tan(theta) along +x. Returns the x where it ends."""
        run = rise / math.tan(theta)
        c, s = math.cos(theta), math.sin(theta)
        if ascending:
            a, b, n, pitch = (x_low - bury * c, z_low - bury * s), (x_low + run, z_low + rise), (-s, c), -theta
        else:
            a, b, n, pitch = (x_low, z_low + rise), (x_low + run + bury * c, z_low - bury * s), (s, c), theta
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        length = rise / s + bury
        self.box(name, (mx - n[0] * thick / 2, y, mz - n[1] * thick / 2), (0, pitch, 0), (length, width, thick), "ramp")
        return x_low + run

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

    for j in range(ny):
        cy = y0 + (j + 0.5) * tile
        i = 0
        while i < nx:
            if hole(x0 + (i + 0.5) * tile, cy):
                i += 1
                continue
            start = i
            while i < nx and not hole(x0 + (i + 0.5) * tile, cy):
                i += 1
            run = (i - start) * tile
            w.box(f"plateau_{j}_{start}", (x0 + start * tile + run / 2, cy, h / 2), (0, 0, 0), (run, tile, h), "plateau")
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


def generate(config: dict):
    w = World(config["friction_mu"])
    w.ground()
    courses = config["courses"]
    slopes(w, courses["slopes"])
    steps(w, courses["steps"])
    stairs(w, courses["stairs"])
    plateau(w, courses["plateau"])
    rocks(w, courses["rocks"])
    manifest = {"revision": config["revision"], "status": config["status"], "structures": w.structures,
                "hazards": w.hazards, "starts": config["starts"]}
    return w.end(), manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config")
    parser.add_argument("out_dir")
    args = parser.parse_args()
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    sdf, manifest = generate(config)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "rough_terrain.sdf").write_text(sdf, encoding="utf-8")
    (out / "rough_terrain_manifest.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")


if __name__ == "__main__":
    main()
