"""Unit tests for scripts/terrain_hazards.py (MVP R16 rough terrain, simulation placeholders)."""

import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location(
    "terrain_hazards", Path(__file__).resolve().parents[1] / "scripts" / "terrain_hazards.py")
th = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(th)

RES = 0.2
MAX_STEP = 0.2


def grid(n=40):
    return np.zeros((n, n)), np.ones((n, n), dtype=bool)


def test_flat_ground_and_a_climbable_ramp_have_no_step_hazard():
    ground, seen = grid()
    assert not th.step_hazard(ground, seen, MAX_STEP).any()
    ramp = np.tile(np.arange(40) * RES * math.tan(math.radians(30.0)), (40, 1))  # 0.115 m per cell
    assert not th.step_hazard(ramp, seen, MAX_STEP).any()


def test_a_drop_off_marks_both_sides_of_the_edge():
    ground, seen = grid()
    ground[:, 20:] = -1.0                                       # cliff: 1 m drop at column 20
    hazard = th.step_hazard(ground, seen, MAX_STEP)
    assert hazard[:, 19].all() and hazard[:, 20].all()          # rim and foot
    assert not hazard[:, :18].any() and not hazard[:, 22:].any()


def test_a_low_curb_passes_and_a_high_one_is_a_hazard():
    ground, seen = grid()
    ground[:, 20:] = 0.15
    assert not th.step_hazard(ground, seen, MAX_STEP).any()
    ground[:, 20:] = 0.25
    assert th.step_hazard(ground, seen, MAX_STEP)[:, 19:21].all()


def test_steps_to_unseen_cells_are_not_counted():
    ground, seen = grid()
    ground[:, 20:] = -5.0
    seen[:, 20:] = False                                        # the far side was never seen
    assert not th.step_hazard(ground, seen, MAX_STEP).any()     # that case is the shadow rule


def test_view_sector_is_an_annulus_ahead_of_the_pose():
    cx, cy = th.cell_centres((60, 60), -6.0, RES)
    view = th.view_sector(cx, cy, 0.0, 0.0, 0.0, 1.0, 4.0, math.radians(60.0))
    assert view[np.argmin(abs(cy[:, 0])), np.argmin(abs(cx[0] - 2.5))]       # 2.5 m ahead
    assert not view[np.argmin(abs(cy[:, 0])), np.argmin(abs(cx[0] + 2.5))]   # behind
    assert not view[np.argmin(abs(cy[:, 0])), np.argmin(abs(cx[0] - 0.5))]   # too close
    assert not view[np.argmin(abs(cy[:, 0])), np.argmin(abs(cx[0] - 5.0))]   # too far
    turned = th.view_sector(cx, cy, 0.0, 0.0, math.pi / 2, 1.0, 4.0, math.radians(60.0))
    assert turned[np.argmin(abs(cy[:, 0] - 2.5)), np.argmin(abs(cx[0]))]     # now left is ahead


def test_view_sector_min_forward_drops_only_the_cells_behind_the_sensor_plane():
    """EXP_NAV_037: with min_forward the sector keeps only cells in front of the LiDAR's mount plane."""
    cx, cy = th.cell_centres((60, 60), -6.0, RES)
    full = th.view_sector(cx, cy, 0.0, 0.0, 0.0, 1.0, 4.0, math.radians(60.0))
    front = th.view_sector(cx, cy, 0.0, 0.0, 0.0, 1.0, 4.0, math.radians(60.0), 0.68)
    assert np.array_equal(full, th.view_sector(cx, cy, 0.0, 0.0, 0.0, 1.0, 4.0, math.radians(60.0), None))
    assert not (front & ~full).any()                               # never more than the sector
    assert np.array_equal(front, full & (cx >= 0.68))              # yaw 0: exactly the cells ahead of x 0.68
    yaw = math.radians(-96.0)                                      # turned as at the start lock
    side = (th.view_sector(cx, cy, 0.0, 0.0, yaw, 1.0, 4.0, math.radians(60.0))
            & ~th.view_sector(cx, cy, 0.0, 0.0, yaw, 1.0, 4.0, math.radians(60.0), 0.68))
    assert side[np.argmin(abs(cy[:, 0] + 0.5)), np.argmin(abs(cx[0] + 0.9))]  # the cell beside the hull
    turned = th.view_sector(cx, cy, 1.0, 2.0, -math.pi / 2, 1.0, 4.0, math.radians(60.0), 0.68)
    assert np.array_equal(turned, th.view_sector(cx, cy, 1.0, 2.0, -math.pi / 2, 1.0, 4.0, math.radians(60.0))
                          & (2.0 - cy >= 0.68))


def _turn_then_drive(min_forward, only_near=None, at=(0.0, 0.0)):
    """Start lock (probe039 run 2): the rover turns in place from 0 to -96 deg at the start, then drives 0.15 m.
    The LiDAR returns ground from 0.6 m ahead of base_link at each pose; cells beside the start hull are never
    seen. Returns the shadow cells as rounded (x, y)."""
    cx, cy = th.cell_centres((60, 60), -6.0, RES)
    ax, ay = at
    poses = [(ax, ay, math.radians(a)) for a in range(0, -97, -4)] + [(ax, ay, math.radians(-96))] * 3 \
        + [(ax + 0.03 * k / 5, ay - 0.15 * k / 5, math.radians(-96)) for k in range(1, 6)]
    observed = np.zeros(cx.shape, dtype=bool)
    driven = np.zeros(cx.shape, dtype=bool)
    views = np.zeros(cx.shape, dtype=np.int32)
    for x, y, yaw in poses:
        ahead = (cx - x) * math.cos(yaw) + (cy - y) * math.sin(yaw)
        observed |= (ahead >= 0.6) & (np.hypot(cx - x, cy - y) <= 6.0)
        driven |= th.footprint_cells(cx, cy, x, y, yaw, (-0.7, -0.44), (0.9, 0.44))
        for _ in range(2):
            views += th.view_sector(cx, cy, x, y, yaw, 1.0, 4.0, math.radians(60.0), min_forward, only_near)
    shadow = th.shadow_hazard(observed, views, driven, 3, low_edge=observed)
    return {(round(float(cx[i, j]), 1), round(float(cy[i, j]), 1)) for i, j in zip(*np.where(shadow))}


def test_turning_at_the_start_makes_no_shadow_behind_the_sensor_plane():
    assert _turn_then_drive(None) == {(-0.9, -0.5)}   # the start-lock cell of probe039 run 2
    assert _turn_then_drive(0.68) == set()


def test_start_radius_limits_the_sensor_plane_rule_to_the_start():
    """EXP_NAV_039: near the start pose as EXP_NAV_037; 4 m away the same turn gives the old shadow (the
    sector unchanged there, as on the mountain flanks)."""
    assert _turn_then_drive(0.68, (0.0, 0.0, 1.5)) == set()
    assert _turn_then_drive(None, at=(-4.0, 2.0)) == {(-4.9, 1.5)}
    assert _turn_then_drive(0.68, (0.0, 0.0, 1.5), at=(-4.0, 2.0)) == {(-4.9, 1.5)}
    assert _turn_then_drive(0.68, at=(-4.0, 2.0)) == set()   # everywhere (EXP_NAV_037)


def test_a_drop_ahead_is_still_a_shadow_with_min_forward():
    cx, cy = th.cell_centres((60, 60), -6.0, RES)
    observed = cx < 2.0
    driven = np.zeros_like(observed)
    views = np.zeros(observed.shape, dtype=np.uint16)
    for _ in range(3):
        views += th.view_sector(cx, cy, 0.0, 0.0, 0.0, 1.0, 4.0, math.radians(60.0), 0.68)
    shadow = th.shadow_hazard(observed, views, driven, 3)
    row = np.argmin(abs(cy[:, 0]))
    assert shadow[row, np.argmin(abs(cx[0] - 2.5))]


def test_a_cliff_beyond_the_edge_becomes_a_shadow_once_viewed_enough():
    cx, cy = th.cell_centres((60, 60), -6.0, RES)
    observed = cx < 2.0                                          # ground returns end 2 m ahead (drop)
    driven = np.zeros_like(observed)
    views = np.zeros(observed.shape, dtype=np.uint16)
    for _ in range(3):
        views += th.view_sector(cx, cy, 0.0, 0.0, 0.0, 1.0, 4.0, math.radians(60.0))
    shadow = th.shadow_hazard(observed, views, driven, 3)
    row = np.argmin(abs(cy[:, 0]))
    assert shadow[row, np.argmin(abs(cx[0] - 2.5))]              # just past the edge, in view
    assert not shadow[row, np.argmin(abs(cx[0] - 5.0))]          # far unknown stays unknown
    assert not th.shadow_hazard(observed, views, driven, 4).any()  # not enough views yet
    seen_later = observed | (cx < 3.0)
    assert not th.shadow_hazard(seen_later, views, driven, 3)[row, np.argmin(abs(cx[0] - 2.5))]


