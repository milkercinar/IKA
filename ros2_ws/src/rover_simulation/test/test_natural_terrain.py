"""Unit tests for scripts/generate_natural_terrain.py (natural terrain 2026-12-12; second world natural_terrain_2
and third world natural_terrain_3 2026-12-13; simulation only)."""

import importlib.util
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import numpy as np
import pytest
import yaml

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "scripts"))
SPEC = importlib.util.spec_from_file_location("generate_natural_terrain", PKG / "scripts" / "generate_natural_terrain.py")
gen = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gen)
WORLDS = {}
for _file in ("natural_terrain.yaml", "natural_terrain_2.yaml", "natural_terrain_3.yaml"):
    _cfg = yaml.safe_load((PKG / "config" / _file).read_text(encoding="utf-8"))
    WORLDS[_file] = (_cfg, gen.generate(_cfg))
world = pytest.mark.parametrize("CONFIG,OUT", list(WORLDS.values()), ids=list(WORLDS))


def test_worlds_do_not_share_terrain_or_model_names():
    names = [t["name"] for _, out in WORLDS.values() for t in out[1]["terrains"]]
    files = [rel for _, out in WORLDS.values() for rel in out[2]]
    assert len(names) == len(set(names)) and len(files) == len(set(files))
    assert "world" not in WORLDS["natural_terrain.yaml"][1][1]                 # the first world's manifest is unchanged
    assert WORLDS["natural_terrain_2.yaml"][1][1]["world"] == "natural_terrain_2.sdf"
    assert WORLDS["natural_terrain_3.yaml"][1][1]["world"] == "natural_terrain_3.sdf"


def test_terraces_make_benches_and_keep_breaks():
    """natural_terrain_3 benches: flat treads and risers steeper than the slope, the natural slope kept in the
    breaks (the ways up)."""
    x = np.arange(0.0, 40.01, 0.25)
    X, _ = np.meshgrid(x, x)
    Z = 0.1 * X
    out = gen.terraced({"step_m": 0.3, "bench_share": 0.6, "break_wavelength_m": 12.0, "break_share": 0.45},
                       np.random.default_rng(1), Z.shape, 0.25, Z)
    gx = np.gradient(out, 0.25, axis=1)
    assert (np.abs(gx) < 0.02).mean() > 0.1                    # treads
    assert np.quantile(gx, 0.99) > 0.25                        # risers: 0.1 / (1 - bench_share)
    assert (np.abs(gx - 0.1) < 0.01).mean() > 0.3              # breaks keep the natural slope
    assert np.abs(out - Z).max() <= 0.3                        # never more than one step off the surface


@world
def test_output_is_deterministic_and_valid_xml(CONFIG, OUT):
    sdf, manifest = OUT[:2]
    again = gen.generate(CONFIG)
    assert sdf == again[0] and manifest == again[1]
    assert all(np.array_equal(OUT[3][k]["heights"], again[3][k]["heights"]) for k in OUT[3])
    root = ET.fromstring(sdf)
    assert root.find("world").get("name") == "ika_survey_field"
    names = [m.get("name") for m in root.iter("model")] + [i.find("name").text for i in root.iter("include")]
    assert len(names) == len(set(names))


@world
def test_every_include_has_its_model_files(CONFIG, OUT):
    sdf, _, files, _ = OUT
    for inc in ET.fromstring(sdf).iter("include"):
        model = inc.find("uri").text.split("//")[1]
        assert f"models/{model}/model.sdf" in files and f"models/{model}/model.config" in files


@world
def test_terrain_is_not_flat_and_meets_the_plain(CONFIG, OUT):
    for t in OUT[1]["terrains"]:
        g = OUT[3][t["name"]]
        z = g["heights"]
        assert -0.02 < z[0, 0] <= 0.0 and -0.02 < z[-1, -1] <= 0.0      # the border sits on the plain
        assert t["slope_1m_deg"]["p50"] >= 8.0                          # no flat ramp world: it goes up and down
        assert t["max_height_m"] >= 5.0


@world
def test_goals_are_reachable_on_the_ground_truth(CONFIG, OUT):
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


@world
def test_start_pad_is_clear_and_gentle(CONFIG, OUT):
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


@world
def test_textured_variant_has_its_own_model_names(CONFIG, OUT):
    sdf, manifest, files, _ = gen.generate(CONFIG, textured=True)
    gen.generate(CONFIG)                                   # leave the module state untextured for other tests
    assert manifest == OUT[1]                              # same geometry and goals
    assert all(rel.split("/")[1].startswith("texn_") for rel in files)
    for inc in ET.fromstring(sdf).iter("include"):
        assert inc.find("uri").text.startswith("model://texn_")


def test_ridge_goals_fit_the_body():
    """natural_terrain_3 (2026-12-13, EXP_TERRAIN_NAT_012 W): with body_halfwidth_m the ridge summit is still the crest
    top and every route point keeps the body half-width from ground steeper than the truth slope (point reachability
    put the old summit at the edge of > 27 deg flanks)."""
    cfg, out = WORLDS["natural_terrain_3.yaml"]
    truth = cfg["truth"]
    assert truth["body_halfwidth_m"] >= 0.486                      # padded hull half-width (nav2_simulation.yaml)
    ridge = next(t for t in out[1]["terrains"] if t["name"] == "ridge")
    g = out[3]["ridge"]
    Z, step = g["heights"].astype(float), float(g["step"])
    smooth = gen.gaussian_filter(Z, truth["slope_smooth_m"] / step)
    gy, gx = np.gradient(smooth, step)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    summit = next(q for q in ridge["goals"] if q["name"] == "summit")
    assert summit["z_m"] >= 0.9 * ridge["max_height_m"]            # the crest, not a knoll near the start
    r = int(math.ceil(truth["body_halfwidth_m"] / step))
    for goal in ridge["goals"]:
        for x, y in goal["route"][1:-1]:
            j, i = int(round((x - float(g["x0"])) / step)), int(round((y - float(g["y0"])) / step))
            win = slope[i - r:i + r + 1, j - r:j + r + 1]
            assert np.percentile(win, 90) <= truth["max_slope_deg"] + 3.0, (goal["name"], x, y)
