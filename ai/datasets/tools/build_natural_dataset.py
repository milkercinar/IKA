#!/usr/bin/env python3
"""Render and assemble the natural-terrain detection dataset (dataset_v0.3, MVP I22).

Same rig, labels and assembly as build_sim_dataset.py (dataset_v0.2): RGB + boundingbox_camera at the
front-camera pose, pinned Fuel models moved with set_pose_vector, boxes from Gazebo's Label system. What
differs is the background and the placement:

- Background: Rover Core's textured natural-terrain worlds (rover_simulation generate_natural_terrain.py
  --textured), generated read-only into a temporary directory at render time. One Gazebo server per
  (pool, world, chunk); a world holds several terrains 150 m apart.
- Camera: on the terrain height grid (bilinear), 0.52 m above the ground, pitched/rolled with the ground
  under a vehicle-scale footprint, any heading. Away from manifest stones/boulders/trees.
- Objects: in front of the camera as in v0.2, on the height grid. Persons stand upright (z = lowest ground
  under the feet, places with too much relief rejected); vehicles and the backpack take the attitude of a
  least-squares ground plane under their footprint (rejected where the ground is not close to a plane).
  Trees and rocks stay in the scene unlabelled (negatives: trunks were taken for persons in EXP_AI_012).
- Splits by terrain region: test terrains/regions are never rendered for train/val, and test uses only
  sim_pool_test models (as in v0.2).

    render   (inside ika-dev-sim, ROS sourced): build_natural_dataset.py render <config> [--preview N] [--pool P]
    assemble (any Python 3 with PyYAML):        build_natural_dataset.py assemble <config>

Simulation only: the terrains are generic placeholders, not a surveyed site; not real-world evidence.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_sim_dataset as base  # noqa: E402

ROOT = base.ROOT
GENERATOR = "ros2_ws/src/rover_simulation/scripts/generate_natural_terrain.py"


# ----------------------------------------------------------------------------- plan

def region_list(config: dict, pool: str) -> list[dict]:
    """Region entries of a pool, each repeated by its weight (round-robin assignment of scenes)."""
    out = []
    for region in config["regions"][pool]:
        out += [region] * int(region.get("weight", 1))
    return out


def scene_plan(config: dict) -> list[dict]:
    train_total = config["splits"]["train_val"]["total_images"]
    val_ids = set(random.Random(config["seed"]).sample(range(train_total), config["splits"]["train_val"]["val_images"]))
    per_chunk = config["chunks"]["scenes_per_chunk"]
    version = config["dataset_version"].replace("dataset_", "")
    scenes = []
    for pool, count in (("sim_pool_train", train_total), ("sim_pool_test", config["splits"]["test"]["images"])):
        regions = region_list(config, pool)
        per_world = collections.Counter()
        for index in range(count):
            region = regions[index % len(regions)]
            world = region["world"]
            split = "test" if pool == "sim_pool_test" else ("val" if index in val_ids else "train")
            scenes.append({"pool": pool, "index": index, "split": split, "world": world, "region": region["name"],
                           "terrain": region["terrain"], "chunk": per_world[world] // per_chunk,
                           "sample_id": f"sim-{version}-{pool.split('_')[-1]}-{index:05d}"})
            per_world[world] += 1
    return scenes


# ----------------------------------------------------------------------------- terrain geometry

class Terrain:
    """Height grid, obstacles and sampling region of one manifest terrain."""

    def __init__(self, manifest_terrain: dict, grid, region: dict):
        import numpy as np
        self.name = manifest_terrain["name"]
        self.h = grid["heights"]
        self.x0, self.y0, self.step = float(grid["x0"]), float(grid["y0"]), float(grid["step"])
        sx, sy, sz, _ = manifest_terrain["start"]
        # The generator's grid is indexed [iy, ix] (np.meshgrid xy). Checked against the manifest's start
        # ground z, as in EXP_AI_012 (a wrong index order put objects ~0.4 m in the air there).
        error = abs(self.z(sx, sy) - sz)
        if error > 0.05:
            raise SystemExit(f"{self.name}: grid height at the start differs from the manifest by {error:.3f} m")
        self.obstacles = [(r["xy"][0], r["xy"][1], r["radius_m"]) for r in manifest_terrain.get("rocks", [])]
        self.obstacles += [(t["xy"][0], t["xy"][1], t["trunk_radius_m"]) for t in manifest_terrain.get("trees", [])]
        self.ox, self.oy = manifest_terrain["origin"]
        half = region.get("half_m")
        self.x_range = [self.ox + v for v in (region["x_rel_m"] if "x_rel_m" in region else [-half, half])]
        self.y_range = [self.oy + v for v in (region["y_rel_m"] if "y_rel_m" in region else [-half, half])]
        self.np = np

    def z(self, x: float, y: float) -> float:
        fx, fy = (x - self.x0) / self.step, (y - self.y0) / self.step
        i = min(max(int(math.floor(fx)), 0), self.h.shape[1] - 2)
        j = min(max(int(math.floor(fy)), 0), self.h.shape[0] - 2)
        ax, ay = min(max(fx - i, 0.0), 1.0), min(max(fy - j, 0.0), 1.0)
        h = self.h
        return float((1 - ax) * (1 - ay) * h[j, i] + ax * (1 - ay) * h[j, i + 1]
                     + (1 - ax) * ay * h[j + 1, i] + ax * ay * h[j + 1, i + 1])

    def inside(self, x: float, y: float, radius: float) -> bool:
        return (self.x_range[0] + radius <= x <= self.x_range[1] - radius
                and self.y_range[0] + radius <= y <= self.y_range[1] - radius)

    def clear(self, x: float, y: float, radius: float, margin: float) -> bool:
        return all(math.hypot(x - ox, y - oy) >= radius + r + margin for ox, oy, r in self.obstacles)

    def footprint_z(self, x: float, y: float, radius: float) -> tuple[float, float]:
        """(lowest, relief) of the ground at the centre and 8 points on the footprint circle."""
        zs = [self.z(x, y)] + [self.z(x + radius * math.cos(a), y + radius * math.sin(a))
                               for a in (k * math.pi / 4 for k in range(8))]
        return min(zs), max(zs) - min(zs)

    def footprint_plane(self, x: float, y: float, radius: float, yaw: float) -> tuple[float, float, float, float]:
        """(z at the centre, pitch, roll, largest residual) of a least-squares ground plane under the footprint,
        pitch/roll in the object's frame (Gazebo convention, as for the camera)."""
        np = self.np
        pts = [(0.0, 0.0)] + [(r * math.cos(a), r * math.sin(a)) for r in (radius / 2, radius)
                              for a in (k * math.pi / 4 for k in range(8))]
        A = np.array([[1.0, dx, dy] for dx, dy in pts])
        zs = np.array([self.z(x + dx, y + dy) for dx, dy in pts])
        (a0, bx, by), *_ = np.linalg.lstsq(A, zs, rcond=None)
        residual = float(np.max(np.abs(A @ np.array([a0, bx, by]) - zs)))
        forward = bx * math.cos(yaw) + by * math.sin(yaw)
        left = -bx * math.sin(yaw) + by * math.cos(yaw)
        return float(a0), -math.atan(forward), math.atan(left), residual