def test_driven_cells_are_never_shadows():
    cx, cy = th.cell_centres((60, 60), -6.0, RES)
    body = th.footprint_cells(cx, cy, 2.5, 0.0, 0.0, (-0.7, -0.44), (0.9, 0.44))
    assert body.sum() > 10
    observed = np.zeros(cx.shape, dtype=bool)
    views = np.full(cx.shape, 5, dtype=np.uint16)
    shadow = th.shadow_hazard(observed, views, body, 3)
    assert not (shadow & body).any() and shadow.any()


def test_footprint_rotates_with_the_pose():
    cx, cy = th.cell_centres((60, 60), -6.0, RES)
    ahead = th.footprint_cells(cx, cy, 0.0, 0.0, 0.0, (-0.7, -0.44), (0.9, 0.44))
    left = th.footprint_cells(cx, cy, 0.0, 0.0, math.pi / 2, (-0.7, -0.44), (0.9, 0.44))
    assert ahead.sum() == left.sum()
    assert cx[ahead].max() > 0.7 and cy[left].max() > 0.7 and cx[left].max() < 0.5


def test_ring_gaps_are_filled_but_holes_keep_their_interior():
    ground, seen = grid()
    ground[:] = np.tile(np.arange(40) * RES * math.tan(math.radians(25.0)), (40, 1))  # 25 deg slope
    seen[::3, :] = False                                         # single-row gaps between rings
    filled, height = th.fill_gaps(ground, seen)
    assert filled[3:37:3, 1:39].all()
    assert np.allclose(height[filled], ground[filled], atol=0.02)
    pit_seen = np.ones((40, 40), dtype=bool)
    pit_seen[15:25, 15:25] = False                               # 2 m hole, nothing returned inside
    filled, _ = th.fill_gaps(np.zeros((40, 40)), pit_seen)
    assert not filled[16:24, 16:24].any()                        # interior stays unknown
    cliff, cliff_seen = grid()
    cliff[:, 20:] = -1.5
    cliff_seen[::3, :] = False
    filled, _ = th.fill_gaps(cliff, cliff_seen)
    assert not filled[3:37:3, 19:21].any()                       # gaps across the edge: spread too big


def test_ground_is_voted_so_one_low_outlier_does_not_move_it():
    """EXP_TERRAIN_002 r8 cell: 1 scan at -0.35, 9 at -0.25, 120 at -0.15, 9 at -0.05 (130 scans)."""
    z_min, z_bin = -3.0, 0.1
    vox = np.zeros((1, 1, 80), dtype=np.uint16)
    for z, n in ((-0.35, 1), (-0.25, 9), (-0.15, 120), (-0.05, 9)):
        vox[0, 0, int(np.floor((z - z_min) / z_bin))] = n
    cells = np.array([[130]], dtype=np.uint16)
    raw = np.array([[-0.38]], dtype=np.float32)
    voted = th.voted_lowest(vox, cells, z_min, z_bin, 2, 0.1, raw)
    assert voted[0, 0] == pytest.approx(-0.2, abs=1e-4)          # bottom of the -0.15 bin
    sparse = np.zeros((1, 1, 80), dtype=np.uint16)
    sparse[0, 0, 20] = 1                                          # one return only: raw value kept
    assert th.voted_lowest(sparse, np.array([[1]]), z_min, z_bin, 2, 0.1, raw)[0, 0] == pytest.approx(-0.38)


def test_slope_limited_ground_keeps_ramps_and_still_lifts_boxes():
    ramp = np.tile(np.arange(40) * RES * math.tan(math.radians(25.0)), (40, 1)).astype(float)
    ground = th.slope_limited_ground(ramp, 5, RES, math.tan(math.radians(40.0)))
    assert np.allclose(ground[2:-2, 2:-2], ramp[2:-2, 2:-2])          # a 25 deg ramp is its own ground
    box = np.zeros((40, 40))
    box[15:25, 15:25] = 1.0                                              # 1 m box on flat ground
    ground = th.slope_limited_ground(box, 5, RES, math.tan(math.radians(40.0)))
    assert ground[15, 20] < 0.2 and ground[16, 20] < 0.5                 # edge cells stand above ground
    assert ground[20, 20] == 1.0     # a wide flat top is elevated ground (like a plateau); its edges are obstacles
    assert np.allclose(ground[:10, :10], 0.0)
    unseen = np.full((10, 10), np.inf)
    assert np.isinf(th.slope_limited_ground(unseen, 5, RES, 1.0)).all()


def test_slope_limited_envelope_keeps_a_hillside_and_still_lifts_a_canopy():
    n = 60
    x = np.arange(n) * RES
    hill = np.tile(np.minimum(x, 6.0) * math.tan(math.radians(25.0)), (n, 1))       # 25 deg flank, then flat
    env = th.slope_limited_envelope(hill, 27, RES, math.tan(math.radians(40.0)))
    assert np.allclose(env, hill)                                                    # a hillside is its own ground
    canopy = np.zeros((n, n))
    canopy[20:40, 20:40] = 3.0                                                       # 3 m canopy over flat ground
    env = th.slope_limited_envelope(canopy, 27, RES, math.tan(math.radians(40.0)))
    assert env[30, 30] < 3.0 - 1.2                                                    # still taken for a canopy
    exact = th.slope_limited_ground(canopy, 5, RES, math.tan(math.radians(40.0)))
    assert np.all(th.slope_limited_envelope(canopy, 2, RES, math.tan(math.radians(40.0))) >= exact - 1e-9)


def test_shadow_needs_a_low_edge_so_ground_above_the_sensor_is_not_a_drop():
    cx, cy = th.cell_centres((60, 60), -6.0, RES)
    observed = cx < 2.0
    views = np.full(cx.shape, 5, dtype=np.uint16)
    driven = np.zeros_like(observed)
    rim_low = observed & (cx > 1.5)                                   # rover-level rim: a drop beyond
    assert th.shadow_hazard(observed, views, driven, 3, rim_low)[30, np.argmin(abs(cx[0] - 2.1))]
    no_low = np.zeros_like(observed)                                  # rim above the rover (ramp top)
    assert not th.shadow_hazard(observed, views, driven, 3, no_low).any()


def test_plane_residual_keeps_ramps_and_flags_rocks():
    n = 40
    ramp = np.tile(np.arange(n) * RES * math.tan(math.radians(25.0)), (n, 1))
    seen = np.ones((n, n), dtype=bool)
    res = th.plane_residual(ramp, seen, 5, RES)
    assert np.all(res[2:-2, 2:-2] < 1e-6)                              # a plane is its own fit
    crest = np.tile(np.minimum(np.arange(n) * RES, 4.0) * math.tan(math.radians(25.0)), (n, 1))
    assert th.plane_residual(crest, seen, 5, RES)[20, 18:23].max() < 0.1  # ramp top: a gentle kink
    rock = np.zeros((n, n))
    yy, xx = np.indices((n, n))
    rock += np.clip(0.3 - 0.75 * np.hypot(xx - 20, yy - 20) * RES, 0.0, None)  # 0.3 m round rock, r 0.4 m
    assert th.plane_residual(rock, seen, 5, RES)[20, 20] > 0.15
    sparse = np.zeros((n, n), dtype=bool)
    sparse[20, 20] = True
    assert np.isinf(th.plane_residual(rock, sparse, 5, RES)[20, 20])  # too few cells to fit


def _pose(x, y, z, pitch=0.0):
    c, s = math.cos(pitch), math.sin(pitch)
    t = np.eye(4)
    t[:3, :3] = [[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]]
    t[:3, 3] = [x, y, z]
    return t


def test_contact_offset_matches_the_mapped_ground_under_the_body():
    n, origin = 60, -6.0
    cx, cy = th.cell_centres((n, n), origin, RES)
    box = ((-0.7, -0.44), (0.9, 0.44))
    flat = np.full((n, n), 1.0)
    ok = np.ones((n, n), dtype=bool)
    # Pose says base_link z 1.34 on ground mapped at 1.0: the pose is 0.22 m too high.
    off = th.contact_offset(flat, ok, origin, RES, _pose(0.0, 0.0, 1.34), *box, 0.12)
    assert off == pytest.approx(-0.22, abs=1e-6)
    tan = math.tan(math.radians(15.0))
    ramp = cx * tan                                                   # 15 deg ramp rising in +x
    pitched = _pose(1.0, 0.0, tan + 0.12 / math.cos(math.radians(15.0)), pitch=-math.radians(15.0))
    assert abs(th.contact_offset(ramp, ok, origin, RES, pitched, *box, 0.12)) < 0.04  # consistent: ~0
    crest = np.minimum(cx, 0.0) * tan                                 # ramp up to x = 0, then flat
    level = _pose(-0.1, 0.0, 0.12)                                    # level body over the crest
    assert th.contact_offset(crest, ok, origin, RES, level, *box, 0.12) == pytest.approx(0.0, abs=0.01)
    unseen = np.zeros((n, n), dtype=bool)
    assert th.contact_offset(flat, unseen, origin, RES, level, *box, 0.12) is None


