"""Unit tests for scripts/generate_rough_terrain.py (MVP R16, simulation only)."""

import importlib.util
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np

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
    a, ma = gen.generate(CONFIG)[:2]
    b, mb = gen.generate(CONFIG)[:2]
    assert a == b and ma == mb
    root = ET.fromstring(a)
    assert root.find("world").get("name") == "ika_survey_field"
    names = [m.get("name") for m in root.iter("model")]
    assert len(names) == len(set(names))
    assert root.find("world/model[@name='ground_plane']/link/collision") is not None


def test_every_box_has_collision_equal_to_its_visual():
    sdf, _ = gen.generate(CONFIG)[:2]
    for model in ET.fromstring(sdf).iter("model"):
        col = model.find("link/collision/geometry/box/size")
        vis = model.find("link/visual/geometry/box/size")
        if col is not None:
            assert vis is not None and col.text == vis.text, model.get("name")


def test_pit_and_trench_are_real_holes_in_the_plateau():
    sdf, manifest = gen.generate(CONFIG)[:2]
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
    sdf, manifest = gen.generate(CONFIG)[:2]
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
    sdf, manifest = gen.generate(CONFIG)[:2]
    names = {b[0] for b in boxes(sdf)}
    assert "stair0_wall" in names
    open_side = [h for h in manifest["hazards"] if h["kind"] == "stair_open_side"]
    assert open_side and open_side[0]["drop_m"] > 0.5


def test_mountain_mesh_has_vertex_normals_and_tapers_to_the_ground():
    """EXP_TERRAIN_001 deneme 0: a DART/ODE collision mesh without normals crashed Gazebo."""
    _, manifest, files = gen.generate(CONFIG)
    obj = files["models/ika_rough_mountain/meshes/mountain.obj"]
    v = sum(1 for line in obj.splitlines() if line.startswith("v "))
    vn = sum(1 for line in obj.splitlines() if line.startswith("vn "))
    assert v == vn > 100
    face = next(line for line in obj.splitlines() if line.startswith("f "))
    assert "//" in face
    m = next(s for s in manifest["structures"] if s["kind"] == "mountain")
    h = m["grid"]["heights_m"]
    assert max(abs(x) for x in h[0] + h[-1] + [row[0] for row in h] + [row[-1] for row in h]) < 1e-3
    assert m["max_height_m"] > 1.5 and m["share_above_20_deg"] > 0.0


def test_mountain_features_sit_on_steep_flanks_only():
    """GLIM features (EXP_TERRAIN_004): boulders/trees only where the slope is at least min_slope_deg."""
    import numpy as np
    cfg = CONFIG["courses"]["mountain"]
    _, manifest, _ = gen.generate(CONFIG)
    mount = next(s for s in manifest["structures"] if s["kind"] == "mountain")
    xs, ys, z = gen.mountain_heights(cfg)
    gy, gx = np.gradient(z, xs[1] - xs[0])
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    flank = [f for f in mount["features"] if f["kind"] not in ("apron_tree", "summit_rock", "summit_tree")]
    rocks = [f for f in mount["features"] if f["kind"] in ("summit_rock", "summit_tree")]
    assert len(rocks) == cfg["features"]["summit_rocks"]["count"]
    ti, tj = np.unravel_index(np.argmax(z), z.shape)
    assert min(math.hypot(f["xy"][0] - xs[tj], f["xy"][1] - ys[ti]) for f in rocks) >= 3.0
    apron = [f for f in mount["features"] if f["kind"] == "apron_tree"]
    assert len(flank) == cfg["features"]["boulders"]["count"] + cfg["features"]["trees"]["count"]
    assert len(apron) == cfg["features"]["apron_trees"]["count"]
    start = CONFIG["starts"]["mountain"]
    assert min(math.hypot(f["xy"][0] - start[0], f["xy"][1] - start[1]) for f in apron) >= 3.0
    for f in flank:
        j, i = int(np.argmin(abs(xs - f["xy"][0]))), int(np.argmin(abs(ys - f["xy"][1])))
        assert slope[i, j] >= cfg["features"]["min_slope_deg"]
        near = (np.hypot(*np.meshgrid(xs - xs[j], ys - ys[i])) <= cfg["features"]["clear_radius_m"])
        assert slope[near].min() >= cfg["features"]["clear_min_slope_deg"] - 1e-6


