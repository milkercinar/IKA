"""Terrain micro-relief generator: deterministic, bounded, visual-only (simulation only)."""

import hashlib
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest
import yaml

PACKAGE = Path(__file__).resolve().parents[1]
SCRIPT = PACKAGE / "scripts" / "generate_terrain_relief.py"
CONFIG = PACKAGE / "config" / "terrain_relief.yaml"
CFG = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
FIELD_HALF_M = 15.0


def generate(out: Path) -> Path:
    subprocess.run([sys.executable, str(SCRIPT), str(CONFIG), str(out)], check=True)
    return out / "ika_terrain_relief"


@pytest.fixture(scope="module")
def model(tmp_path_factory):
    return generate(tmp_path_factory.mktemp("models"))


def vertices(model_dir: Path):
    with (model_dir / "meshes" / "terrain_relief.obj").open(encoding="utf-8") as obj:
        return [tuple(map(float, line.split()[1:])) for line in obj if line.startswith("v ")]


def test_config_is_simulation_only():
    assert CFG["status"] == "simulation_only"
    assert CFG["evidence_source"].endswith("not_site_survey")


def test_same_seed_gives_same_mesh(model, tmp_path):
    again = generate(tmp_path)
    digest = [hashlib.sha256((m / "meshes" / "terrain_relief.obj").read_bytes()).hexdigest() for m in (model, again)]
    assert digest[0] == digest[1]


def test_heights_bounded_and_field_covered(model):
    pts = vertices(model)
    heights = [z for _, _, z in pts]
    assert CFG["min_height_m"] - 1e-6 <= min(heights) and max(heights) <= CFG["max_height_m"] + 1e-6
    assert max(heights) - min(heights) > 0.02  # actually rough, not a flat sheet
    assert min(x for x, _, _ in pts) <= -FIELD_HALF_M and max(x for x, _, _ in pts) >= FIELD_HALF_M
    assert min(y for _, y, _ in pts) <= -FIELD_HALF_M and max(y for _, y, _ in pts) >= FIELD_HALF_M


def test_model_is_visual_only(model):
    sdf = ET.parse(model / "model.sdf").getroot()
    assert sdf.find(".//collision") is None
    assert sdf.find(".//visual/geometry/mesh/uri").text == "model://ika_terrain_relief/meshes/terrain_relief.obj"
    assert sdf.find(".//static").text == "true"