def test_thin_ground_keeps_a_tenth_of_the_ground_and_all_of_a_tree():
    rng = np.random.default_rng(0)
    gx, gy = np.meshgrid(np.arange(-10, 10, 0.1), np.arange(-10, 10, 0.1))
    dome = 2.0 - 0.02 * (gx ** 2 + gy ** 2)                       # convex top, like the mountain
    ground = np.stack([gx.ravel(), gy.ravel(), dome.ravel() + rng.normal(0, 0.01, gx.size)], axis=1)
    tz = np.arange(0.0, 3.0, 0.05)
    tree = np.stack([np.full(tz.size, 4.0), np.zeros(tz.size), 2.0 - 0.02 * 16 + tz], axis=1)
    pts = np.vstack([ground, tree])
    keep = th.thin_ground(pts, 0.5, 0.225, 10)
    g, t = keep[:len(ground)], keep[len(ground):]
    assert 0.08 < g.mean() < 0.12                                   # the dome ground is thinned, not dropped
    assert t[tz >= 0.3].all()                                       # the trunk above the band is all kept
    assert th.thin_ground(np.zeros((0, 3)), 0.5, 0.225, 10).size == 0


def test_thin_ground_one_point_per_cell_makes_the_ground_area_uniform():
    rng = np.random.default_rng(1)
    near = rng.uniform([-2, -2, 0], [2, 2, 0.02], (20000, 3))       # dense near ground
    far = rng.uniform([8, -2, 0], [12, 2, 0.02], (500, 3))          # sparse far ground
    pole = np.stack([np.full(40, 10.0), np.zeros(40), np.linspace(0.3, 3.0, 40)], axis=1)
    pts = np.vstack([near, far, pole])
    keep = th.thin_ground(pts, 0.5, 0.225, 0)
    kn, kf = keep[:20000].sum(), keep[20000:20500].sum()
    assert kn == 64 and 50 <= kf <= 64                                # 8 x 8 cells each, density no longer counts
    assert keep[20500:].all()

    finer = th.thin_ground(pts, 0.5, 0.225, 0, 0.25)
    assert finer[:20000].sum() == 256 and finer[20500:].all()        # 16 x 16 keep cells


def test_falling_ground_crops_flat_ground_and_thins_ground_that_falls_away():
    rng = np.random.default_rng(2)
    plane = -0.12                                                    # body ground plane in base_link
    flat = rng.uniform([-4, -2, plane], [4, 2, plane + 0.02], (20000, 3))
    drop = rng.uniform([6, -2, plane - 1.5], [8, 2, plane - 1.48], (5000, 3))   # 1.5 m below, beyond a crest
    rise = rng.uniform([-8, -2, plane + 0.5], [-6, 2, plane + 0.52], (5000, 3))  # ground rising above the band
    rock = np.stack([np.full(20, 7.0), np.zeros(20), np.linspace(plane - 1.2, plane - 0.5, 20)], axis=1)
    pole = np.stack([np.full(40, 3.0), np.zeros(40), np.linspace(0.3, 3.0, 40)], axis=1)
    pts = np.vstack([flat, drop, rise, rock, pole])
    keep = th.falling_ground(pts, 0.5, 0.225, 0.25, plane, 0.3)
    k = np.split(keep, np.cumsum([len(flat), len(drop), len(rise), len(rock)]))
    assert not k[0].any()                                            # flat ground: cropped as before
    assert 100 <= k[1].sum() <= 128                                  # fallen ground: one per 0.25 m cell
    assert k[2].all() and k[3][5:].all() and k[4].all()              # above the band / standing: all kept
    assert th.falling_ground(np.zeros((0, 3)), 0.5, 0.225, 0.25, plane, 0.3).size == 0


def _ground(rng, half=15.0, n=20000):
    return rng.uniform([-half, -half, -0.12], [half, half, -0.11], (n, 3))


def _tree(x, y, r=0.2, h=3.0, n=300, rng=None):
    a = rng.uniform(0, 2 * np.pi, n)
    z = rng.uniform(0.0, h, n)
    return np.stack([x + r * np.cos(a), y + r * np.sin(a), z], axis=1)


