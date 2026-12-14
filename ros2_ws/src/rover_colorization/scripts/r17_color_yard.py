#!/usr/bin/env python3
"""Generate the R17 colour yard: a Gazebo Fortress test world for hemisphere colorization (simulation only).

A static rig = the rover's body (hull, tracks, placeholder front module, LiDAR body and mast as rendered and
colliding boxes) with the dome-forward LiDAR (sim sensor model) and every render camera of every layout in the
R17 layout file at once (cameras have no bodies, so they do not hide each other; real camera housings are TBD).
Around it: flat-coloured boxes, posts, ground tiles and an overhead canopy with known colours, so every LiDAR
point has a ground-truth colour class (the object it hit). Simulation placeholders only.

Usage: r17_color_yard.py OUT_DIR  -> OUT_DIR/{r17_color_yard.sdf, bridge.yaml, yard.yaml, renders.yaml}
"""

import math
import os
import sys

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))

from rover_colorization import rig as rigmod  # noqa: E402

# Distinct flat colours (RGB 0-255); the evaluator classifies painted points by nearest chromaticity.
PALETTE = {"red": (210, 40, 40), "green": (40, 170, 60), "blue": (40, 80, 220), "yellow": (230, 200, 30),
           "magenta": (200, 50, 200), "cyan": (30, 190, 200), "orange": (240, 120, 20), "white": (235, 235, 235)}
# Soil brown (EXP_COLOR_002 attempt 2): the earlier gray ground rendered ~190 and could not be told from the white
# objects by colour, which made the accuracy metric count correct ground colours as "white".
GROUND = (110, 85, 55)

# (name, colour, centre xyz in base_link with ground at z = -0.12, size xyz, yaw deg). Distances from the rover's
# centre; the LiDAR sits at x 0.68.
OBJECTS = [
    ("wall_front", "red", (7.0, 0.0, 1.2), (0.3, 6.0, 2.6), 0),
    ("box_front", "yellow", (3.2, -0.4, 0.33), (0.6, 0.8, 0.9), 0),
    ("post_near", "magenta", (1.9, 0.9, 0.48), (0.15, 0.15, 1.2), 0),       # parallax test: ~1.2 m from LiDAR
    ("wall_left", "green", (2.5, 4.5, 1.0), (6.0, 0.3, 2.2), 0),
    ("wall_right", "blue", (2.5, -4.5, 1.0), (6.0, 0.3, 2.2), 0),
    ("box_left_near", "cyan", (1.3, 1.9, 0.18), (0.6, 0.6, 0.6), 0),
    ("box_right_near", "orange", (1.3, -1.9, 0.18), (0.6, 0.6, 0.6), 0),
    ("canopy", "white", (3.0, 0.0, 2.9), (3.0, 6.0, 0.1), 0),               # overhead: the "up" region
    ("beam_high", "orange", (1.6, 0.0, 2.2), (0.2, 4.0, 0.2), 0),
    ("tile_front", "cyan", (2.0, 0.0, -0.115), (1.0, 1.0, 0.01), 0),        # near ground in front
    ("tile_left", "magenta", (1.2, 1.2, -0.115), (0.8, 0.8, 0.01), 0),
    ("tile_right", "yellow", (1.2, -1.2, -0.115), (0.8, 0.8, 0.01), 0),
    ("tile_far", "green", (4.6, 1.5, -0.115), (1.2, 1.2, 0.01), 0),
    ("pole_left", "red", (4.0, 2.6, 0.9), (0.2, 0.2, 2.0), 0),
    ("pole_right", "white", (4.0, -2.6, 0.9), (0.2, 0.2, 2.0), 0),
    ("wall_rear", "yellow", (-4.0, 0.0, 1.0), (0.3, 6.0, 2.2), 0),           # behind: only the rear camera
]


def rgbf(c):
    return " ".join(f"{v / 255:.3f}" for v in c) + " 1"


def material(c, emissive=0.35):
    e = " ".join(f"{emissive * v / 255:.3f}" for v in c) + " 1"
    return (f"<material><ambient>{rgbf(c)}</ambient><diffuse>{rgbf(c)}</diffuse>"
            f"<specular>0.05 0.05 0.05 1</specular><emissive>{e}</emissive></material>")


def box_model(name, c, xyz, size, yaw, z0):
    x, y, z = xyz
    sx, sy, sz = size
    geo = f"<geometry><box><size>{sx} {sy} {sz}</size></box></geometry>"
    return (f"<model name='{name}'><static>true</static><pose>{x} {y} {z + z0} 0 0 {math.radians(yaw)}</pose>"
            f"<link name='l'><collision name='c'>{geo}</collision><visual name='v'>{geo}{material(c)}</visual>"
            f"</link></model>\n")


def rpy_from_R(R):
    pitch = -math.asin(max(-1.0, min(1.0, R[2, 0])))
    roll = math.atan2(R[2, 1], R[2, 2])
    yaw = math.atan2(R[1, 0], R[0, 0])
    return roll, pitch, yaw