def test_r18_lanes_rough_soil_gravel_grass_and_slippery_slab():
    sdf, manifest, files = gen.generate(CONFIG)
    root = ET.fromstring(sdf)
    s = {x["id"]: x for x in manifest["structures"]}
    rf = CONFIG["courses"]["rough_field"]
    mr = rf["micro_relief"]
    xs, ys, z = gen.micro_relief_heights(mr, 0.0, mr["length_m"], -rf["lane_width_m"] / 2, rf["lane_width_m"] / 2)
    # the border lies sink_m below the ground plane (never coplanar), the inside is lifted >= 0
    assert abs(z[0, :].max() + mr["sink_m"]) < 1e-9 and abs(z[:, -1].max() + mr["sink_m"]) < 1e-9
    assert z.max() <= 2 * sum(a for _, a in mr["waves"]) + 1e-9
    assert s["micro_relief"]["max_slope_deg"] < CONFIG["courses"]["rough_field"].get("max_slope_deg", 18.0)
    assert "models/ika_micro_relief/meshes/ika_micro_relief.obj" in files
    # gravel: one static mesh model, every stone vertex inside the patch and below the 0.15 m obstacle band
    assert root.find("world/include[name='gravel_patch']") is not None
    (gx0, gy0), (gx1, _), (_, gy1) = s["gravel"]["polygon"][0], s["gravel"]["polygon"][1], s["gravel"]["polygon"][2]
    v = np.array([list(map(float, ln.split()[1:])) for ln in files["models/ika_gravel/meshes/ika_gravel.obj"].splitlines()
                  if ln.startswith("v ")])
    assert len(v) == 120 * s["gravel"]["stones"] > 0                    # 40 triangles per rounded stone
    assert v[:, 0].min() >= gx0 - 0.05 and v[:, 0].max() <= gx1 + 0.05
    assert v[:, 1].min() >= gy0 - 0.05 and v[:, 1].max() <= gy1 + 0.05 and v[:, 2].max() < 0.15 and v[:, 2].min() >= -0.011
    assert "<collision" in files["models/ika_gravel/model.sdf"]
    # grass: one visual mesh only, nothing the tracks can touch
    assert root.find("world/include[name='grass_patch']") is not None
    assert "<collision" not in files["models/ika_grass/model.sdf"] and "<visual" in files["models/ika_grass/model.sdf"]
    # slippery slab: its own low friction, thin, rim below the ground
    slab = files["models/ika_slippery_lane/model.sdf"]
    assert f"<mu>{CONFIG['courses']['slippery_field']['mu']}</mu>" in slab
    for key in ("rough_field", "grass_field", "slippery_field", "plain"):
        assert key in manifest["starts"]


def test_tall_grass_lane_is_see_through_cover_with_rigid_stakes_hidden_in_it():
    """V2 (docs/15_research/VEGETATION_TRAVERSABILITY.md): grass the tracks pass, stakes they must not."""
    sdf, manifest, files = gen.generate(CONFIG)
    root = ET.fromstring(sdf)
    cfg = CONFIG["courses"]["tall_grass_field"]
    s = {x["id"]: x for x in manifest["structures"]}
    assert root.find("world/include[name='tall_grass_patch']") is not None
    grass = files["models/ika_tall_grass/model.sdf"]
    assert "<collision" not in grass and "<visual" in grass
    v = np.array([list(map(float, ln.split()[1:])) for ln in files["models/ika_tall_grass/meshes/ika_tall_grass.obj"].splitlines()
                  if ln.startswith("v ")])
    assert 0.6 * cfg["height_m"][0] * 0.9 < v[:, 2].max() <= cfg["height_m"][1] * 1.01   # blades lean a little
    (x0, y0), (x1, _), (_, y1) = s["tall_grass"]["polygon"][0], s["tall_grass"]["polygon"][1], s["tall_grass"]["polygon"][2]
    stakes = [h for h in manifest["hazards"] if h["kind"] == "stake" and h["id"].startswith("tall_grass_")]
    assert len(stakes) == len(cfg["stakes"]["xy"])   # the low grass lane (v0.8) hides its own stakes
    for st in stakes:
        model = root.find(f"world/model[@name='{st['id']}']")
        assert model is not None and model.find("link/collision/geometry/cylinder") is not None   # rigid
        assert x0 < st["xy"][0] < x1 and y0 < st["xy"][1] < y1                                  # hidden in the grass
        assert cfg["stakes"]["height_m"][0] <= st["height_m"] <= cfg["stakes"]["height_m"][1]
    assert "tall_grass_field" in manifest["starts"]