def test_planar_observability_flat_ground_pins_nothing_trees_pin_everything():
    rng = np.random.default_rng(3)
    flat = th.planar_observability(_ground(rng))
    assert flat[0] < 1.0                                               # bare plain: degenerate
    trees = np.vstack([_ground(rng)] + [_tree(8 * np.cos(t), 8 * np.sin(t), rng=rng)
                                        for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
    around = th.planar_observability(trees)
    assert around[0] > 10.0 * max(flat[0], 0.1)                         # trees all around: pinned


def test_planar_observability_one_wall_leaves_the_along_wall_direction_free():
    rng = np.random.default_rng(4)
    wall = np.stack([rng.uniform(-10, 10, 8000), np.full(8000, 5.0) + rng.normal(0, 0.01, 8000),
                     rng.uniform(0, 2, 8000)], axis=1)                  # wall along x at y = 5
    ev = th.planar_observability(np.vstack([_ground(rng), wall]))
    assert ev[0] < 1.0 and ev[2] > 20.0                                # y pinned, x free
    assert th.planar_observability(np.zeros((0, 3))).tolist() == [0.0, 0.0, 0.0]


def test_planar_observability_ignores_single_ring_arcs_on_bare_ground():
    # A spinning LiDAR on a bare plain: concentric rings with range noise. Far out a 0.5 m voxel holds
    # one ring only, a noisy arc whose smallest-variance direction is any direction across it; those
    # read as sideways "walls" (Z6 plain, smallest eigenvalue 19 instead of ~0, EXP_ROBUST_002).
    rng = np.random.default_rng(5)
    rings = []
    for elev in np.radians(np.linspace(-15.0, -1.0, 32)):
        rng_m = 0.5 / np.tan(-elev)
        az = np.radians(np.arange(0.0, 360.0, 0.2))
        ring = np.stack([rng_m * np.cos(az), rng_m * np.sin(az), np.full(az.size, -0.5)], axis=1)
        rings.append(ring + rng.normal(0, 0.01, ring.shape))           # ~1 cm noise, as in the Z6 scan
    assert th.planar_observability(np.vstack(rings))[0] < 1.0


def test_scan_ground_is_the_low_band_mean_per_cell():
    # one cell: ground returns at 0.00-0.04 and a grass blade at 0.30; another cell at 1.0
    pts = np.array([[0.05, 0.05, 0.00], [0.10, 0.10, 0.04], [0.15, 0.05, 0.30], [1.05, 0.05, 1.00]])
    ids, ground = th.scan_ground(pts, 0.0, RES, 10, 0.12)
    assert list(ids) == [0, 5]
    assert ground[0] == pytest.approx(0.02)
    assert ground[1] == pytest.approx(1.0)


def test_anchor_residual_measures_a_height_drift_against_the_first_scans_only():
    """EXP_ROBUST_003: the cells are anchored by their first scans; a later scan 0.15 m lower is measured
    as -0.15 m and the anchors do not follow it."""
    rng = np.random.default_rng(0)
    cells = 30
    anchor_sum, anchor_n = np.zeros((cells, cells)), np.zeros((cells, cells), dtype=np.uint8)
    xy = rng.uniform(0.0, cells * RES, size=(4000, 2))
    surface = 0.04 * np.sin(xy[:, 0] * 2.0)  # gentle micro-relief

    def scan(dz):
        pts = np.column_stack([xy, surface + dz + rng.normal(0, 0.005, len(xy))])
        return th.scan_ground(pts, 0.0, RES, cells, 0.12)

    for _ in range(3):
        ids, ground = scan(0.0)
        residual, used, fresh = th.anchor_residual(ids, ground, anchor_sum, anchor_n, 3, 20)
        assert residual is None
        anchor_sum.reshape(-1)[ids[fresh]] += ground[fresh]
        anchor_n.reshape(-1)[ids[fresh]] += 1
    ids, ground = scan(-0.15)
    residual, used, fresh = th.anchor_residual(ids, ground, anchor_sum, anchor_n, 3, 20)
    assert used > 500 and not fresh.any()
    assert residual == pytest.approx(-0.15, abs=0.01)


def test_release_own_footprint_frees_only_the_cells_under_the_grown_body_box():
    """EXP_ROBUST_004: a grass tuft voted lethal under the hull front left Nav2 with no move."""
    res, n = 0.1, 40
    cx, cy = th.cell_centres((n, n), -2.0, res)
    trav = np.zeros((n, n), dtype=np.int8)
    under = (np.abs(cx - 0.65) < 0.05) & (np.abs(cy - 0.15) < 0.05)      # under the hull front
    pad = (np.abs(cx - 0.95) < 0.05) & (np.abs(cy - 0.05) < 0.05)        # in the 0.1 m margin only
    ahead = (np.abs(cx - 1.35) < 0.05) & (np.abs(cy - 0.05) < 0.05)      # in front of the rover
    unknown = (np.abs(cx + 0.35) < 0.05) & (np.abs(cy + 0.05) < 0.05)
    trav[under | pad | ahead] = 100
    trav[unknown] = -1
    released = th.release_own_footprint(trav, cx, cy, (0.0, 0.0, 0.0), [-0.75, -0.49], [0.9, 0.49], 0.1)
    assert released.sum() == 2 and (trav[under] == 99).all() and (trav[pad] == 99).all()
    assert (trav[ahead] == 100).all() and (trav[unknown] == -1).all()     # unknown stays unknown
    trav2 = np.zeros((n, n), dtype=np.int8)
    trav2[pad] = 100
    th.release_own_footprint(trav2, cx, cy, (0.0, 0.0, 0.0), [-0.75, -0.49], [0.9, 0.49], 0.0)
    assert (trav2[pad] == 100).all()                                     # without the margin it stays
    turned = np.zeros((n, n), dtype=np.int8)
    turned[ahead] = 100
    th.release_own_footprint(turned, cx, cy, (0.5, 0.0, math.pi / 2), [-0.75, -0.49], [0.9, 0.49], 0.1)
    assert (turned[ahead] == 100).all()                                  # yawed body box: ahead is beside it


def test_start_pose_release_frees_the_cell_beside_the_start_hull_after_the_first_turn():
    """EXP_NAV_033: start lock (EXP_NAV_028 slopes 2, EXP_NAV_031 pit 3). A cell beside the start hull's rear right
    corner is lethal; the rover turned right ~90 deg and moved 0.28 m. The release at the current pose no longer
    covers it (it now lies beside the hull side, in the padded turning sweep); the one at the start pose does."""
    res, n = 0.2, 30
    cx, cy = th.cell_centres((n, n), -3.0, res)
    box_min, box_max = [-0.7, -0.44], [0.9, 0.44]                   # map_projection self_box defaults
    corner = (np.abs(cx + 0.7) < 0.05) & (np.abs(cy + 0.5) < 0.05)  # beside the start hull's rear right corner
    now = (0.0, -0.28, -math.pi / 2)
    trav = np.zeros((n, n), dtype=np.int8)
    trav[corner] = 100
    th.release_own_footprint(trav, cx, cy, now, box_min, box_max, 0.1)
    assert (trav[corner] == 100).all()                              # current pose only: the turn stays locked
    th.release_own_footprint(trav, cx, cy, (0.0, 0.0, 0.0), box_min, box_max, 0.1)
    assert (trav[corner] == 99).all()                               # start pose: passable, highest cost
    rock = (np.abs(cx + 1.1) < 0.05) & (np.abs(cy + 0.5) < 0.05)    # 0.4 m behind the start hull: not released
    trav[rock] = 100
    th.release_own_footprint(trav, cx, cy, (0.0, 0.0, 0.0), box_min, box_max, 0.1)
    assert (trav[rock] == 100).all()


BOX = (4.0, 4.3, -0.65, -0.35)  # x0, x1, y0, y1 of a 0.6 m high box (front face at x = 4.0)


def synthetic_scan(sensor, blades):
    """Rays of a forward fan to the flat ground (z = 0), stopped by the box or by 4 mm, 0.9 m high blades."""
    ang = np.linspace(-0.6, 0.6, 600)
    el = np.linspace(-0.2, -0.02, 16)
    A, E = np.meshgrid(ang, el)
    dirs = np.column_stack([np.cos(E.ravel()) * np.cos(A.ravel()), np.cos(E.ravel()) * np.sin(A.ravel()), np.sin(E.ravel())])
    ends = []
    for d in dirs:
        t_end = -sensor[2] / d[2]
        tb = (BOX[0] - sensor[0]) / d[0]
        p = sensor + tb * d
        if 0 < tb < t_end and BOX[2] <= p[1] <= BOX[3] and p[2] <= 0.6:
            t_end = tb
        rel = blades - sensor[:2]
        tb_ = rel @ d[:2] / (d[:2] @ d[:2])
        closest = sensor[:2] + tb_[:, None] * d[:2] - blades
        for t in tb_[(np.linalg.norm(closest, axis=1) < 0.006) & (tb_ > 0)]:
            if t < t_end and sensor[2] + t * d[2] <= 0.9:
                t_end = t
        ends.append(sensor + t_end * d)
    return np.array(ends)


def test_permeable_cover_tells_a_box_from_thin_blades():
    """V1 (EXP_VEG_001): the box is rigid (lethal), a patch of 4 mm blades is permeable cover."""
    rng = np.random.default_rng(0)
    blades = np.column_stack([rng.uniform(4.0, 5.5, 60), rng.uniform(0.4, 1.6, 60)])
    pc = th.PermeableCover(-10.0, 0.2, 100, window_m=12.0, max_rays=10000)
    for k in range(12):
        sensor = np.array([-3.0 + 0.4 * k, 0.3 * (k - 6) / 6.0, 0.6])     # approaching, as the rover drives
        pc.add_scan(sensor, synthetic_scan(sensor, blades), (sensor[0], sensor[1], 0.3))
    state = pc.classify(np.zeros((100, 100)), 0.15, 1.2)
    cell = lambda v: int((v + 10.0) / 0.2)
    assert state[cell(-0.5), cell(4.1)] == th.PermeableCover.LETHAL      # [iy, ix]: the box face
    blade_cells = state[[cell(y) for y in blades[:, 1]], [cell(x) for x in blades[:, 0]]]
    assert (blade_cells == th.PermeableCover.COVER).mean() > 0.8          # the blades (cells holding one)
    assert state[cell(-5.0), cell(4.0)] == th.PermeableCover.UNSEEN        # outside every ray


def test_permeable_cover_window_keeps_counts_when_recentred():
    pc = th.PermeableCover(-10.0, 0.2, 100, window_m=8.0, max_rays=10000, recenter_m=2.0)
    sensor = np.array([0.0, 0.0, 0.6])
    pc.add_scan(sensor, synthetic_scan(sensor, np.empty((0, 2))), (0.0, 0.0, 0.3))
    el, az = np.linspace(-0.2, -0.02, 16)[8], np.linspace(-0.6, 0.6, 600)[300]   # reaches the ground at 5.7 m
    d = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
    probe = (sensor + 3.02 * d)[None, :]                                 # inside a voxel on one ray of the fan
    before = pc.counter.passes.reshape(-1)[pc.counter._lin(probe)]
    assert before.size == 1 and before[0] == 1
    pc._place((2.5, 0.0, 0.3))                                           # 2.5 m > recenter_m: shift
    assert pc.ix0 > 0
    after = pc.counter.passes.reshape(-1)[pc.counter._lin(probe)]
    assert after.size == 1 and after[0] == 1


def test_permeable_cover_decided_cell_does_not_fall_back():
    pc = th.PermeableCover(-10.0, 0.2, 100, window_m=12.0, max_rays=10000)
    sensor = np.array([0.0, 0.0, 0.6])
    pc.add_scan(sensor, synthetic_scan(sensor, np.empty((0, 2))), (0.0, 0.0, 0.3))
    cell = lambda v: int((v + 10.0) / 0.2)
    pc.state[cell(0.0), cell(3.0)] = th.PermeableCover.COVER             # decided earlier
    state = pc.classify(np.zeros((100, 100)), 0.15, 1.2)
    assert state[cell(0.0), cell(3.0)] == th.PermeableCover.COVER        # one scan is not enough to undo it
    assert state[cell(0.0), cell(2.0)] == th.PermeableCover.UNDECIDED    # seen once, nothing decided yet


def test_isolated_steep_estimates_are_not_lethal_but_a_steep_area_is():
    over = np.zeros((9, 9), dtype=bool)
    over[2, 2] = True             # one cell overshooting on a 25 deg ramp
    over[6, 1:4] = True           # a short row at a crest: 3 of 9 at most
    assert not th.supported_steep(over, 5).any()
    area = np.zeros((9, 9), dtype=bool)
    area[3:8, 3:8] = True         # a steeper surface is steep over an area
    kept = th.supported_steep(area, 5)
    assert kept[4:7, 4:7].all()   # interior kept
    assert not kept[3, 3]         # a corner has only 4 of 9: the area shrinks by its corners at most
    assert kept[3, 5]             # an edge cell has 6 of 9
    assert (th.supported_steep(over, 1) == over).all()   # 1 = former behaviour


def test_restore_edges_keeps_the_corners_of_a_steep_area_and_drops_isolated_cells():
    """EXP_TERRAIN_010: a 4 x 4 steep block keeps all 16 cells (the majority alone drops its 4 corners); an
    isolated cell and a pair stay dropped."""
    over = np.zeros((12, 12), dtype=bool)
    over[2:6, 2:6] = True
    over[9, 9] = True
    over[9, 2:4] = True
    plain = th.supported_steep(over, 5)
    assert plain.sum() == 12 and not plain[2, 2] and not plain[5, 5]
    kept = th.supported_steep(over, 5, restore_edges=True)
    assert kept[2:6, 2:6].all() and kept.sum() == 16
def test_narrow_trench_is_bridged_but_wide_trench_pit_and_cliff_are_not():
    """EXP_TERRAIN_009: a 2-3 cell trench across a level deck is bridged at deck height; a 5-cell trench, a
    10-cell pit, a cliff (lower ground on one side) and a raised box are not."""
    deck = np.full((20, 30), 0.5)
    valid = np.ones(deck.shape, dtype=bool)
    narrow = deck.copy()
    narrow[:, 10:12] = 0.0                        # 2 cells deep
    narrow[:, 20:22] = np.nan                     # 2 cells never returned
    v = valid.copy()
    v[:, 20:22] = False
    bridged, out = th.bridge_narrow_gaps(narrow, v, 3, 0.2)
    assert bridged[:, 10:12].all() and bridged[:, 20:22].all()
    assert np.allclose(out[:, 10:12], 0.5) and np.allclose(out[:, 20:22], 0.5)
    assert bridged.sum() == 4 * 20

    wide = deck.copy()
    wide[:, 10:15] = 0.0
    assert not th.bridge_narrow_gaps(wide, valid, 3, 0.2)[0].any()

    pit = deck.copy()
    pit[5:15, 10:20] = 0.0
    assert not th.bridge_narrow_gaps(pit, valid, 3, 0.2)[0].any()

    cliff = deck.copy()
    cliff[:, 12:] = 0.0                           # deck edge, lower ground beyond
    cliff[:, 10:12] = np.nan
    v = valid.copy()
    v[:, 10:12] = False
    assert not th.bridge_narrow_gaps(cliff, v, 3, 0.2)[0].any()

    box = deck.copy()
    box[:, 10:12] = 1.2                           # higher, not a gap
    assert not th.bridge_narrow_gaps(box, valid, 3, 0.2)[0].any()
    assert not th.bridge_narrow_gaps(narrow, v, 0, 0.2)[0].any()


def test_bridge_needs_close_level_ends_below_canopy_and_a_floor_below_the_rover():
    """EXP_TERRAIN_009: ground between two boulders (floor not below the rover's level), a gap under a canopy,
    a gap whose ends were not seen from close by and a never-returned run outside the near view stay as they are."""
    ground = np.zeros((10, 30))
    valid = np.ones(ground.shape, dtype=bool)
    boulders = ground.copy()
    boulders[:, 8:10] = 0.5
    boulders[:, 12:14] = 0.5                      # 2 ground cells between two boulder tops
    assert th.bridge_narrow_gaps(boulders, valid, 3, 0.2)[0][:, 10:12].all()          # unconstrained
    assert not th.bridge_narrow_gaps(boulders, valid, 3, 0.2, floor_max=0.0 - 0.2)[0].any()
    canopy = ground.copy()
    canopy[:, 8:10] = 4.0
    canopy[:, 12:14] = 4.0
    assert not th.bridge_narrow_gaps(canopy, valid, 3, 0.2, end_max=0.5)[0].any()
    deck = np.full((10, 30), 0.5)
    deck[:, 10:12] = 0.0
    far = np.ones(deck.shape, dtype=bool)
    far[:, 9] = False                             # one end not seen from close by
    assert not th.bridge_narrow_gaps(deck, valid, 3, 0.2, end_ok=far)[0].any()
    assert th.bridge_narrow_gaps(deck, valid, 3, 0.2, end_ok=np.ones_like(far), end_max=1.0, floor_max=0.3)[0][:, 10:12].all()
    unobserved = valid.copy()
    unobserved[:, 10:12] = False
    out_of_view = np.zeros(deck.shape, dtype=bool)
    assert not th.bridge_narrow_gaps(deck, unobserved, 3, 0.2, unseen_ok=out_of_view)[0].any()
    assert th.bridge_narrow_gaps(deck, unobserved, 3, 0.2, unseen_ok=~out_of_view)[0][:, 10:12].all()


def test_bridge_landing_rejects_a_lone_return_inside_a_wide_pit_and_keeps_the_narrow_trench():
    """2026-12-04 pit-edge finding (EXP_TERRAIN_009 negative runs): a lone deck-level return 3 cells inside a
    10-cell pit (the far wall's rim seen through the pit) turned the near rim's gap into a "narrow trench" and
    extended the rim into the pit. With landing_cells each edge must continue outwards at its level: the lone
    return is not an edge any more, a narrow trench between two decks still is."""
    deck = np.full((20, 40), 0.5)
    valid = np.ones(deck.shape, dtype=bool)
    pit = deck.copy()
    pit[:, 10:20] = np.nan                        # never returned, 10 cells wide
    v = valid.copy()
    v[:, 10:20] = False
    pit[:, 13] = 0.5                               # lone deck-level return inside the pit
    v[:, 13] = True
    assert th.bridge_narrow_gaps(pit, v, 3, 0.2)[0][:, 10:13].all()           # the finding, no landing check
    assert not th.bridge_narrow_gaps(pit, v, 3, 0.2, landing_cells=2)[0].any()

    trench = deck.copy()
    trench[:, 10:12] = 0.0
    bridged, _ = th.bridge_narrow_gaps(trench, valid, 3, 0.2, landing_cells=2)
    assert bridged[:, 10:12].all() and bridged.sum() == 2 * 20
    edge = deck.copy()
    edge[:, 10:12] = 0.0
    edge[:, 13:] = 0.0                             # only one deck cell beyond the trench: no landing
    edge[:, 12] = 0.5
    assert not th.bridge_narrow_gaps(edge, valid, 3, 0.2, landing_cells=2)[0][:, 10:12].any()


def test_keep_shadows_holds_a_drop_seen_from_above_until_the_cell_returns_or_is_driven():
    """EXP_NAV_005: the far edge of a platform is a shadow from the platform (edge at the rover's level) and not one
    from the ramp foot (edge above the rover). Remembered, it stays a shadow from the foot; it is released once
    the cell returns (the drop was seen) or the rover drove over it."""
    shape = (1, 5)
    observed = np.zeros(shape, dtype=bool)
    driven = np.zeros(shape, dtype=bool)
    memory = np.zeros(shape, dtype=bool)
    from_top = np.array([[False, False, True, True, False]])
    now, memory = th.keep_shadows(from_top, memory, observed, driven)
    assert (now == from_top).all()
    from_foot = np.zeros(shape, dtype=bool)     # the level-dependent test no longer calls it a drop
    now, memory = th.keep_shadows(from_foot, memory, observed, driven)
    assert (now == from_top).all()
    observed[0, 2] = True                        # the descent returned there
    driven[0, 3] = True                          # and the rover drove the other cell
    now, memory = th.keep_shadows(from_foot, memory, observed, driven)
    assert not now.any() and not memory.any()


def _flat(n=20, z=0.0):
    return np.full((n, n), z), np.ones((n, n), dtype=bool)


def test_negative_margin_grows_only_around_a_drop():
    """EXP_NAV_023: a pit (floor 1.5 m below) gets one extra cell of lethal margin on the rover's side; a box
    (top 0.5 m above the ground) gets none, so gaps between boxes and rocks stay as before."""
    ground, seen = _flat()
    ground[8:12, 12:16] = -1.5             # pit
    ground[8:12, 2:5] = 0.5                # box
    step = th.step_hazard(ground, seen, 0.2)
    shadow = np.zeros_like(seen)
    m = th.negative_margin(step, shadow, ground, seen, 0.0, 0.2, 0.2, 0.2)
    assert m[10, 10] and not m[10, 9]      # one cell outside the pit's lit edge cell (col 11), not two
    assert not m[10, 6] and not m[10, 1]   # nothing around the box
    assert not (m & step).any()            # hazard cells themselves are not part of the margin


def test_negative_margin_from_shadows_and_off_by_default():
    ground, seen = _flat()
    step = np.zeros_like(seen)
    shadow = np.zeros_like(seen)
    shadow[10, 10] = True
    m = th.negative_margin(step, shadow, ground, seen, 0.0, 0.2, 0.2, 0.2)
    assert m[10, 11] and m[9, 10] and not m[10, 12]
    assert not th.negative_margin(step, shadow, ground, seen, 0.0, 0.2, 0.2, 0.0).any()


def _plateau_with_trench_end():
    """Rows 0..19 x cols 0..19, 0.2 m cells. Plateau top (0.0) everywhere; a trench (cols 8-12, rows 0-9) whose
    floor is not seen except as deep obstacle cells (-1.2); its end (rows 10-12) shows the far wall as a planar
    'slope' 0.07 m deeper per cell toward the trench (the EXP_NAV_040 grazing view)."""
    h = np.zeros((20, 20))
    slope = np.zeros((20, 20), dtype=bool)
    ground = np.ones((20, 20), dtype=bool)
    h[0:10, 8:13] = -1.2
    ground[0:10, 8:13] = False             # trench: obstacle cells (not ground, not slope)
    for k, row in enumerate((12, 11, 10)):
        h[row, 8:13] = -0.07 * (k + 1)
        slope[row, 8:13] = True
        ground[row, 8:13] = False
    return h, slope, ground


def test_a_slope_that_runs_down_into_a_trench_does_not_drain():
    h, slope, ground = _plateau_with_trench_end()
    good = th.drains_to_ground(h, slope, ground, 0.2, 60)
    assert slope[10:13, 8:13].all() and not good[10:13, 8:13].any()


def test_a_ramp_down_to_observed_ground_drains():
    """A 10-cell ramp from the plateau (0.0) down to ground at -1.5, ground seen at its foot."""
    h = np.zeros((12, 20))
    slope = np.zeros((12, 20), dtype=bool)
    ground = np.ones((12, 20), dtype=bool)
    for k in range(10):
        h[:, 5 + k] = -0.15 * (k + 1)
        slope[2:10, 5 + k] = True
        ground[2:10, 5 + k] = False
    h[:, 15:] = -1.5
    good = th.drains_to_ground(h, slope, ground, 0.2, 60)
    assert good[2:10, 5:15].all()
    # ... and a hillside rising from the rover's ground drains to its foot the same way.
    good_up = th.drains_to_ground(-h, slope, ground, 0.2, 60)
    assert good_up[2:10, 5:15].all()


def test_drains_needs_ground_within_max_steps_and_no_drop():
    h = np.zeros((5, 30))
    slope = np.zeros((5, 30), dtype=bool)
    ground = np.zeros((5, 30), dtype=bool)
    h[:, :] = -0.1 * np.arange(30)
    slope[:, :29] = True
    ground[:, 29] = True
    assert th.drains_to_ground(h, slope, ground, 0.2, 60)[2, 0]
    assert not th.drains_to_ground(h, slope, ground, 0.2, 10)[2, 0]
    h[:, 20:] -= 1.0                       # a 1 m drop on the way down
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60)[2, 0]


def test_a_bowl_bottom_drains_unless_it_borders_unobserved_cells():
    h = np.zeros((7, 7))
    slope = np.ones((7, 7), dtype=bool)
    ground = np.zeros((7, 7), dtype=bool)
    yy, xx = np.indices((7, 7))
    h = 0.05 * np.hypot(yy - 3, xx - 3)
    assert th.drains_to_ground(h, slope, ground, 0.2, 60)[1:6, 1:6].all()
    h[3, 4] = np.nan                       # an unobserved cell beside the bottom
    slope[3, 4] = False
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60)[3, 3]