def body_parts(dims, vis, z0):
    """The static rover body of the yard rig (boxes in base_link: name, colour, xyz, size) and the LiDAR body
    cylinder (xyz, radius, length; axis along +x). Also used for the body masks (bodymask.py)."""
    tb = dims["tracked_base"]
    ch, tr = tb["chassis"], tb["track"]
    gray, dark = (70, 75, 70), (30, 30, 30)
    body = []
    hull_z = -z0 + ch["ground_clearance_m"] + ch["height_m"] / 2
    body.append(("hull", gray, (0, 0, hull_z), (ch["length_m"], ch["width_m"], ch["height_m"])))
    for s in (1, -1):
        body.append((f"track{'l' if s > 0 else 'r'}", dark, (0, s * tr["separation_m"] / 2, -z0 + tr["height_m"] / 2),
                     (tr["length_m"], tr["width_m"], tr["height_m"])))
    m = dims["sensor_mounts"]
    gd, gs = m["ground_detector_link"]["xyz"], vis["sensor_markers"]["ground_detector"]["size"]
    body.append(("front_module", dark, tuple(gd), tuple(gs)))
    lx, ly, lz = m["lidar_link"]["xyz"]
    lm = vis["sensor_markers"]["lidar"]
    top = -z0 + ch["ground_clearance_m"] + ch["height_m"]
    mast_len = lz - lm["radius"] - top
    body.append(("lidar_mast", dark, (lx, ly, top + mast_len / 2), (2 * lm["mast_radius"], 2 * lm["mast_radius"], mast_len)))

    lidar_body = {"xyz": [lx, ly, lz], "radius": lm["radius"], "length": lm["height"]}
    return body, lidar_body