def test_v07_keeps_every_v06_object_in_place():
    """Adding the tall grass lane (v0.7) must not move any earlier object (R18 results stay comparable)."""
    old = {k: v for k, v in CONFIG["courses"].items() if k != "tall_grass_field"}
    old_cfg = {**CONFIG, "courses": old,
               "starts": {k: v for k, v in CONFIG["starts"].items() if k != "tall_grass_field"},
               "scatter": {**CONFIG["scatter"], "margins": CONFIG["scatter"]["margins"][:2]}}
    models = lambda sdf: {m.get("name"): ET.tostring(m) for m in ET.fromstring(sdf).iter("model")}
    before, after = models(gen.generate(old_cfg)[0]), models(gen.generate(CONFIG)[0])
    assert before and all(after.get(k) == v for k, v in before.items())


def test_tall_grass_enclosure_leaves_only_the_way_through_the_grass():
    sdf, manifest, _ = gen.generate(CONFIG)
    root = ET.fromstring(sdf)
    walls = [m for m in root.iter("model") if m.get("name", "").startswith("tall_grass_wall_")]
    assert len(walls) == 4 and all(m.find("link/collision/geometry/box") is not None for m in walls)
    enc = next(s for s in manifest["structures"] if s["id"] == "tall_grass_enclosure")
    xs, ys = [p[0] for p in enc["polygon"]], [p[1] for p in enc["polygon"]]
    start, goal = manifest["starts"]["tall_grass_field"], next(s for s in manifest["structures"] if s["id"] == "tall_grass_field_goal")["xy"]
    for x, y in (start[:2], goal):
        assert min(xs) < x < max(xs) and min(ys) < y < max(ys)       # both inside the walls


def test_v09_ditch_lane_keeps_every_earlier_object_and_has_a_narrow_trench_and_a_walled_dip():
    """EXP_TERRAIN_009: the ditch lane adds models only; the trench is a real gap down to the ground of the
    configured width, the dip walls reach the deck height, and the only access to the deck is its ramp."""
    old_cfg = {**CONFIG, "courses": {k: v for k, v in CONFIG["courses"].items() if k != "ditch_field"},
               "starts": {k: v for k, v in CONFIG["starts"].items() if k != "ditch_field"}}
    models = lambda sdf: {m.get("name"): ET.tostring(m) for m in ET.fromstring(sdf).iter("model")}
    before, (sdf, manifest, _) = models(gen.generate(old_cfg)[0]), gen.generate(CONFIG)
    after = models(sdf)
    assert before and all(after.get(k) == v for k, v in before.items())
    added = set(after) - set(before)
    assert added and all(k.startswith("ditch_") for k in added)
    cfg = CONFIG["courses"]["ditch_field"]
    b = {name: (x, z, sx, sz) for name, x, y, z, p, sx, sy, sz in boxes(sdf) if name.startswith("ditch_deck")}
    a_east = b["ditch_deck_a"][0] + b["ditch_deck_a"][2] / 2
    b_west = b["ditch_deck_b"][0] - b["ditch_deck_b"][2] / 2
    assert math.isclose(b_west - a_east, cfg["trench_width_m"], abs_tol=1e-3)
    for x, z, sx, sz in b.values():
        assert math.isclose(z + sz / 2, cfg["deck_height_m"], abs_tol=1e-3)
    s = {x["id"]: x for x in manifest["structures"]}
    dip = s["ditch_dip"]
    run = cfg["deck_height_m"] / math.tan(math.radians(cfg["dip"]["deg"]))
    assert math.isclose(dip["x_down"][1] - dip["x_down"][0], run, abs_tol=1e-3)
    assert math.isclose(dip["x_bottom"][1] - dip["x_bottom"][0], cfg["dip"]["bottom_m"], abs_tol=1e-3)
    assert "ditch_field" in manifest["starts"]
    goal = s["ditch_field_goal"]["xy"]
    assert dip["x_up"][1] < goal[0] < s["ditch_deck"]["polygon"][1][0]