def test_any_downhill_drains_past_an_unconfirmed_steepest_neighbour():
    """probe046 run 1: a smooth hillside rising to the east; the steepest lower neighbour of one cell is an observed
    cell that is neither ground nor slope (band return not yet confirmed). Steepest-only: lethal; any downhill: the
    straight-down neighbour drains, so the cell does too."""
    h = np.tile(0.06 * np.arange(20, dtype=float), (9, 1)) + 0.05 * np.arange(9)[:, None]
    slope = np.ones(h.shape, dtype=bool)
    ground = np.zeros(h.shape, dtype=bool)
    ground[:, 0] = True
    slope[:, 0] = False
    slope[3, 9] = False                    # the unconfirmed cell, diagonal below (4, 10)
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60)[4, 10]
    assert th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True)[4, 10]


def test_any_downhill_keeps_the_trench_end_and_the_drop_rules():
    h, slope, ground = _plateau_with_trench_end()
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True)[10:13, 8:13].any()
    h = np.zeros((5, 30))
    slope = np.zeros((5, 30), dtype=bool)
    ground = np.zeros((5, 30), dtype=bool)
    h[:, :] = -0.1 * np.arange(30)
    slope[:, :29] = True
    ground[:, 29] = True
    assert th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True)[2, 0]
    assert not th.drains_to_ground(h, slope, ground, 0.2, 10, any_downhill=True)[2, 0]
    h[:, 20:] -= 1.0
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True)[2, 0]


