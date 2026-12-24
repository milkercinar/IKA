#!/usr/bin/env python3
"""Render and assemble a Gazebo-rendered detection dataset (dataset_v0.2).

render   (inside ika-dev-sim): copies the canonical world unmodified, adds a front-camera
         rig (RGB + boundingbox_camera at the same pose) and the pinned Fuel models of one
         pool, then for every scene moves camera/objects with set_pose_vector and saves the
         next image/box pair. Boxes come from Gazebo (2D visible boxes, Label system =
         dataset class id), not from manual labelling. One server run per chunk; finished
         chunks are skipped, so an interrupted render resumes.
assemble (any Python 3 with PyYAML): COCO JSON per split, splits/*.txt, provenance.csv,
         stats.yaml and checksums.sha256 in the layout of validate_dataset.py.

Scene sampling is seeded per scene (seed, pool, index, attempt), so the scene list does not
depend on chunking. Pixel output is not guaranteed bit-identical across GPUs/drivers.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import signal
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET

import yaml

ROOT = Path(__file__).resolve().parents[3]
SPLITS = ("train", "val", "test")
POOL_CODE = {"sim_pool_train": 0, "sim_pool_test": 1}
WORLD_NAME = "ika_survey_field"
RGB_TOPIC, BOX_TOPIC = "/dataset/rgb", "/dataset/boxes"
HIDDEN_X0, HIDDEN_Y = 400.0, 400.0  # far beyond the 100 m camera clip


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def data_root() -> Path:
    return Path(os.environ.get("IKA_DATA_ROOT", os.path.expanduser("~/ika_data")))


def load(config_path: Path) -> tuple[dict, dict]:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    classes = yaml.safe_load((config_path.parent / config["classes_file"]).read_text(encoding="utf-8"))
    return config, classes


def slug(model: dict) -> str:
    return re.sub(r"[^a-z0-9]+", "_", model["name"].lower()).strip("_")


def scene_plan(config: dict) -> list[dict]:
    """Every scene with its split, pool and chunk; val is a seeded subset of the train pool."""
    train_total = config["splits"]["train_val"]["total_images"]
    val_ids = set(random.Random(config["seed"]).sample(range(train_total), config["splits"]["train_val"]["val_images"]))
    per_chunk = config["chunks"]["scenes_per_chunk"]
    scenes = []
    for pool, count in (("sim_pool_train", train_total), ("sim_pool_test", config["splits"]["test"]["images"])):
        for index in range(count):
            split = "test" if pool == "sim_pool_test" else ("val" if index in val_ids else "train")
            scenes.append({"pool": pool, "index": index, "split": split, "chunk": index // per_chunk,
                           "sample_id": f"sim-v0.2-{pool.split('_')[-1]}-{index:05d}"})
    return scenes


# ----------------------------------------------------------------------------- geometry / sampling

def obstacles(config: dict, terrain_dir: Path) -> tuple[list[tuple[float, float, float, str]], list[list[float]]]:
    """Feature collision circles (x, y, r, kind) from the generated terrain model + keep-clear boxes."""
    circles = []
    sdf = ET.parse(terrain_dir / "ika_terrain_features" / "model.sdf").getroot()
    for collision in sdf.iter("collision"):
        x, y = (float(v) for v in collision.findtext("pose").split()[:2])
        geometry = collision.find("geometry")
        if geometry.find("cylinder") is not None:
            radius = float(geometry.findtext("cylinder/radius"))
        elif geometry.find("sphere") is not None:
            radius = float(geometry.findtext("sphere/radius"))
        elif geometry.find("box") is not None:
            sx, sy = (float(v) for v in geometry.findtext("box/size").split()[:2])
            radius = 0.5 * math.hypot(sx, sy)
        else:
            radius = 1.0
        circles.append((x, y, radius, collision.get("name", "").split("_")[0]))
    terrain = yaml.safe_load((ROOT / config["world"]["terrain_config"]).read_text(encoding="utf-8"))
    return circles, terrain["features"]["keep_clear"]["boxes"]


def free(x: float, y: float, radius: float, config: dict, circles, boxes, placed, ignore=()) -> bool:
    scene = config["scene"]
    if math.hypot(x, y) + radius > scene["field_radius_m"]:
        return False
    margin = scene["feature_margin_m"]
    if any(math.hypot(x - cx, y - cy) < radius + cr + margin for cx, cy, cr, kind in circles if kind not in ignore):
        return False
    if any(x0 - radius < x < x1 + radius and y0 - radius < y < y1 + radius for x0, x1, y0, y1 in boxes):
        return False
    return all(math.hypot(x - px, y - py) > radius + pr for px, py, pr in placed)


def sample_scene(config: dict, scene: dict, attempt: int, pool_models: dict, circles, boxes) -> dict:
    rng = random.Random(f"{config['seed']}/{POOL_CODE[scene['pool']]}/{scene['index']}/{attempt}")
    cam, sc = config["camera"], config["scene"]
    while True:
        radius = cam["position_radius_m"] * math.sqrt(rng.random())
        angle = rng.uniform(-math.pi, math.pi)
        cx, cy = radius * math.cos(angle), radius * math.sin(angle)
        if free(cx, cy, 0.8, config, circles, boxes, []):
            break
    # Heading spread around the direction to the clearing centre: the rover surveys the clearing,
    # and an outward-facing camera at the edge leaves no room for vehicles in front of it.
    toward = math.atan2(-cy, -cx) if math.hypot(cx, cy) > 1e-6 else 0.0
    yaw = math.remainder(toward + math.radians(rng.uniform(-1, 1) * cam["heading_spread_deg"]), 2 * math.pi)
    camera = {"x": cx, "y": cy, "z": cam["height_m"], "yaw": yaw,
              "pitch": math.radians(max(-6.0, min(6.0, rng.gauss(0.0, cam["pitch_stddev_deg"])))),
              "roll": math.radians(max(-4.0, min(4.0, rng.gauss(0.0, cam["roll_stddev_deg"]))))}
    names, weights = zip(*sc["class_weights"].items())
    used = collections.Counter()
    placed, objects, unplaced = [(cx, cy, 0.8)], [], []
    for _ in range(rng.randint(*sc["objects_per_scene"])):
        class_id = rng.choices(names, weights)[0]
        candidates = [m for m in pool_models[class_id] if used[slug(m)] < sc["copies_per_model"]]
        if not candidates:
            continue
        model = rng.choice(candidates)
        footprint = sc["footprint_radius_m"][class_id]
        for _ in range(sc["max_placement_attempts"]):
            distance = rng.uniform(*sc["distance_m"][class_id])
            bearing = math.radians(rng.uniform(-sc["max_bearing_deg"], sc["max_bearing_deg"]))
            x = cx + distance * math.cos(camera["yaw"] + bearing)
            y = cy + distance * math.sin(camera["yaw"] + bearing)
            if free(x, y, footprint, config, circles, boxes, placed, sc["ignore_features"].get(class_id, ())):
                placed.append((x, y, footprint))
                objects.append({"entity": f"{slug(model)}_{used[slug(model)]}", "model": model["name"],
                                "class_id": class_id, "license_id": model["license_id"],
                                "x": round(x, 3), "y": round(y, 3), "yaw": round(rng.uniform(-math.pi, math.pi), 4),
                                "distance_m": round(distance, 2), "bearing_deg": round(math.degrees(bearing), 1)})
                used[slug(model)] += 1
                break
        else:
            unplaced.append(class_id)  # no free spot in front of the camera; recorded, not silent
    return {"camera": {k: round(v, 4) for k, v in camera.items()}, "objects": objects, "unplaced": unplaced}


def quaternion(roll: float, pitch: float, yaw: float) -> tuple[float, float, float, float]:
    cr, sr, cp, sp, cy, sy = (math.cos(roll / 2), math.sin(roll / 2), math.cos(pitch / 2),
                              math.sin(pitch / 2), math.cos(yaw / 2), math.sin(yaw / 2))
    return (sr * cp * cy - cr * sp * sy, cr * sp * cy + sr * cp * sy, cr * cp * sy - sr * sp * cy, cr * cp * cy + sr * sp * sy)


def pose_text(name: str, x: float, y: float, z: float, roll=0.0, pitch=0.0, yaw=0.0) -> str:
    qx, qy, qz, qw = quaternion(roll, pitch, yaw)
    return (f'pose: {{name: "{name}" position: {{x: {x:.4f} y: {y:.4f} z: {z:.4f}}} '
            f'orientation: {{x: {qx:.6f} y: {qy:.6f} z: {qz:.6f} w: {qw:.6f}}}}}')


# ----------------------------------------------------------------------------- world composition

def sun_direction(config: dict, pool: str, chunk: int) -> tuple[float, float, float, float]:
    rng = random.Random(f"{config['seed']}/sun/{POOL_CODE[pool]}/{chunk}")
    elevation = math.radians(rng.uniform(*config["chunks"]["sun_elevation_deg"]))
    azimuth = rng.uniform(-math.pi, math.pi)
    return (round(math.cos(elevation) * math.cos(azimuth), 4), round(math.cos(elevation) * math.sin(azimuth), 4),
            round(-math.sin(elevation), 4), round(math.degrees(elevation), 1))


def compose_world(config: dict, classes: dict, models: list[dict], sun: tuple, out: Path, base_text: str | None = None) -> list[str]:
    # base_text: another background world (dataset_v0.3 natural terrains); default the canonical world.
    text = base_text if base_text is not None else (ROOT / config["world"]["sdf"]).read_text(encoding="utf-8")
    text, count = re.subn(r"<direction>[^<]*</direction>", f"<direction>{sun[0]} {sun[1]} {sun[2]}</direction>", text, count=1)
    if count != 1:
        raise SystemExit("could not find the sun <direction> in the background world")
    camera = yaml.safe_load((ROOT / config["camera"]["sensor_models"]).read_text(encoding="utf-8"))["camera_front"]
    optics = (f"<horizontal_fov>{camera['horizontal_fov_rad']}</horizontal_fov><image><width>{camera['width_px']}</width>"
              f"<height>{camera['height_px']}</height></image><clip><near>{camera['clip']['near_m']}</near>"
              f"<far>{camera['clip']['far_m']}</far></clip>")
    rate = config["camera"]["update_rate_hz"]
    parts = [f"""
    <model name="dataset_camera"><static>true</static><pose>0 0 {config['camera']['height_m']} 0 0 0</pose><link name="link">
      <sensor name="rgb" type="camera"><topic>{RGB_TOPIC}</topic><update_rate>{rate}</update_rate><always_on>1</always_on>
        <camera>{optics}<noise><type>gaussian</type><mean>0</mean><stddev>{camera['noise_stddev']}</stddev></noise></camera></sensor>
      <sensor name="boxes" type="boundingbox_camera"><topic>{BOX_TOPIC}</topic><update_rate>{rate}</update_rate><always_on>1</always_on>
        <camera><box_type>2d</box_type>{optics}</camera></sensor>
    </link></model>"""]
    class_ids = {c["class_id"]: c["id"] for c in classes["classes"]}
    entities = []
    for model in models:
        for copy in range(config["scene"]["copies_per_model"]):
            entity = f"{slug(model)}_{copy}"
            x = HIDDEN_X0 + 15.0 * len(entities)
            parts.append(f"""
    <include><uri>https://fuel.gazebosim.org/1.0/{model['owner']}/models/{model['name']}/{model['version']}</uri>
      <name>{entity}</name><static>true</static><pose>{x} {HIDDEN_Y} 0 0 0 0</pose>
      <plugin filename="ignition-gazebo-label-system" name="ignition::gazebo::systems::Label"><label>{class_ids[model['class_id']]}</label></plugin></include>""")
            entities.append(entity)
    out.write_text(text.replace("</world>", "".join(parts) + "\n  </world>", 1), encoding="utf-8")
    return entities


# ----------------------------------------------------------------------------- render

class Rig:
    """Gazebo server + bridge + ROS listener for one chunk."""

    def __init__(self, world: Path, env: dict, log_dir: Path, tag: str):
        import rclpy
        from rclpy.node import Node
        from sensor_msgs.msg import Image
        from vision_msgs.msg import Detection2DArray

        self.env = env
        self.gz = subprocess.Popen(["ign", "gazebo", "-s", "-r", "-v", "2", "--headless-rendering", str(world)],
                                   env=env, stdout=open(log_dir / f"{tag}_gz.log", "w"), stderr=subprocess.STDOUT,
                                   start_new_session=True)
        self.bridge = subprocess.Popen(["ros2", "run", "ros_gz_bridge", "parameter_bridge",
                                        f"{RGB_TOPIC}@sensor_msgs/msg/Image[ignition.msgs.Image",
                                        f"{BOX_TOPIC}@vision_msgs/msg/Detection2DArray[ignition.msgs.AnnotatedAxisAligned2DBox_V"],
                                       env=env, stdout=open(log_dir / f"{tag}_bridge.log", "w"),
                                       stderr=subprocess.STDOUT, start_new_session=True)
        if not rclpy.ok():
            rclpy.init()
        self.rclpy = rclpy
        self.node = Node("dataset_render")
        self.images, self.boxes = {}, {}
        self.node.create_subscription(Image, RGB_TOPIC, lambda m: self._keep(self.images, m), 10)
        self.node.create_subscription(Detection2DArray, BOX_TOPIC, lambda m: self._keep(self.boxes, m), 10)

    @staticmethod
    def _keep(store: dict, msg) -> None:
        store[msg.header.stamp.sec * 10**9 + msg.header.stamp.nanosec] = msg
        while len(store) > 30:
            store.pop(min(store))

    def spin_until(self, predicate, timeout: float) -> bool:
        end = time.time() + timeout
        while time.time() < end:
            self.rclpy.spin_once(self.node, timeout_sec=0.05)
            if predicate():
                return True
            if self.gz.poll() is not None:
                raise SystemExit("gazebo exited; see the chunk log")
        return False

    def latest_stamp(self) -> int:
        return max(self.images) if self.images else 0

    def set_poses(self, poses: list[str], tries: int = 3) -> None:
        # An occasional "Service call timed out" was seen (1 in ~1500 calls); the call is idempotent.
        for _ in range(tries):
            result = subprocess.run(["ign", "service", "-s", f"/world/{WORLD_NAME}/set_pose_vector",
                                     "--reqtype", "ignition.msgs.Pose_V", "--reptype", "ignition.msgs.Boolean",
                                     "--timeout", "5000", "--req", " ".join(poses)],
                                    env=self.env, capture_output=True, text=True, check=False)
            if "data: true" in result.stdout:
                return
        raise SystemExit(f"set_pose_vector failed {tries}x: {result.stdout} {result.stderr}")

    def pair_after(self, stamp: int, timeout: float = 20.0):
        def ready():
            return any(s > stamp and s in self.boxes for s in self.images)
        if not self.spin_until(ready, timeout):
            raise SystemExit("no fresh image/box pair after set_pose_vector")
        newest = max(s for s in self.images if s > stamp and s in self.boxes)
        return self.images[newest], self.boxes[newest]

    def close(self) -> None:
        self.node.destroy_node()
        for process in (self.bridge, self.gz):
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGINT)
        for process in (self.bridge, self.gz):
            try:
                process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)


def boxes_from(msg, width: int, height: int, config: dict, known: set[int]) -> list[dict]:
    out = []
    for det in msg.detections:
        if not det.results:
            continue
        label = int(det.results[0].hypothesis.class_id)
        x1 = max(0.0, det.bbox.center.position.x - det.bbox.size_x / 2)
        y1 = max(0.0, det.bbox.center.position.y - det.bbox.size_y / 2)
        x2 = min(float(width), det.bbox.center.position.x + det.bbox.size_x / 2)
        y2 = min(float(height), det.bbox.center.position.y + det.bbox.size_y / 2)
        w, h = x2 - x1, y2 - y1
        if label in known and w >= config["labels"]["min_box_width_px"] and h >= config["labels"]["min_box_height_px"]:
            out.append({"category_id": label, "bbox": [round(x1, 2), round(y1, 2), round(w, 2), round(h, 2)]})
    return sorted(out, key=lambda b: (b["category_id"], b["bbox"]))


def render(config_path: Path, preview: bool, only_pool: str | None) -> None:
    import cv2
    from cv_bridge import CvBridge

    config, classes = load(config_path)
    root = data_root()
    out_dir = root / config["output"]["dataset_dir"]
    image_dir = out_dir / ("preview" if preview else "raw/images")
    scene_dir = out_dir / ("preview" if preview else "raw/scenes")
    log_dir = out_dir / "raw" / "logs"
    for directory in (image_dir, scene_dir, log_dir):
        directory.mkdir(parents=True, exist_ok=True)
    known = {c["id"] for c in classes["classes"]}
    work = Path(tempfile.mkdtemp(prefix="ika_dataset_"))
    subprocess.run(["python3", str(ROOT / config["world"]["terrain_generator"]),
                    str(ROOT / config["world"]["terrain_config"]), str(work)], check=True, stdout=subprocess.DEVNULL)
    circles, boxes = obstacles(config, work)
    env = dict(os.environ, IGN_FUEL_CACHE_PATH=str(root / config["fuel_cache"]),
               IGN_GAZEBO_RESOURCE_PATH=f"{work}:{os.environ.get('IGN_GAZEBO_RESOURCE_PATH', '')}",
               IGN_PARTITION=f"ika_dataset_{os.getpid()}")
    bridge = CvBridge()
    jpeg = [int(cv2.IMWRITE_JPEG_QUALITY), int(config["output"]["jpeg_quality"])]

    if preview:  # one image per model, alone at a fixed distance in front of the origin camera
        jobs = [(pool, 0, [m for m in config["models"] if m["pool"] == pool]) for pool in POOL_CODE]
    else:
        plan = scene_plan(config)
        jobs = sorted({(s["pool"], s["chunk"]) for s in plan if only_pool in (None, s["pool"])})
        jobs = [(pool, chunk, [m for m in config["models"] if m["pool"] == pool]) for pool, chunk in jobs]

    for pool, chunk, models in jobs:
        tag = f"{'preview_' if preview else ''}{pool}_{chunk:03d}"
        result_file = scene_dir / f"{tag}.jsonl"
        if result_file.exists():
            print(f"skip {tag} (done)")
            continue
        sun = sun_direction(config, pool, chunk)
        world = work / f"{tag}.sdf"
        entities = compose_world(config, classes, models, sun, world)
        hidden = {e: pose_text(e, HIDDEN_X0 + 15.0 * i, HIDDEN_Y, 0.0) for i, e in enumerate(entities)}
        pool_models = collections.defaultdict(list)
        for model in models:
            pool_models[model["class_id"]].append(model)
        started = time.time()
        rig = Rig(world, env, log_dir, tag)
        try:
            if not rig.spin_until(lambda: rig.images and rig.boxes, 600.0):
                raise SystemExit(f"{tag}: no sensor output within 600 s (Fuel download/rendering?)")
            records = []
            if preview:
                cases = []
                for model in models:
                    distance = {"car": 9.0, "truck": 11.0}.get(model["class_id"], 5.0)
                    cases.append({"sample_id": f"preview-{slug(model)}", "split": "preview", "pool": pool, "index": len(cases),
                                  "scene": {"camera": {"x": 0.0, "y": 0.0, "z": config["camera"]["height_m"], "yaw": 0.0, "pitch": 0.0, "roll": 0.0},
                                            "objects": [{"entity": f"{slug(model)}_0", "model": model["name"], "class_id": model["class_id"],
                                                         "license_id": model["license_id"], "x": distance, "y": 0.0, "yaw": 2.4,
                                                         "distance_m": distance, "bearing_deg": 0.0}]}})
            else:
                cases = [s for s in plan if s["pool"] == pool and s["chunk"] == chunk]
            for case in cases:
                for attempt in range(1 if preview else config["scene"]["max_scene_attempts"]):
                    scene = case["scene"] if preview else sample_scene(config, case, attempt, pool_models, circles, boxes)
                    poses = dict(hidden)
                    for obj in scene["objects"]:
                        poses[obj["entity"]] = pose_text(obj["entity"], obj["x"], obj["y"], 0.0, yaw=obj["yaw"])
                    c = scene["camera"]
                    poses["dataset_camera"] = pose_text("dataset_camera", c["x"], c["y"], c["z"], c["roll"], c["pitch"], c["yaw"])
                    stamp = rig.latest_stamp()
                    rig.set_poses(list(poses.values()))
                    rig.pair_after(stamp)  # first frame after the call may predate the pose update
                    image_msg, box_msg = rig.pair_after(rig.latest_stamp())
                    image = bridge.imgmsg_to_cv2(image_msg, "bgr8")
                    labels = boxes_from(box_msg, image.shape[1], image.shape[0], config, known)
                    if labels or preview:
                        break
                else:
                    raise SystemExit(f"{case['sample_id']}: no labelled object after {attempt + 1} attempts")
                file_name = f"{case['sample_id']}.jpg"
                cv2.imwrite(str(image_dir / file_name), image, jpeg)
                records.append({"sample_id": case["sample_id"], "split": case["split"], "pool": pool, "scene_index": case["index"],
                                "chunk": chunk, "attempt": attempt, "file_name": file_name,
                                "width": int(image.shape[1]), "height": int(image.shape[0]),
                                "sim_stamp_ns": max(rig.images), "sun": {"direction": list(sun[:3]), "elevation_deg": sun[3]},
                                "camera": scene["camera"], "objects": scene["objects"],
                                "unplaced": scene.get("unplaced", []), "boxes": labels})
            result_file.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
            print(f"{tag}: {len(records)} images in {time.time() - started:.0f} s")
        finally:
            rig.close()
    shutil.rmtree(work, ignore_errors=True)


# ----------------------------------------------------------------------------- assemble

def assemble(config_path: Path, plan_fn=None, render_inputs=None) -> None:
    """plan_fn/render_inputs: overrides for build_natural_dataset.py (dataset_v0.3); defaults are dataset_v0.2."""
    config, classes = load(config_path)
    definition = config_path.parent
    root = data_root()
    out_dir = root / config["output"]["dataset_dir"]
    records = {}
    for path in sorted((out_dir / "raw" / "scenes").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            records[record["sample_id"]] = record
    plan = (plan_fn or scene_plan)(config)
    missing = [s["sample_id"] for s in plan if s["sample_id"] not in records]
    if missing:
        raise SystemExit(f"{len(missing)} planned scenes not rendered yet, e.g. {missing[:3]}")
    names = {c["id"]: c["class_id"] for c in classes["classes"]}
    licenses = {int(k): v for k, v in config["licenses"].items()}
    (out_dir / "annotated").mkdir(parents=True, exist_ok=True)
    (definition / "splits").mkdir(exist_ok=True)
    rows, stats = [], {"dataset_version": config["dataset_version"], "seed": config["seed"], "splits": {}}
    for split in SPLITS:
        samples = sorted((s for s in plan if s["split"] == split), key=lambda s: s["sample_id"])
        (definition / "splits" / f"{split}.txt").write_text("".join(s["sample_id"] + "\n" for s in samples), encoding="utf-8")
        coco = {"info": {"dataset_version": config["dataset_version"], "description": "Gazebo-rendered, simulation-only",
                         "boxes": "Gazebo boundingbox_camera 2D visible boxes"},
                "licenses": [{"id": k, "name": v} for k, v in licenses.items()],
                "categories": [{"id": c["id"], "name": c["class_id"], "supercategory": c["role"]} for c in classes["classes"]],
                "images": [], "annotations": []}
        entry = {"source_split": None, "images": len(samples), "images_with_class": {n: 0 for n in names.values()},
                 "boxes_non_crowd": {n: 0 for n in names.values()}, "boxes_crowd": {n: 0 for n in names.values()},
                 "licenses": collections.Counter(), "models": collections.Counter()}
        for image_id, sample in enumerate(samples, start=1):
            record = records[sample["sample_id"]]
            license_id = max(o["license_id"] for o in record["objects"])
            coco["images"].append({"id": image_id, "file_name": record["file_name"], "width": record["width"],
                                   "height": record["height"], "sample_id": record["sample_id"], "license": license_id})
            counts = collections.Counter(names[b["category_id"]] for b in record["boxes"])
            for box in record["boxes"]:
                w, h = box["bbox"][2], box["bbox"][3]
                coco["annotations"].append({"id": len(coco["annotations"]) + 1, "image_id": image_id,
                                            "category_id": box["category_id"], "bbox": box["bbox"],
                                            "area": round(w * h, 2), "iscrowd": 0})
            for name in names.values():
                entry["boxes_non_crowd"][name] += counts[name]
                entry["images_with_class"][name] += int(counts[name] > 0)
            entry["licenses"][licenses[license_id]] += 1
            entry["models"].update(o["model"] for o in record["objects"])
            entry["source_split"] = record["pool"]
            camera = record["camera"]
            rows.append({"sample_id": record["sample_id"], "ika_split": split, "source_dataset": "gazebo_fortress_render",
                         "source_split": record["pool"], "source_image_id": record["scene_index"], "file_name": record["file_name"],
                         "width": record["width"], "height": record["height"], "license_id": license_id,
                         "license_name": licenses[license_id], "coco_url": "", "flickr_url": "",
                         **{f"boxes_{n}": counts[n] for n in names.values()},
                         **({"terrain": record["terrain"]} if "terrain" in record else {}),
                         "chunk": record["chunk"], "attempt": record["attempt"], "sun_elevation_deg": record["sun"]["elevation_deg"],
                         "camera_x": camera["x"], "camera_y": camera["y"], "camera_yaw_rad": camera["yaw"],
                         "objects": ";".join(f"{o['model']}@{o['distance_m']}m" for o in record["objects"])})
        entry["licenses"] = dict(sorted(entry["licenses"].items()))
        entry["models"] = dict(sorted(entry["models"].items()))
        stats["splits"][split] = entry
        (out_dir / "annotated" / f"{split}.json").write_text(json.dumps(coco, separators=(",", ":")) + "\n", encoding="utf-8")
    rows.sort(key=lambda r: r["sample_id"])
    with (definition / "metadata" / "provenance.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    stats["render_inputs"] = render_inputs(config) if render_inputs else {
        "world_sdf_sha256": sha256_file(ROOT / config["world"]["sdf"]),
        "terrain_config_sha256": sha256_file(ROOT / config["world"]["terrain_config"]),
        "sensor_models_sha256": sha256_file(ROOT / config["camera"]["sensor_models"]),
    }
    (definition / "metadata" / "stats.yaml").write_text(
        "# Generated by ai/datasets/tools/build_sim_dataset.py assemble; do not edit by hand.\n"
        + yaml.safe_dump(stats, sort_keys=False, allow_unicode=True), encoding="utf-8")
    entries = [f"annotated/{s}.json" for s in SPLITS] + [f"raw/images/{r['file_name']}" for r in rows]
    (definition / "metadata" / "checksums.sha256").write_text(
        "".join(f"{sha256_file(out_dir / e)}  {e}\n" for e in entries), encoding="utf-8")
    print({s: stats["splits"][s]["boxes_non_crowd"] for s in SPLITS})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    render_parser = sub.add_parser("render")
    render_parser.add_argument("config", type=Path)
    render_parser.add_argument("--preview", action="store_true", help="one image per model, for checking assets")
    render_parser.add_argument("--pool", choices=sorted(POOL_CODE), help="render only this pool")
    assemble_parser = sub.add_parser("assemble")
    assemble_parser.add_argument("config", type=Path)
    args = parser.parse_args()
    if args.command == "render":
        render(args.config, args.preview, args.pool)
    else:
        assemble(args.config)


if __name__ == "__main__":
    main()