def test_v010_ditch_lane_is_walled_so_the_only_ground_route_is_the_start_pocket():
    """EXP_TERRAIN_012: v0.10 changes only the ditch lane's walls (v0.9's dip walls give way to an enclosure flush
    with the deck sides and its east end, around the start pocket); every other model is byte-identical."""
    v09 = {**CONFIG, "courses": {**CONFIG["courses"], "ditch_field": {
        k: v for k, v in CONFIG["courses"]["ditch_field"].items() if k != "enclosure"}}}
    models = lambda sdf: {m.get("name"): ET.tostring(m) for m in ET.fromstring(sdf).iter("model")}
    before, (sdf, manifest, _) = models(gen.generate(v09)[0]), gen.generate(CONFIG)
    after = models(sdf)
    assert set(before) - set(after) == {"ditch_dip_wall_s", "ditch_dip_wall_n"}
    assert set(after) - set(before) == {"ditch_wall_s", "ditch_wall_n", "ditch_wall_w", "ditch_wall_e"}
    assert all(after[k] == v for k, v in before.items() if k in after)
    cfg = CONFIG["courses"]["ditch_field"]
    enc, half = cfg["enclosure"], cfg["lane_width_m"] / 2
    walls = {name: (x, y, z, sx, sy, sz) for name, x, y, z, p, sx, sy, sz in boxes(sdf) if name.startswith("ditch_wall_")}
    oy = cfg["origin"][1]
    assert all(math.isclose(z + sz / 2, enc["height_m"], abs_tol=1e-3) for x, y, z, sx, sy, sz in walls.values())
    assert enc["height_m"] > cfg["deck_height_m"]
    assert math.isclose(walls["ditch_wall_n"][1] - walls["ditch_wall_n"][4] / 2, oy + half, abs_tol=1e-3)  # flush
    assert math.isclose(walls["ditch_wall_s"][1] + walls["ditch_wall_s"][4] / 2, oy - half, abs_tol=1e-3)
    s = {x["id"]: x for x in manifest["structures"]}
    start, goal = manifest["starts"]["ditch_field"], s["ditch_field_goal"]["xy"]
    x_w = walls["ditch_wall_w"][0] + walls["ditch_wall_w"][3] / 2
    x_e = walls["ditch_wall_e"][0] - walls["ditch_wall_e"][3] / 2
    assert x_w < start[0] < cfg["origin"][0] and goal[0] < x_e          # start in the pocket, goal inside
    assert goal[0] - cfg["origin"][0] > 5.0 + 1.0                        # pocket ground beyond the 5 m fallback


def test_v012_walled_ramp_lane_adds_only_its_own_models_and_the_only_way_is_over_the_ramp():
    """EXP_NAV_006: v0.12 adds a 25 deg ramp lane walled on both sides (start pocket west, goal pocket east);
    every earlier model is byte-identical."""
    v010 = {**CONFIG, "courses": {k: v for k, v in CONFIG["courses"].items() if k != "walled_ramp"},
            "starts": {k: v for k, v in CONFIG["starts"].items() if k != "walled_ramp"}}
    models = lambda sdf: {m.get("name"): ET.tostring(m) for m in ET.fromstring(sdf).iter("model")}
    v012 = {**CONFIG, "courses": {**CONFIG["courses"], "walled_ramp": {
        k: v for k, v in CONFIG["courses"]["walled_ramp"].items() if k not in ("posts", "ribs")}}}   # v0.13/14: own tests
    before, (sdf, manifest, _) = models(gen.generate(v010)[0]), gen.generate(v012)
    after = models(sdf)
    assert set(before) <= set(after) and all(after[k] == v for k, v in before.items())
    assert set(after) - set(before) == {"walled_ramp_up", "walled_ramp_top", "walled_ramp_down", "walled_ramp_wall_s",
                                        "walled_ramp_wall_n", "walled_ramp_wall_w", "walled_ramp_wall_e"}
    cfg = CONFIG["courses"]["walled_ramp"]
    half, oy = cfg["lane_width_m"] / 2, cfg["origin"][1]
    walls = {name: (x, y, z, sx, sy, sz) for name, x, y, z, p, sx, sy, sz in boxes(sdf)
             if name.startswith("walled_ramp_wall_")}
    assert all(math.isclose(z + sz / 2, cfg["wall_height_m"], abs_tol=1e-3) for x, y, z, sx, sy, sz in walls.values())
    assert cfg["wall_height_m"] > cfg["height_m"]
    assert math.isclose(walls["walled_ramp_wall_n"][1] - walls["walled_ramp_wall_n"][4] / 2, oy + half, abs_tol=1e-3)
    assert math.isclose(walls["walled_ramp_wall_s"][1] + walls["walled_ramp_wall_s"][4] / 2, oy - half, abs_tol=1e-3)
    s = {x["id"]: x for x in manifest["structures"]}
    lane, goal, start = s["walled_ramp"], s["walled_ramp_goal"]["xy"], manifest["starts"]["walled_ramp"]
    x_w = walls["walled_ramp_wall_w"][0] + walls["walled_ramp_wall_w"][3] / 2
    x_e = walls["walled_ramp_wall_e"][0] - walls["walled_ramp_wall_e"][3] / 2
    assert x_w < start[0] < lane["x_up"][0] and lane["x_down"][1] < goal[0] < x_e
    run = cfg["height_m"] / math.tan(math.radians(cfg["deg"]))
    assert math.isclose(lane["x_up"][1] - lane["x_up"][0], run, abs_tol=1e-3)
    assert math.isclose(lane["x_down"][1] - lane["x_down"][0], run, abs_tol=1e-3)
    assert math.hypot(220.0 - cfg["origin"][0], 0.0 - oy) > 160.0           # far from the Z6 plain start