def test_cone_keeps_a_pit_rim_from_draining_sideways():
    """EXP_NAV_048 approach run 2: plateau rim at -0.15 (noise 0.01 m), the pit wall seen at a grazing angle descends
    -0.28, -0.46, -0.63 (obstacle cells, steps <= 0.2 m). Any lower neighbour drained the rim sideways; within 45 deg
    of the steepest direction (into the wall) it does not."""
    h = np.full((8, 7), -0.15)
    h[:, 0::2] -= 0.01
    slope = np.zeros(h.shape, dtype=bool)
    ground = np.ones(h.shape, dtype=bool)
    slope[3, :] = True                     # rim row: obstacle_map cells, climbable candidates
    ground[3, :] = False
    for row, depth in zip((4, 5, 6, 7), (-0.28, -0.46, -0.63, -0.80)):
        h[row, 1:6] = depth
        ground[row, 1:6] = False           # wall: obstacle cells
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60)[3, 3]
    assert th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True)[3, 3]
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True, cone_deg=45.0)[3, 3]


def test_cone_still_goes_round_an_obstacle_below_on_a_diagonal():
    """probe046 run 4: a hillside falling to the west (column 0 ground) with an obstacle cell straight below one
    cell; within 45 deg the cell drains on the diagonal past it."""
    h = np.tile(0.06 * np.arange(12, dtype=float), (7, 1))
    slope = np.ones(h.shape, dtype=bool)
    ground = np.zeros(h.shape, dtype=bool)
    ground[:, 0] = True
    slope[:, 0] = False
    slope[3, 5] = False                    # obstacle straight downhill of (3, 6)
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60)[3, 6]
    assert th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True, cone_deg=45.0)[3, 6]


def test_min_grade_keeps_flat_cells_beside_a_pit_wall_on_the_steepest_rule():
    """EXP_NAV_049 approach run 2: a flat plateau candidate cell (beside a pit wall, in the obstacle band) whose
    steepest way down is noise (0.01 m per cell, ~3 deg) into a non-draining cell, and a plateau ground cell lower by
    0.005 m on the diagonal. The 45 deg cone drained it; with min_grade_deg 5 it keeps the steepest rule. A 10 deg
    hillside still drains round an obstacle below it."""
    h = np.full((7, 9), -0.14)
    slope = np.zeros(h.shape, dtype=bool)
    ground = np.ones(h.shape, dtype=bool)
    cell = (3, 3)
    slope[cell] = True
    ground[cell] = False
    h[3, 4] = -0.15                        # noise-steepest neighbour: an obstacle cell (wall side), never draining
    ground[3, 4] = False
    h[2, 4] = -0.145                       # plateau ground on the diagonal, lower by noise
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60)[cell]
    assert th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True, cone_deg=45.0)[cell]
    assert not th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True, cone_deg=45.0, min_grade_deg=5.0)[cell]
    hill = np.tile(0.2 * math.tan(math.radians(10.0)) * np.arange(12, dtype=float), (7, 1))
    hs = np.ones(hill.shape, dtype=bool)
    hg = np.zeros(hill.shape, dtype=bool)
    hg[:, 0] = True
    hs[:, 0] = False
    hs[3, 5] = False                       # obstacle straight downhill of (3, 6)
    assert th.drains_to_ground(hill, hs, hg, 0.2, 60, any_downhill=True, cone_deg=45.0, min_grade_deg=5.0)[3, 6]


def test_flat_cells_keep_the_steepest_rule_under_min_grade():
    """EXP_NAV_050 defect: with min_grade_deg the any-downhill branch dropped the steepest way down too, so a flat
    candidate cell never drained (summit plateau cells, 4-5 deg, turned lethal; nav050 mountain run 3). A flat cell
    whose steepest neighbour drains must drain."""
    h = np.full((5, 5), -0.14)
    slope = np.zeros(h.shape, dtype=bool)
    ground = np.ones(h.shape, dtype=bool)
    cell = (2, 2)
    slope[cell] = True
    ground[cell] = False
    h[2, 3] = -0.15                        # steepest neighbour, ground, lower by noise
    assert th.drains_to_ground(h, slope, ground, 0.2, 60)[cell]
    assert th.drains_to_ground(h, slope, ground, 0.2, 60, any_downhill=True, cone_deg=45.0, min_grade_deg=5.0)[cell]