def load_terrains(config: dict, work: Path) -> dict:
    """{region name: Terrain} from the generated manifests and grids."""
    import numpy as np
    out = {}
    for pool in config["regions"]:
        for region in config["regions"][pool]:
            world = config["worlds"][region["world"]]
            manifest = yaml.safe_load((work / world["manifest"]).read_text(encoding="utf-8"))
            terrain = next(t for t in manifest["terrains"] if t["name"] == region["terrain"])
            with np.load(work / terrain["grid_file"]) as grid:
                out[region["name"]] = Terrain(terrain, {k: grid[k] for k in grid.files}, region)
    return out


def sample_scene(config: dict, scene: dict, attempt: int, pool_models: dict, terrain: Terrain) -> dict:
    rng = random.Random(f"{config['seed']}/{base.POOL_CODE[scene['pool']]}/{scene['index']}/{attempt}")
    cam, sc = config["camera"], config["scene"]
    half_l, half_w = cam["footprint_m"][0] / 2, cam["footprint_m"][1] / 2
    for _ in range(10000):
        cx, cy = rng.uniform(*terrain.x_range), rng.uniform(*terrain.y_range)
        yaw = rng.uniform(-math.pi, math.pi)
        if not (terrain.inside(cx, cy, 1.0) and terrain.clear(cx, cy, cam["clearance_m"], 0.0)):
            continue
        # Ground attitude under the vehicle footprint (front/back, left/right) -> camera pitch/roll.
        fx, fy, lx, ly = math.cos(yaw), math.sin(yaw), -math.sin(yaw), math.cos(yaw)
        z_front, z_back = terrain.z(cx + half_l * fx, cy + half_l * fy), terrain.z(cx - half_l * fx, cy - half_l * fy)
        z_left, z_right = terrain.z(cx + half_w * lx, cy + half_w * ly), terrain.z(cx - half_w * lx, cy - half_w * ly)
        pitch = -math.atan2(z_front - z_back, 2 * half_l)   # Gazebo: positive pitch = nose down
        roll = math.atan2(z_left - z_right, 2 * half_w)      # positive roll = left side up
        if abs(math.degrees(pitch)) <= cam["max_pitch_deg"] and abs(math.degrees(roll)) <= cam["max_roll_deg"]:
            break
    else:
        raise SystemExit(f"{scene['sample_id']}: no camera position in {terrain.name}")
    ground = (z_front + z_back + z_left + z_right) / 4
    camera = {"x": cx, "y": cy, "z": ground + cam["height_m"], "yaw": yaw,
              "pitch": pitch + math.radians(max(-6.0, min(6.0, rng.gauss(0.0, cam["pitch_stddev_deg"])))),
              "roll": roll + math.radians(max(-4.0, min(4.0, rng.gauss(0.0, cam["roll_stddev_deg"])))),
              "ground_pitch_deg": math.degrees(pitch), "ground_roll_deg": math.degrees(roll)}
    names, weights = zip(*sc["class_weights"].items())
    used = collections.Counter()
    placed, objects, unplaced = [(cx, cy, 0.8)], [], []
    for _ in range(rng.randint(*sc["objects_per_scene"])):
        class_id = rng.choices(names, weights)[0]
        candidates = [m for m in pool_models[class_id] if used[base.slug(m)] < sc["copies_per_model"]]
        if not candidates:
            continue
        model = rng.choice(candidates)
        footprint = sc["footprint_radius_m"][class_id]
        for _ in range(sc["max_placement_attempts"]):
            distance = rng.uniform(*sc["distance_m"][class_id])
            bearing = math.radians(rng.uniform(-sc["max_bearing_deg"], sc["max_bearing_deg"]))
            x = cx + distance * math.cos(yaw + bearing)
            y = cy + distance * math.sin(yaw + bearing)
            if not (terrain.inside(x, y, footprint) and terrain.clear(x, y, footprint, sc["feature_margin_m"])
                    and all(math.hypot(x - px, y - py) > footprint + pr for px, py, pr in placed)):
                continue
            obj_yaw = rng.uniform(-math.pi, math.pi)
            if class_id in sc["tilt_with_ground"]:
                # Vehicles and the backpack rest on the slope: attitude of the ground plane under them.
                z, obj_pitch, obj_roll, relief = terrain.footprint_plane(x, y, footprint, obj_yaw)
                if relief > sc["max_plane_residual_m"][class_id] or \
                        max(abs(obj_pitch), abs(obj_roll)) > math.radians(sc["max_tilt_deg"]):
                    continue
            else:
                # A person stands upright: lowest ground under the feet, so nothing floats.
                z, relief = terrain.footprint_z(x, y, footprint)
                obj_pitch = obj_roll = 0.0
                if relief > sc["max_relief_m"][class_id]:
                    continue
            placed.append((x, y, footprint))
            objects.append({"entity": f"{base.slug(model)}_{used[base.slug(model)]}", "model": model["name"],
                            "class_id": class_id, "license_id": model["license_id"],
                            "x": round(x, 3), "y": round(y, 3), "z": round(z, 3), "relief_m": round(relief, 3),
                            "yaw": round(obj_yaw, 4), "pitch": round(obj_pitch, 4), "roll": round(obj_roll, 4),
                            "distance_m": round(distance, 2), "bearing_deg": round(math.degrees(bearing), 1)})
            used[base.slug(model)] += 1
            break
        else:
            unplaced.append(class_id)
    return {"camera": {k: round(v, 4) for k, v in camera.items()}, "objects": objects, "unplaced": unplaced}