def test_v013_walled_ramp_posts_stand_on_the_side_walls_outside_the_lane_and_nothing_else_changes():
    """EXP_NAV_006: v0.13 adds only seeded posts on the walled ramp lane's side wall tops (LiDAR features along
    the walled corridor, as the ditch lane's v0.11); every other model is byte-identical, no post is in the lane."""
    cfg = CONFIG["courses"]["walled_ramp"]
    v012 = {**CONFIG, "courses": {**CONFIG["courses"], "walled_ramp": {k: v for k, v in cfg.items() if k != "posts"}}}
    models = lambda sdf: {m.get("name"): ET.tostring(m) for m in ET.fromstring(sdf).iter("model")}
    before, sdf = models(gen.generate(v012)[0]), gen.generate(CONFIG)[0]
    after = models(sdf)
    assert all(after[k] == v for k, v in before.items())
    added = set(after) - set(before)
    assert added and all(name.startswith("walled_ramp_post_") for name in added)
    posts = [b for b in boxes(sdf) if b[0].startswith("walled_ramp_post_")]
    assert {name.split("_")[3] for name, *_ in posts} == {"s", "n"}
    half, oy, hw = cfg["lane_width_m"] / 2, cfg["origin"][1], cfg["wall_height_m"]
    lo, hi = cfg["posts"]["height_m"]
    walls = {name: (x, sx) for name, x, y, z, p, sx, sy, sz in boxes(sdf) if name.startswith("walled_ramp_wall_")}
    x_w = walls["walled_ramp_wall_w"][0] + walls["walled_ramp_wall_w"][1] / 2
    x_e = walls["walled_ramp_wall_e"][0] - walls["walled_ramp_wall_e"][1] / 2
    for name, x, y, z, p, sx, sy, sz in posts:
        assert abs(y - oy) - sy / 2 >= half - 1e-3                      # outside the lane
        assert math.isclose(z - sz / 2, hw, abs_tol=1e-3) and lo - 1e-3 <= sz <= hi + 1e-3   # stands on the wall top
        assert x_w - 1e-3 <= x - sx / 2 and x + sx / 2 <= x_e + 1e-3


def test_v014_walled_ramp_ribs_line_the_inner_wall_faces_shallow_and_nothing_else_changes():
    """EXP_NAV_006: v0.14 adds only seeded shallow ribs on the walled ramp lane's side walls' inner faces (features
    at the LiDAR's height along the corridor); every other model is byte-identical."""
    cfg = CONFIG["courses"]["walled_ramp"]
    v013 = {**CONFIG, "courses": {**CONFIG["courses"], "walled_ramp": {k: v for k, v in cfg.items() if k != "ribs"}}}
    models = lambda sdf: {m.get("name"): ET.tostring(m) for m in ET.fromstring(sdf).iter("model")}
    before, sdf = models(gen.generate(v013)[0]), gen.generate(CONFIG)[0]
    after = models(sdf)
    assert all(after[k] == v for k, v in before.items())
    added = set(after) - set(before)
    assert added and all(name.startswith("walled_ramp_rib_") for name in added)
    ribs = [b for b in boxes(sdf) if b[0].startswith("walled_ramp_rib_")]
    assert {name.split("_")[3] for name, *_ in ribs} == {"s", "n"}
    half, oy, hw, depth = cfg["lane_width_m"] / 2, cfg["origin"][1], cfg["wall_height_m"], cfg["ribs"]["depth_m"]
    lo, hi = cfg["ribs"]["width_m"]
    for name, x, y, z, p, sx, sy, sz in ribs:
        assert math.isclose(abs(y - oy) + sy / 2, half, abs_tol=1e-3)          # flush with the wall's inner face
        assert math.isclose(sy, depth, abs_tol=1e-3) and lo - 1e-3 <= sx <= hi + 1e-3
        assert math.isclose(z - sz / 2, 0.0, abs_tol=1e-3) and math.isclose(sz, hw, abs_tol=1e-3)
    assert cfg["lane_width_m"] - 2 * depth >= 2.5                              # the lane stays wide enough to turn