def test_narrow_passage_between_two_obstacles_is_closed_up_to_the_width():
    # EXP_NAV_053: two walls 5 / 6 / 7 free cells apart (1.0 / 1.2 / 1.4 m at 0.2 m).
    lethal = np.zeros((60, 30), dtype=bool)
    for top, gap in ((5, 5), (25, 6), (45, 7)):
        lethal[top, 10:20] = True
        lethal[top + gap + 1, 10:20] = True
    closed = th.narrow_passages(lethal, 0.2, 1.2)
    assert closed[6:11, 12:18].all()            # 1.0 m: closed
    assert closed[26:32, 12:18].all()           # 1.2 m: closed (the threshold is inclusive)
    assert not closed[46:53, 12:18].any()       # 1.4 m: open
    assert not closed[:, :10].any() and not closed[:, 20:].any()  # beside the walls nothing changes


def test_narrow_passage_diagonal_step_and_open_edges():
    lethal = np.zeros((20, 20), dtype=bool)
    lethal[5, 5] = True
    lethal[9, 9] = True                         # 3 free diagonal cells: 3 x 0.283 = 0.85 m
    lethal[5, 12] = True
    lethal[10, 17] = True                       # 4 free diagonal cells: 1.13 m
    closed = th.narrow_passages(lethal, 0.2, 1.0)
    assert closed[6, 6] and closed[7, 7] and closed[8, 8]
    assert not closed[6, 13:17].any() and not closed[7, 14]
    # a run that reaches the grid edge (no lethal cell beyond) is never closed; width 0 is off
    edge = np.zeros((5, 5), dtype=bool)
    edge[2, 1] = True
    assert not th.narrow_passages(edge, 0.2, 1.2).any()
    assert not th.narrow_passages(lethal, 0.2, 0.0).any()


def test_narrow_passage_needs_lethal_clusters_of_min_cells_at_both_ends():
    # Scattered single lethal cells (rough ground) do not wall off the ground between them; clusters do.
    lethal = np.zeros((30, 30), dtype=bool)
    lethal[5, 5] = True
    lethal[5, 10] = True                        # two single cells 4 free cells apart
    lethal[15:18, 5:7] = True                   # a 6-cell cluster ...
    lethal[15:18, 11:13] = True                 # ... and another, 4 free cells apart
    assert th.narrow_passages(lethal, 0.2, 1.2)[5, 6:10].all()
    closed = th.narrow_passages(lethal, 0.2, 1.2, min_cells=6)
    assert not closed[5, 6:10].any()
    assert closed[16, 7:11].all()


def test_narrow_passage_only_standing_cells_bound_with_bound_mask():
    # EXP_NAV_071: the plateau access ramp's side edges are obstacle-band clusters but not standing; its 1.2 m middle
    # stays open. Two standing walls 1.2 m apart still close; a cluster counts its size over every lethal cell.
    lethal = np.zeros((40, 30), dtype=bool)
    lethal[5:7, 5:25] = True
    lethal[13:15, 5:25] = True                  # 6 free cells (1.2 m) between two ramp-edge bands
    standing = np.zeros_like(lethal)
    assert th.narrow_passages(lethal, 0.2, 1.2, 4)[7:13, 10].all()           # old: closed
    assert not th.narrow_passages(lethal, 0.2, 1.2, 4, bound=standing).any()  # ramp edges do not bound
    assert not th.narrow_pair_segments(lethal, 0.2, 1.3, 4, bound=standing).any()
    walls = np.zeros_like(lethal)
    walls[25, 10:20] = True
    walls[32, 10:20] = True                     # 6 free cells between two standing walls
    both = lethal | walls
    closed = th.narrow_passages(both, 0.2, 1.2, 4, bound=walls)
    assert closed[26:32, 12:18].all() and not closed[7:13, :].any()
    # a cluster whose standing part is one cell still bounds when the whole cluster has >= min_cells cells
    trunk = np.zeros((20, 20), dtype=bool)
    trunk[5:7, 4:6] = True                      # 4 lethal cells, one standing (the trunk side)
    trunk[5:7, 12:14] = True
    side = np.zeros_like(trunk)
    side[5, 5] = True
    side[5, 12] = True
    assert th.narrow_passages(trunk, 0.2, 1.2, 4, bound=side)[5, 6:12].all()


def test_level_with_free_ground_marks_ramp_band_not_stones():
    # EXP_NAV_071: a ramp's side band continues the ramp surface (level with the free middle); a stone stands above
    # the free ground around it; a cell beside unobserved ground only is never level.
    low = np.zeros((12, 12))
    free = np.zeros((12, 12), dtype=bool)
    free[:, 4:8] = True                         # the ramp's free middle at 0.0 m
    low[:, 3] = 0.05                            # band cells level with it (ramp surface, plane-sag obstacle)
    low[:, 2] = -1.0                            # the drop beside the ramp
    low[5, 9] = 0.3                             # a stone next to free ground at 0.0
    free[:, 9:] = True
    free[5, 9] = False
    low[0, 0] = np.inf
    level = th.level_with_free_ground(low, free, 0.15)
    assert level[:, 3].all()
    assert not level[5, 9]
    assert not level[:, 2].any() and not level[0, 0]


def test_near_drop_marks_ramp_band_not_flat_ground():
    # EXP_NAV_071: a ramp side band 1 m above the ground beside it is near a drop; flat ground beside a pillar is not.
    low = np.zeros((20, 20))
    low[:, 12:] = -1.0                          # the drop beside a raised surface (columns 0-11 at 0.0)
    low[5, 3] = 0.05
    near = th.near_drop(low, 4, 0.2)
    assert near[:, 8:12].all()                  # within 4 cells of the drop
    assert not near[:, :8].any()                # farther: no drop in the window
    assert not near[:, 12:].any()               # the low ground itself
    flat = np.zeros((10, 10))
    flat[4:6, 4:6] = 1.0                        # a pillar on flat ground: its neighbours see no lower cell
    assert not th.near_drop(flat, 4, 0.2)[0:3, :].any()
    unseen = np.full((5, 5), np.inf)
    assert not th.near_drop(unseen, 2, 0.2).any()


def test_narrow_pair_segment_bound_uses_standing_cells_only():
    lethal = np.zeros((30, 30), dtype=bool)
    lethal[2:5, 2:5] = True
    lethal[10:13, 6:9] = True                   # as in the pair test: 1.26 m centres, closed at 1.1 m
    all_standing = np.ones_like(lethal)
    assert th.narrow_pair_segments(lethal, 0.2, 1.1, 4, bound=all_standing).any()
    far_sides = np.zeros_like(lethal)
    far_sides[2, 2:5] = True                    # only the far rows stand: closest standing cells 2.0 m apart
    far_sides[12, 6:9] = True
    assert not th.narrow_pair_segments(lethal, 0.2, 1.1, 4, bound=far_sides).any()


def test_edge_band_cells_clear_the_ramp_band_but_not_the_rim_or_a_stone():
    # EXP_NAV_073: a 10 deg ramp (rising along x) 1 m above the ground beside it (columns >= 15). The band cells
    # (columns 11-13) continue the ramp surface; column 14 is the rim. A 0.2 m stone on the ramp next to the band stays.
    rows, cols = 30, 20
    x = np.arange(rows)[:, None] * 0.2
    low = np.tile(np.tan(np.radians(10.0)) * x, (1, cols)).astype(float)
    low[:, 15:] -= 1.0                          # the drop beside the ramp
    tan = np.full((rows, cols), np.tan(np.radians(10.0)))
    candidate = np.zeros((rows, cols), dtype=bool)
    candidate[:, 11:15] = True                  # band read as obstacle (rim included)
    free = np.zeros((rows, cols), dtype=bool)
    free[:, :11] = True                         # the ramp's free middle
    low[20, 11] += 0.2                          # a stone in the band
    cleared = th.edge_band_cells(low, candidate, free, tan, 0.2, 0.5, 4, 4, 0.05)
    assert cleared[5:15, 11:14].all()           # the band clears from the free side out ...
    assert not cleared[:, 14].any()             # ... the rim stays
    assert not cleared[20, 11]                  # the stone does not continue the surface
    assert not cleared[:, :11].any() and not cleared[:, 15:].any()
    # far from any rim (a plain hillside) nothing clears
    hill = np.tile(np.tan(np.radians(10.0)) * x, (1, cols)).astype(float)
    assert not th.edge_band_cells(hill, candidate, free, tan, 0.2, 0.5, 4, 4, 0.05).any()


