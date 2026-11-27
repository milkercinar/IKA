"""Unit tests for scripts/generate_rough_terrain.py (MVP R16, simulation only)."""

import importlib.util
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import yaml

PKG = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("generate_rough_terrain", PKG / "scripts" / "generate_rough_terrain.py")
gen = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gen)
CONFIG = yaml.safe_load((PKG / "config" / "rough_terrain.yaml").read_text(encoding="utf-8"))


def boxes(sdf):
    out = []
    for model in ET.fromstring(sdf).iter("model"):
        pose = model.find("pose")
        size = model.find("link/collision/geometry/box/size")
        if pose is None or size is None:
            continue
        x, y, z, r, p, w = map(float, pose.text.split())
        sx, sy, sz = map(float, size.text.split())
        out.append((model.get("name"), x, y, z, p, sx, sy, sz))
    return out


def test_output_is_deterministic_and_valid_xml():
    a, ma = gen.generate(CONFIG)
    b, mb = gen.generate(CONFIG)
    assert a == b and ma == mb
    root = ET.fromstring(a)
    assert root.find("world").get("name") == "ika_survey_field"
    names = [m.get("name") for m in root.iter("model")]
    assert len(names) == len(set(names))
    assert root.find("world/model[@name='ground_plane']/link/collision") is not None


def test_every_box_has_collision_equal_to_its_visual():
    sdf, _ = gen.generate(CONFIG)
    for model in ET.fromstring(sdf).iter("model"):
        col = model.find("link/collision/geometry/box/size")
        vis = model.find("link/visual/geometry/box/size")
        if col is not None:
            assert vis is not None and col.text == vis.text, model.get("name")


def test_pit_and_trench_are_real_holes_in_the_plateau():
    sdf, manifest = gen.generate(CONFIG)
    hazards = {h["id"]: h for h in manifest["hazards"]}
    for hid in ("plateau_pit", "plateau_trench"):
        (x0, y0), _, (x1, y1), _ = hazards[hid]["polygon"]
        for name, x, y, z, p, sx, sy, sz in boxes(sdf):
            if not name.startswith("plateau_") or name == "plateau_access":
                continue
            # no plateau box overlaps the hole interior
            assert x + sx / 2 <= x0 + 1e-6 or x - sx / 2 >= x1 - 1e-6 or y + sy / 2 <= y0 + 1e-6 or \
                y - sy / 2 >= y1 - 1e-6, (hid, name)


def test_ramp_tops_reach_the_platform_height_at_the_stated_angle():
    sdf, manifest = gen.generate(CONFIG)
    found = {b[0]: b for b in boxes(sdf)}
    for lane in (s for s in manifest["structures"] if s["kind"] == "ramp_lane"):
        name, x, y, z, pitch, sx, sy, sz = found[f"slope_{lane['deg']}_up"]
        assert math.degrees(-pitch) == __import__("pytest").approx(lane["deg"], abs=1e-3)
        # top face end at x_up[1] is at height_m
        th = -pitch
        top_end_x = x + math.cos(th) * sx / 2 - math.sin(th) * sz / 2
        top_end_z = z + math.sin(th) * sx / 2 + math.cos(th) * sz / 2
        assert top_end_x == __import__("pytest").approx(lane["x_up"][1], abs=0.01)
        assert top_end_z == __import__("pytest").approx(lane["height_m"], abs=0.01)


def test_stairs_have_an_open_side_hazard_and_a_wall():
    sdf, manifest = gen.generate(CONFIG)
    names = {b[0] for b in boxes(sdf)}
    assert "stair0_wall" in names
    open_side = [h for h in manifest["hazards"] if h["kind"] == "stair_open_side"]
    assert open_side and open_side[0]["drop_m"] > 0.5
