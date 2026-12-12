"""Unit tests for scripts/generate_natural_terrain.py (natural terrain 2026-12-12, simulation only)."""

import importlib.util
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import numpy as np
import yaml

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "scripts"))
SPEC = importlib.util.spec_from_file_location("generate_natural_terrain", PKG / "scripts" / "generate_natural_terrain.py")
gen = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gen)
CONFIG = yaml.safe_load((PKG / "config" / "natural_terrain.yaml").read_text(encoding="utf-8"))
OUT = gen.generate(CONFIG)


def test_output_is_deterministic_and_valid_xml():
    sdf, manifest = OUT[:2]
    again = gen.generate(CONFIG)
    assert sdf == again[0] and manifest == again[1]
    assert all(np.array_equal(OUT[3][k]["heights"], again[3][k]["heights"]) for k in OUT[3])
    root = ET.fromstring(sdf)
    assert root.find("world").get("name") == "ika_survey_field"
    names = [m.get("name") for m in root.iter("model")] + [i.find("name").text for i in root.iter("include")]
    assert len(names) == len(set(names))


def test_every_include_has_its_model_files():
    sdf, _, files, _ = OUT
    for inc in ET.fromstring(sdf).iter("include"):
        model = inc.find("uri").text.split("//")[1]
        assert f"models/{model}/model.sdf" in files and f"models/{model}/model.config" in files


def test_terrain_is_not_flat_and_meets_the_plain():
    for t in OUT[1]["terrains"]:
        g = OUT[3][t["name"]]
        z = g["heights"]
        assert -0.02 < z[0, 0] <= 0.0 and -0.02 < z[-1, -1] <= 0.0      # the border sits on the plain
        assert t["slope_1m_deg"]["p50"] >= 8.0                          # no flat ramp world: it goes up and down
        assert t["max_height_m"] >= 5.0


def test_goals_are_reachable_on_the_ground_truth():
    truth = CONFIG["truth"]
    for t in OUT[1]["terrains"]:
        assert {g["name"] for g in t["goals"]} == {"summit", "traverse"}
        for g in t["goals"]:
            assert g["route_max_slope_deg"] <= truth["max_slope_deg"] + 0.5   # bilinear between grid cells
            assert g["route_m"] >= g["straight_m"] - 0.5
            assert g["route"][0] == [round(t["start"][0], 1), round(t["start"][1], 1)] or \
                math.hypot(g["route"][0][0] - t["start"][0], g["route"][0][1] - t["start"][1]) < 0.6
            for r in t["rocks"] + [{"xy": tr["xy"], "radius_m": tr["trunk_radius_m"]} for tr in t["trees"]]:
                d = math.hypot(g["xy"][0] - r["xy"][0], g["xy"][1] - r["xy"][1])
                assert d > r["radius_m"] + truth["clearance_m"] - 1e-6


def test_start_pad_is_clear_and_gentle():
    for t, cfg in zip(OUT[1]["terrains"], CONFIG["terrains"]):
        sx, sy = t["start"][:2]
        for r in t["rocks"]:
            assert math.hypot(r["xy"][0] - sx, r["xy"][1] - sy) >= cfg["start_clearance_m"]
        g = OUT[3][t["name"]]
        step = float(g["step"])
        i, j = int(round((sy - float(g["y0"])) / step)), int(round((sx - float(g["x0"])) / step))
        k = int(cfg["start_flat_m"] / step / math.sqrt(2))                # the square inside the pad radius
        pad = g["heights"][i - k:i + k + 1, j - k:j + k + 1]
        assert np.ptp(pad) < 0.02
        assert abs(float(pad[k, k]) - t["start"][2]) < 0.02


def test_textured_variant_has_its_own_model_names():
    sdf, manifest, files, _ = gen.generate(CONFIG, textured=True)
    gen.generate(CONFIG)                                   # leave the module state untextured for other tests
    assert manifest == OUT[1]                              # same geometry and goals
    assert all(rel.split("/")[1].startswith("texn_") for rel in files)
    for inc in ET.fromstring(sdf).iter("include"):
        assert inc.find("uri").text.startswith("model://texn_")
