"""Unit tests for map_projection obstacle sub-cell refinement (EXP_NAV_008, obstacle_refine)."""

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location("map_projection", SCRIPTS / "map_projection.py")
mp = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mp)


def fake(cells=4, f=2, bins=20):
    """A 4 x 4 cell map (0.2 m), 0.1 m sub-cells, z bins of 0.1 m from -1 m; ground at 0."""
    n = SimpleNamespace(refine=f, z_min=-1.0, z_bin=0.1, bins=bins, obstacle_min=0.15, obstacle_max=1.2,
                        min_scans=3, min_voxel_scans=2, refined_open=0)
    n.fine_voxels = np.zeros((cells * f, cells * f, bins), np.uint8)
    n.refine_obstacles = mp.MapProjection.refine_obstacles.__get__(n)
    return n


def zbin(n, z):
    return int((z - n.z_min) / n.z_bin)


def test_the_free_half_of_a_wall_cell_opens_and_the_wall_half_stays_lethal():
    n = fake()
    trav = np.full((4, 4), 5, np.int8)
    trav[:, 2] = 100                       # a wall cell column (x 0.4-0.6 m)
    band_lethal = trav == 100
    ground = np.zeros((4, 4))
    # sub-cell column 4 (x 0.4-0.5): ground only; column 5 (x 0.5-0.6): the wall face, returns in the band
    n.fine_voxels[:, 4, zbin(n, 0.0)] = 10
    n.fine_voxels[:, 5, zbin(n, 0.0)] = 10
    n.fine_voxels[:, 5, zbin(n, 0.5)] = 10
    fine = n.refine_obstacles(trav, band_lethal, ground)
    assert fine.shape == (8, 8)
    assert (fine[:, 4] == 5).all() and (fine[:, 5] == 100).all()
    assert (fine[:, :4] == 5).all() and n.refined_open == 4 * 2


def test_no_ground_return_or_a_few_band_returns_or_no_drivable_neighbour_keep_the_cell_lethal():
    n = fake()
    trav = np.full((4, 4), 100, np.int8)
    trav[0, 0] = 7                          # one drivable cell beside cell (0, 1) and (1, 1) only
    band_lethal = trav == 100
    ground = np.zeros((4, 4))
    n.fine_voxels[0:2, 2, zbin(n, 0.0)] = 10   # cell (0, 1) left sub-cells: ground ...
    n.fine_voxels[0:2, 2, zbin(n, 0.4)] = 3    # ... but 3 band scans: an obstacle, stays lethal
    n.fine_voxels[0:2, 3, zbin(n, 0.0)] = 10   # cell (0, 1) right sub-cells: ground only -> open (value 7)
    n.fine_voxels[6:8, 6:8, zbin(n, 0.0)] = 10  # cell (3, 3): ground only but no drivable neighbour -> lethal
    fine = n.refine_obstacles(trav, band_lethal, ground)
    assert (fine[0:2, 2] == 100).all()
    assert (fine[0:2, 3] == 7).all()
    assert (fine[6:8, 6:8] == 100).all()
    assert (fine[2:4, 2:4] == 100).all()       # cell (1, 1): no sub-cell saw ground


def test_cells_that_are_not_band_lethal_are_only_replicated():
    n = fake()
    trav = np.array([[0, 100], [-1, 50]], np.int8)
    n.fine_voxels = np.zeros((4, 4, n.bins), np.uint8)
    n.fine_voxels[:, :, zbin(n, 0.0)] = 10
    fine = n.refine_obstacles(trav, np.zeros((2, 2), bool), np.zeros((2, 2)))
    assert (fine == np.repeat(np.repeat(trav, 2, 0), 2, 1)).all()


def test_ratio_vote_outvotes_a_few_stray_band_returns_but_keeps_a_real_obstacle():
    """EXP_NAV_013 P17: with obstacle_refine_ratio a sub-cell needs band returns in >= scan_ratio of its scans."""
    n = fake()
    n.refine_ratio, n.scan_ratio = True, 0.3
    trav = np.full((4, 4), 5, np.int8)
    trav[:, 2] = 100
    band_lethal = trav == 100
    ground = np.zeros((4, 4))
    n.fine_scans = np.zeros((8, 8), np.uint8)
    n.fine_voxels[:, 4, zbin(n, 0.0)] = 40     # beside the wall: ground in 40 scans ...
    n.fine_voxels[:, 4, zbin(n, 0.5)] = 5      # ... and 5 stray band returns (12 %): opens with the vote
    n.fine_scans[:, 4] = 40
    n.fine_voxels[:, 5, zbin(n, 0.0)] = 40     # the wall face: band returns in 30 of 40 scans: stays lethal
    n.fine_voxels[:, 5, zbin(n, 0.5)] = 30
    n.fine_scans[:, 5] = 40
    fine = n.refine_obstacles(trav, band_lethal, ground)
    assert (fine[:, 4] == 5).all() and (fine[:, 5] == 100).all()
    n.refine_ratio = False                     # plain count: 5 >= min_scans keeps the free half closed
    fine = n.refine_obstacles(trav, band_lethal, ground)
    assert (fine[:, 4] == 100).all()