def main(out):
    os.makedirs(out, exist_ok=True)
    load = lambda p: yaml.safe_load(open(os.path.join(ROOT, p), encoding="utf-8"))
    dims = load("config/simulation/sandbox_dimensions.yaml")
    models = load("config/simulation/sensor_models.yaml")
    vis = load("ros2_ws/src/rover_description/config/visual_assets.yaml")
    cfg = load("docs/15_research/r17_camera_layouts.yaml")
    z0 = dims["tracked_base"]["base_link_height_above_ground_m"]        # base_link above the ground plane

    renders, seen = [], set()
    for key, layout in cfg["layouts"].items():
        _, rs, T_bl = rigmod.build(layout, cfg, dims)
        for r in rs:
            # Shared only with an identical unprefixed render (name, pose and image size): a layout must find its
            # renders unprefixed or under its own prefix. EXP_COLOR_011: C2f (C2w pose, 1220 px) matched C2w's
            # prefixed 612 px renders, got none of its own and was evaluated on another layout's faces.
            sig = (r["name"], tuple(np.round(r["xyz"], 4)), tuple(np.round(r["R"].ravel(), 4)), r["width"], r["height"])
            if sig in seen:
                continue
            if any(x["name"] == r["name"] for x in renders):      # same name, different render: keep both apart
                r = {**r, "name": f"{key}_{r['name']}", "camera": f"{key}_{r['camera']}"}
            else:
                seen.add(sig)
            renders.append(r)

    body, lidar_body = body_parts(dims, vis, z0)
    gray, dark = (70, 75, 70), (30, 30, 30)
    lx, ly, lz = dims["sensor_mounts"]["lidar_link"]["xyz"]
    lm = vis["sensor_markers"]["lidar"]
    m = dims["sensor_mounts"]

    L = models["lidar"]
    parts = []
    for name, c, xyz, size in body:
        geo = f"<geometry><box><size>{size[0]} {size[1]} {size[2]}</size></box></geometry>"
        parts.append(f"<visual name='{name}'><pose>{xyz[0]} {xyz[1]} {xyz[2]} 0 0 0</pose>{geo}{material(c, 0.1)}</visual>")
    # LiDAR body: a cylinder along +x (dome forward) - pitch 90 deg turns the cylinder's z axis onto x.
    parts.append(f"<visual name='lidar_body'><pose>{lx} {ly} {lz} 0 1.5707963 0</pose><geometry><cylinder>"
                 f"<radius>{lm['radius']}</radius><length>{lm['height']}</length></cylinder></geometry>"
                 f"{material(dark, 0.1)}</visual>")
    lr = m["lidar_link"]["rpy"]
    parts.append(f"""<sensor name='lidar' type='gpu_lidar'><pose>{lx} {ly} {lz} {lr[0]} {lr[1]} {lr[2]}</pose>
      <topic>/r17/lidar</topic><update_rate>2</update_rate><always_on>true</always_on>
      <lidar><scan>
        <horizontal><samples>{L['horizontal']['samples']}</samples><resolution>1</resolution>
          <min_angle>{L['horizontal']['min_angle_rad']}</min_angle><max_angle>{L['horizontal']['max_angle_rad']}</max_angle></horizontal>
        <vertical><samples>{L['vertical']['samples']}</samples><resolution>1</resolution>
          <min_angle>{L['vertical']['min_angle_rad']}</min_angle><max_angle>{L['vertical']['max_angle_rad']}</max_angle></vertical>
      </scan><range><min>{L['range']['min_m']}</min><max>{L['range']['max_m']}</max><resolution>{L['range']['resolution_m']}</resolution></range>
      </lidar></sensor>""")
    for r in renders:
        roll, pitch, yaw = rpy_from_R(r["R"])
        x, y, z = r["xyz"]
        parts.append(f"""<sensor name='{r['name']}' type='camera'><pose>{x} {y} {z} {roll} {pitch} {yaw}</pose>
      <topic>/r17/cam/{r['name']}/image</topic><update_rate>1</update_rate><always_on>true</always_on>
      <camera><horizontal_fov>{math.radians(r['hfov_deg'])}</horizontal_fov>
        <image><width>{r['width']}</width><height>{r['height']}</height><format>R8G8B8</format></image>
        <clip><near>0.03</near><far>100</far></clip></camera></sensor>""")
    rig_sdf = (f"<model name='r17_rig'><static>true</static><pose>0 0 {z0} 0 0 0</pose><link name='base_link'>"
               + "\n".join(parts) + "</link></model>\n")

    objs = "".join(box_model(n, PALETTE[c], xyz, size, yaw, z0) for n, c, xyz, size, yaw in OBJECTS)
    sdf = f"""<?xml version="1.0"?>
<sdf version="1.8"><world name="r17_color_yard">
  <physics name="1ms" type="ignored"><max_step_size>0.004</max_step_size><real_time_factor>1.0</real_time_factor></physics>
  <plugin filename="ignition-gazebo-physics-system" name="ignition::gazebo::systems::Physics"/>
  <plugin filename="ignition-gazebo-sensors-system" name="ignition::gazebo::systems::Sensors"><render_engine>ogre2</render_engine></plugin>
  <plugin filename="ignition-gazebo-scene-broadcaster-system" name="ignition::gazebo::systems::SceneBroadcaster"/>
  <scene><ambient>0.7 0.7 0.7 1</ambient><background>0.55 0.7 0.9 1</background><shadows>false</shadows></scene>
  <light type="directional" name="sun"><cast_shadows>false</cast_shadows><pose>0 0 10 0 0 0</pose>
    <diffuse>0.8 0.8 0.8 1</diffuse><specular>0.1 0.1 0.1 1</specular><direction>-0.4 0.2 -0.9</direction></light>
  <model name="ground"><static>true</static><link name="l">
    <collision name="c"><geometry><plane><normal>0 0 1</normal><size>200 200</size></plane></geometry></collision>
    <visual name="v"><geometry><plane><normal>0 0 1</normal><size>200 200</size></plane></geometry>{material(GROUND)}</visual>
  </link></model>
{objs}{rig_sdf}</world></sdf>
"""
    with open(os.path.join(out, "r17_color_yard.sdf"), "w") as f:
        f.write(sdf)
    bridge = [{"ros_topic_name": "/clock", "gz_topic_name": "/clock", "ros_type_name": "rosgraph_msgs/msg/Clock",
               "gz_type_name": "ignition.msgs.Clock", "direction": "GZ_TO_ROS"},
              {"ros_topic_name": "/sim/r17/lidar/points", "gz_topic_name": "/r17/lidar/points",
               "ros_type_name": "sensor_msgs/msg/PointCloud2", "gz_type_name": "ignition.msgs.PointCloudPacked",
               "direction": "GZ_TO_ROS"}]
    for r in renders:
        bridge.append({"ros_topic_name": f"/sim/r17/cam/{r['name']}/image", "gz_topic_name": f"/r17/cam/{r['name']}/image",
                       "ros_type_name": "sensor_msgs/msg/Image", "gz_type_name": "ignition.msgs.Image",
                       "direction": "GZ_TO_ROS"})
    yaml.safe_dump(bridge, open(os.path.join(out, "bridge.yaml"), "w"), sort_keys=False)
    yaml.safe_dump({"z0": z0, "palette": {k: list(v) for k, v in PALETTE.items()}, "ground": list(GROUND),
                    "objects": [{"name": n, "color": c, "xyz": list(xyz), "size": list(size), "yaw_deg": yaw}
                                for n, c, xyz, size, yaw in OBJECTS],
                    "body": [{"name": n, "xyz": [float(v) for v in xyz], "size": [float(v) for v in size]}
                             for n, _, xyz, size in body],
                    "lidar_body": {k: ([float(x) for x in v] if isinstance(v, (list, tuple)) else float(v))
                                   for k, v in lidar_body.items()}},
                   open(os.path.join(out, "yard.yaml"), "w"), sort_keys=False)
    yaml.safe_dump([{**{k: v for k, v in r.items() if k != "R"}, "R": [[float(a) for a in row] for row in r["R"]]}
                    for r in renders], open(os.path.join(out, "renders.yaml"), "w"), sort_keys=False)
    print(f"{len(renders)} render cameras -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