def test_edge_band_cells_leave_a_face_that_is_no_rim():
    # EXP_NAV_076: the same ramp band; a 0.35 m face in it (cell (25, 12) lower; no rim at 0.5 m) sits next to cells
    # level with the free ramp. Without the step check they clear; with max_step_m 0.2 the face and its neighbours
    # stay, while the smooth band elsewhere still clears.
    rows, cols = 30, 20
    x = np.arange(rows)[:, None] * 0.2
    low = np.tile(np.tan(np.radians(10.0)) * x, (1, cols)).astype(float)
    low[:, 15:] -= 1.0
    low[25, 12] -= 0.35
    tan = np.full((rows, cols), np.tan(np.radians(10.0)))
    candidate = np.zeros((rows, cols), dtype=bool)
    candidate[:, 11:15] = True
    free = np.zeros((rows, cols), dtype=bool)
    free[:, :11] = True
    loose = th.edge_band_cells(low, candidate, free, tan, 0.2, 0.5, 4, 4, 0.05)
    assert loose[25, 11]
    gated = th.edge_band_cells(low, candidate, free, tan, 0.2, 0.5, 4, 4, 0.05, max_step_m=0.2)
    assert not gated[24:27, 11:14].any()
    assert gated[5:15, 11:14].all()


def _crosses(lethal, r0, c0, r1, c1):
    """True if an 8-connected path of non-lethal cells joins (r0, c0) and (r1, c1)."""
    from scipy.ndimage import label
    lab, _ = label(~lethal, structure=np.ones((3, 3), bool))
    return lab[r0, c0] != 0 and lab[r0, c0] == lab[r1, c1]


def test_narrow_pair_segment_closes_offset_clusters_the_line_scan_misses():
    # EXP_NAV_054: two 3x3 clusters offset by (6 rows, 3 cols): closest cells (4, 4) and (8, 6)... no row,
    # column or diagonal joins them, so narrow_passages() leaves the opening; the pair segment walls it off.
    lethal = np.zeros((30, 30), dtype=bool)
    lethal[2:5, 2:5] = True
    lethal[10:13, 6:9] = True                   # closest cells (4, 4)-(10, 6): 6.3 cells = 1.26 m centres
    assert not th.narrow_passages(lethal, 0.2, 1.2, 4)[5:10, 4:7].any()
    seg = th.narrow_pair_segments(lethal, 0.2, 1.1, 4)
    assert seg.any() and not (seg & lethal).any()
    closed = lethal | seg
    # the wall joins the two clusters: nothing 8-connected passes between them any more ...
    from scipy.ndimage import label
    lab, _ = label(closed, structure=np.ones((3, 3), bool))
    assert lab[3, 3] == lab[11, 7]
    # ... and outside the segment the ground stays open
    assert _crosses(closed, 0, 15, 29, 15)


def test_narrow_pair_segment_respects_width_cluster_size_and_off():
    lethal = np.zeros((30, 30), dtype=bool)
    lethal[2:5, 2:5] = True
    lethal[10:13, 6:9] = True                   # 1.26 m centre to centre: free opening 1.06 m
    assert not th.narrow_pair_segments(lethal, 0.2, 1.0, 4).any()   # 1.06 m > 1.0 m: open
    assert th.narrow_pair_segments(lethal, 0.2, 1.1, 4).any()
    assert not th.narrow_pair_segments(lethal, 0.2, 1.1, 10).any()  # clusters of 9 cells < 10
    assert not th.narrow_pair_segments(lethal, 0.2, 0.0, 4).any()
    touching = np.zeros((10, 10), dtype=bool)
    touching[2:4, 2:4] = True
    touching[4:6, 4:6] = True                   # diagonal neighbours of each other: one 8-connected cluster
    assert not th.narrow_pair_segments(touching, 0.2, 1.3, 1).any()


def test_segment_cells_are_4_connected():
    cells = th._segment_cells(0, 0, 3, 7)
    assert cells[0] == (0, 0) and cells[-1] == (3, 7)
    for (r0, c0), (r1, c1) in zip(cells, cells[1:]):
        assert abs(r1 - r0) + abs(c1 - c0) <= 1


def test_anchor_columns_fixes_each_cell_once_below_its_first_lowest_return():
    z_ref = np.full((2, 3), np.nan, dtype=np.float32)
    th.anchor_columns(z_ref, np.array([0, 0, 1]), np.array([1, 1, 2]), np.array([7.33, 6.98, -2.04]), 5.0, 0.1)
    assert np.isclose(z_ref[0, 1], 1.9) and np.isclose(z_ref[1, 2], -7.1)   # floor((6.98 - 5) / 0.1) * 0.1
    assert np.isnan(z_ref[0, 0])
    th.anchor_columns(z_ref, np.array([0, 0]), np.array([1, 0]), np.array([0.0, 12.0]), 5.0, 0.1)
    assert np.isclose(z_ref[0, 1], 1.9) and np.isclose(z_ref[0, 0], 7.0)     # fixed columns never move


def test_voted_lowest_takes_a_column_bottom_per_cell():
    scans = np.zeros((1, 2, 4), dtype=np.uint16)
    scans[0, 0, 2] = scans[0, 1, 1] = 5
    cells = np.full((1, 2), 5, dtype=np.uint16)
    raw = np.full((1, 2), -np.inf, dtype=np.float32)
    out = th.voted_lowest(scans, cells, np.array([[10.0, -3.0]]), 0.1, 2, 0.1, raw)
    assert np.allclose(out, [[10.2, -2.9]])


def test_plane_ground_follows_ramps_and_stays_under_stones():
    n = 40
    tilt = np.add.outer(np.arange(n) * RES * math.tan(math.radians(10.0)),
                        np.arange(n) * RES * math.tan(math.radians(20.0)))      # tilted plane, ~22 deg
    pl = th.plane_ground(tilt, 7, RES, 0.05)
    assert np.allclose(pl[3:-3, 3:-3], tilt[3:-3, 3:-3], atol=1e-6)            # a ramp is its own ground
    stone = tilt.copy()
    stone[18:21, 18:21] += 0.2                                                  # 0.6 m wide, 0.2 m stone
    pl = th.plane_ground(stone, 7, RES, 0.05)
    assert np.all(stone[18:21, 18:21] - pl[18:21, 18:21] > 0.18)                # every stone cell stands above it
    slg = th.slope_limited_ground(stone, 5, RES, math.tan(math.radians(40.0)))
    assert stone[19, 19] - slg[19, 19] < 0.15                                   # the slope-limited ground did not
    assert np.allclose(pl[:10, :10][3:, 3:], tilt[:10, :10][3:, 3:], atol=1e-6)


def test_plane_ground_needs_observed_cells():
    h = np.full((20, 20), np.nan)
    h[10, 10] = 1.0
    assert np.isnan(th.plane_ground(h, 7, RES, 0.05)).all()
    line = np.full((20, 20), np.nan)
    line[10, :] = 0.5                                                          # collinear cells: mean, no crash
    pl = th.plane_ground(line, 7, RES, 0.05, min_share=0.1)
    assert np.allclose(pl[10, 3:-3], 0.5)


def test_lower_columns_moves_a_column_down_and_keeps_its_counts():
    z_ref = np.full((2, 3), np.nan, dtype=np.float32)
    vs = np.zeros((2, 3, 100), dtype=np.uint16)
    th.anchor_columns(z_ref, np.array([0]), np.array([1]), np.array([17.13]), 5.0, 0.1)   # a high first return
    assert z_ref[0, 1] == pytest.approx(12.1, abs=1e-4)
    vs[0, 1, 50] = 7                                                                     # canopy voxel at 17.1
    moved = th.lower_columns(z_ref, vs, np.array([0, 0]), np.array([1, 1]), np.array([5.05, 5.30]), 5.0, 0.1)
    assert moved == 1
    assert z_ref[0, 1] == pytest.approx(0.0, abs=1e-4)                                   # 5.05 - 5 on the grid
    assert vs[0, 1].sum() == 0                                                         # 12.1 m shift > the span
    # a smaller shift keeps the counts, moved up by the shift
    z_ref[1, 2] = 2.0
    vs[1, 2, 10] = 3
    assert th.lower_columns(z_ref, vs, np.array([1]), np.array([2]), np.array([1.95]), 5.0, 0.1) == 1
    assert z_ref[1, 2] == pytest.approx(-3.1, abs=1e-4)                                 # 1.95 - 5 on the grid
    assert vs[1, 2, 61] == 3 and vs[1, 2, 10] == 0                                     # same height, 51 bins up
    # returns inside the column or in unfixed cells move nothing
    assert th.lower_columns(z_ref, vs, np.array([1, 0]), np.array([2, 0]), np.array([1.95, -9.0]), 5.0, 0.1) == 0
