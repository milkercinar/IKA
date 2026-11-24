"""Unit tests for scripts/terrain_hazards.py (MVP R16 rough terrain, simulation placeholders)."""

import importlib.util
import math
from pathlib import Path

import numpy as np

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
