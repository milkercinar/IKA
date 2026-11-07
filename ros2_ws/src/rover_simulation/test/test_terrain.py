"""Terrain generator: deterministic, bounded relief and features that keep test areas clear (simulation only)."""

import hashlib
import importlib.util
import math
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest
import yaml

PACKAGE = Path(__file__).resolve().parents[1]
SCRIPT = PACKAGE / "scripts" / "generate_terrain.py"
CONFIG = PACKAGE / "config" / "terrain.yaml"
CFG = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
FIELD_HALF_M = 15.0

spec = importlib.util.spec_from_file_location("generate_terrain", SCRIPT)
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


def generate(out: Path) -> Path:
    subprocess.run([sys.executable, str(SCRIPT), str(CONFIG), str(out)], check=True)
    return out


@pytest.fixture(scope="module")
def models(tmp_path_factory):
    return generate(tmp_path_factory.mktemp("models"))


def digests(models_dir: Path):
    files = sorted(p for p in models_dir.rglob("*") if p.is_file())
    return {p.relative_to(models_dir).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def relief_vertices(models_dir: Path):
    with (models_dir / "ika_terrain_relief" / "meshes" / "terrain_relief.obj").open(encoding="utf-8") as obj:
        return [tuple(map(float, line.split()[1:])) for line in obj if line.startswith("v ")]


def footprint(collision):
    """(x, y, xy radius) of a feature collision."""
    x, y = map(float, collision.find("pose").text.split()[:2])
    geometry = collision.find("geometry")[0]
    if geometry.tag == "box":
        sx, sy, _ = map(float, geometry.find("size").text.split())
        return x, y, math.hypot(sx, sy) / 2
    return x, y, float(geometry.find("radius").text)


def test_config_is_simulation_only():
    assert CFG["status"] == "simulation_only"
    assert CFG["evidence_source"].endswith("not_site_survey")


def test_same_seed_gives_same_models(models, tmp_path):
    assert digests(models) == digests(generate(tmp_path))


def test_relief_bounded_rough_and_covers_field(models):
    relief = CFG["relief"]
    pts = relief_vertices(models)
    heights = [z for _, _, z in pts]
    assert relief["min_height_m"] - 1e-6 <= min(heights) and max(heights) <= relief["max_height_m"] + 1e-6
    assert max(heights) - min(heights) > 0.02  # actually rough, not a flat sheet
    assert min(x for x, _, _ in pts) <= -FIELD_HALF_M and max(x for x, _, _ in pts) >= FIELD_HALF_M
    assert min(y for _, y, _ in pts) <= -FIELD_HALF_M and max(y for _, y, _ in pts) >= FIELD_HALF_M


def test_relief_is_visual_only(models):
    sdf = ET.parse(models / "ika_terrain_relief" / "model.sdf").getroot()
    assert sdf.find(".//collision") is None
    assert sdf.find(".//visual/geometry/mesh/uri").text == "model://ika_terrain_relief/meshes/terrain_relief.obj"
    assert sdf.find(".//static").text == "true"


def test_feature_counts_match_config(models):
    features = CFG["features"]
    names = [c.get("name") for c in ET.parse(models / "ika_terrain_features" / "model.sdf").getroot().iter("collision")]
    for kind, key in (("tree", "trees"), ("bush", "bushes"), ("rock", "rocks")):
        expected = features[key]["field_count"] + features[key]["ring_count"]
        assert sum(name.startswith(kind) for name in names) == expected


def test_features_keep_test_areas_clear(models):
    features = CFG["features"]
    root = ET.parse(models / "ika_terrain_features" / "model.sdf").getroot()
    assert root.find(".//static").text == "true"
    for collision in root.iter("collision"):
        x, y, radius = footprint(collision)
        assert not generator.blocked(x, y, radius, features["keep_clear"], 0.0), collision.get("name")