def sun_direction(config: dict, pool: str, world: str, chunk: int) -> tuple[float, float, float, float]:
    rng = random.Random(f"{config['seed']}/sun/{base.POOL_CODE[pool]}/{world}/{chunk}")
    elevation = math.radians(rng.uniform(*config["chunks"]["sun_elevation_deg"]))
    azimuth = rng.uniform(-math.pi, math.pi)
    return (round(math.cos(elevation) * math.cos(azimuth), 4), round(math.cos(elevation) * math.sin(azimuth), 4),
            round(-math.sin(elevation), 4), round(math.degrees(elevation), 1))


# ----------------------------------------------------------------------------- render

def generate_worlds(config: dict, work: Path) -> None:
    """Rover Core's generator, unmodified: textured world (render) + manifest/grids (placement)."""
    for world in config["worlds"].values():
        for extra in (["--textured"], []):
            subprocess.run(["python3", str(ROOT / GENERATOR), str(ROOT / world["config"]), str(work), *extra],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def render(config_path: Path, preview: int, only_pool: str | None) -> None:
    import cv2
    from cv_bridge import CvBridge

    config, classes = base.load(config_path)
    root = base.data_root()
    out_dir = root / config["output"]["dataset_dir"]
    image_dir = out_dir / ("preview" if preview else "raw/images")
    scene_dir = out_dir / ("preview" if preview else "raw/scenes")
    log_dir = out_dir / "raw" / "logs"
    for directory in (image_dir, scene_dir, log_dir):
        directory.mkdir(parents=True, exist_ok=True)
    known = {c["id"] for c in classes["classes"]}
    work = Path(tempfile.mkdtemp(prefix="ika_dataset_nat_"))
    generate_worlds(config, work)
    terrains = load_terrains(config, work)
    env = dict(os.environ, IGN_FUEL_CACHE_PATH=str(root / config["fuel_cache"]),
               IGN_GAZEBO_RESOURCE_PATH=f"{work / 'models'}:{work}:{os.environ.get('IGN_GAZEBO_RESOURCE_PATH', '')}",
               IGN_PARTITION=f"ika_dataset_{os.getpid()}")
    bridge = CvBridge()
    jpeg = [int(cv2.IMWRITE_JPEG_QUALITY), int(config["output"]["jpeg_quality"])]

    plan = [s for s in scene_plan(config) if only_pool in (None, s["pool"])]
    if preview:  # the first N scenes of every (pool, region)
        seen = collections.Counter()
        plan = [s for s in plan if (seen.update([(s["pool"], s["region"])]) or seen[(s["pool"], s["region"])] <= preview)]
        for s in plan:
            s["chunk"] = 0
    jobs = sorted({(s["pool"], s["world"], s["chunk"]) for s in plan})
    for pool, world_key, chunk in jobs:
        tag = f"{'preview_' if preview else ''}{pool}_{world_key}_{chunk:03d}"
        result_file = scene_dir / f"{tag}.jsonl"
        if result_file.exists():
            print(f"skip {tag} (done)")
            continue
        models = [m for m in config["models"] if m["pool"] == pool]
        sun = sun_direction(config, pool, world_key, chunk)
        world_sdf = work / f"{tag}.sdf"
        background = (work / config["worlds"][world_key]["textured_sdf"]).read_text(encoding="utf-8")
        # The sun's light marker (a green wireframe at its pose, 20 m over a terrain origin) was drawn in the
        # preview images; hide it. Lighting itself is unchanged.
        background = background.replace("</light>", "<visualize>false</visualize></light>", 1)
        entities = base.compose_world(config, classes, models, sun, world_sdf, base_text=background)
        hidden = {e: base.pose_text(e, base.HIDDEN_X0 + 15.0 * i, base.HIDDEN_Y, 0.0) for i, e in enumerate(entities)}
        pool_models = collections.defaultdict(list)
        for model in models:
            pool_models[model["class_id"]].append(model)
        started = time.time()
        rig = base.Rig(world_sdf, env, log_dir, tag)
        try:
            if not rig.spin_until(lambda: rig.images and rig.boxes, 900.0):
                raise SystemExit(f"{tag}: no sensor output within 900 s (Fuel download/rendering?)")
            records = []
            for case in (s for s in plan if (s["pool"], s["world"], s["chunk"]) == (pool, world_key, chunk)):
                terrain = terrains[case["region"]]
                for attempt in range(config["scene"]["max_scene_attempts"]):
                    scene = sample_scene(config, case, attempt, pool_models, terrain)
                    poses = dict(hidden)
                    for obj in scene["objects"]:
                        poses[obj["entity"]] = base.pose_text(obj["entity"], obj["x"], obj["y"], obj["z"],
                                                                 obj["roll"], obj["pitch"], obj["yaw"])
                    c = scene["camera"]
                    poses["dataset_camera"] = base.pose_text("dataset_camera", c["x"], c["y"], c["z"], c["roll"], c["pitch"], c["yaw"])
                    stamp = rig.latest_stamp()
                    rig.set_poses(list(poses.values()))
                    rig.pair_after(stamp)  # first frame after the call may predate the pose update
                    image_msg, box_msg = rig.pair_after(rig.latest_stamp())
                    image = bridge.imgmsg_to_cv2(image_msg, "bgr8")
                    labels = base.boxes_from(box_msg, image.shape[1], image.shape[0], config, known)
                    if labels:
                        break
                else:
                    raise SystemExit(f"{case['sample_id']}: no labelled object after {attempt + 1} attempts")
                file_name = f"{case['sample_id']}.jpg"
                cv2.imwrite(str(image_dir / file_name), image, jpeg)
                records.append({"sample_id": case["sample_id"], "split": "preview" if preview else case["split"], "pool": pool,
                                "scene_index": case["index"], "world": world_key, "region": case["region"],
                                "terrain": case["terrain"], "chunk": chunk, "attempt": attempt, "file_name": file_name,
                                "width": int(image.shape[1]), "height": int(image.shape[0]),
                                "sim_stamp_ns": max(rig.images), "sun": {"direction": list(sun[:3]), "elevation_deg": sun[3]},
                                "camera": scene["camera"], "objects": scene["objects"],
                                "unplaced": scene["unplaced"], "boxes": labels})
            result_file.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
            print(f"{tag}: {len(records)} images in {time.time() - started:.0f} s", flush=True)
        finally:
            rig.close()
    shutil.rmtree(work, ignore_errors=True)


# ----------------------------------------------------------------------------- assemble

def render_inputs(config: dict) -> dict:
    out = {"generator_sha256": base.sha256_file(ROOT / GENERATOR),
           "sensor_models_sha256": base.sha256_file(ROOT / config["camera"]["sensor_models"])}
    for key, world in config["worlds"].items():
        out[f"{key}_config_sha256"] = base.sha256_file(ROOT / world["config"])
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    render_parser = sub.add_parser("render")
    render_parser.add_argument("config", type=Path)
    render_parser.add_argument("--preview", type=int, default=0, metavar="N",
                               help="only the first N scenes of every (pool, region), into preview/")
    render_parser.add_argument("--pool", choices=sorted(base.POOL_CODE), help="render only this pool")
    assemble_parser = sub.add_parser("assemble")
    assemble_parser.add_argument("config", type=Path)
    args = parser.parse_args()
    if args.command == "render":
        render(args.config, args.preview, args.pool)
    else:
        base.assemble(args.config, plan_fn=scene_plan, render_inputs=render_inputs)


if __name__ == "__main__":
    main()
