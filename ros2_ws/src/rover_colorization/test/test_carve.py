"""R17 free-space carving of colour voxels (EXP_COLOR_019) on synthetic organized scans (VoxelMap needs rclpy)."""

import importlib.util
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from rover_colorization import carve  # noqa: E402

H, W = 32, 360


def directions(rings=H, cols=W, el_lo=-40.0, el_hi=-2.0):
    el = np.radians(np.linspace(el_lo, el_hi, rings))[:, None]
    az = np.radians(np.arange(cols) * 360.0 / cols - 180.0)[None, :]
    return np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el) * np.ones_like(az)], -1)


def ground_scan(z=-1.0, pit=None, pit_floor=-2.0, wall_x=None):
    """Organized 360 deg scan of level ground z below the LiDAR; pit = (x0, x1, y0, y1) drops to pit_floor."""
    d = directions()
    t = z / d[..., 2]
    P = d * t[..., None]
    if pit is not None:
        x0, x1, y0, y1 = pit
        tf = pit_floor / d[..., 2]
        F = d * tf[..., None]
        # a ray enters the pit if it crosses z = ground inside the pit; it then hits the floor or the far wall
        inside = (P[..., 0] > x0) & (P[..., 0] < x1) & (P[..., 1] > y0) & (P[..., 1] < y1)
        floor_in = (F[..., 0] > x0) & (F[..., 0] < x1) & (F[..., 1] > y0) & (F[..., 1] < y1)
        P[inside & floor_in] = F[inside & floor_in]
        wall = inside & ~floor_in                       # hits the far wall x = x1 (between ground and floor)
        tw = x1 / np.where(np.abs(d[..., 0]) > 1e-9, d[..., 0], 1e-9)
        P[wall] = d[wall] * tw[wall][:, None]
    if wall_x is not None:
        tw = wall_x / np.where(d[..., 0] > 1e-9, d[..., 0], np.inf)
        hit = tw < t
        P[hit] = d[hit] * tw[hit][:, None]
    return P


def test_layout_recovers_rings_and_columns():
    S = ground_scan()
    ring, a0, da = carve.scan_layout(S)
    assert np.allclose(np.degrees(ring), np.linspace(-40, -2, H), atol=1e-6)
    assert abs(np.degrees(da) - 1.0) < 1e-6
    assert abs(np.degrees(np.angle(np.exp(1j * (a0 + np.pi))))) < 1e-6
    S[5] = np.nan                                       # a ring without returns is interpolated
    assert np.allclose(np.degrees(carve.scan_layout(S)[0]), np.linspace(-40, -2, H), atol=1e-6)
    assert carve.scan_layout(np.full((H, W, 3), np.nan)) is None


def test_level_ground_is_not_carved_even_grazing():
    S = ground_scan()
    lay = carve.scan_layout(S)
    xy = np.random.default_rng(0).uniform(-25, 25, (20000, 2))
    xy = xy[np.linalg.norm(xy, axis=1) > 1.5]
    for dz in (0.0, 0.025, -0.025):                     # voxel centres on, above and below the ground
        pts = np.column_stack([xy, np.full(len(xy), -1.0 + dz)])
        assert not carve.passed_through(pts, S, np.eye(4), lay).any()


def test_skin_over_a_pit_is_carved_and_its_rims_are_not():
    pit = (4.0, 6.0, -1.0, 1.0)
    S = ground_scan(pit=pit)
    lay = carve.scan_layout(S)
    g = np.mgrid[3.0:7.0:0.05, -2.0:2.0:0.05].reshape(2, -1).T
    skin = np.column_stack([g, np.full(len(g), -1.0)])
    hit = carve.passed_through(skin, S, np.eye(4), lay)
    x, y = skin[:, 0], skin[:, 1]
    deep = (x > 4.2) & (x < 5.6) & (np.abs(y) < 0.8)    # well inside, seen into by every bracketing ray
    assert hit[deep].mean() > 0.9
    ground = (x < 3.8) | (np.abs(y) > 1.2)              # level ground around the pit stays
    assert not hit[ground].any()


def test_no_return_is_no_evidence_and_a_wall_protects_what_is_behind_it():
    S = ground_scan()
    lay = carve.scan_layout(S)
    pts = np.array([[5.0, 0.0, 0.5]])                   # above the ground, in front of no return (sky)
    S2 = S.copy()
    S2[:, 175:186] = np.nan
    assert not carve.passed_through(pts, S2, np.eye(4), lay).any()
    assert carve.passed_through(np.array([[5.0, 0.0, -0.5]]), S, np.eye(4), lay).all()   # a floating point
    Sw = ground_scan(wall_x=3.0)
    assert not carve.passed_through(np.array([[5.0, 0.0, -0.5]]), Sw, np.eye(4), lay).any()


def test_map_transform_is_applied():
    S = ground_scan(pit=(4.0, 6.0, -1.0, 1.0))
    lay = carve.scan_layout(S)
    T = np.eye(4)
    T[:3, :3] = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]        # LiDAR yawed +90 deg in the map, at (10, 20, 3)
    T[:3, 3] = (10.0, 20.0, 3.0)
    p_l = np.array([[5.0, 0.0, -1.0], [2.0, 0.0, -1.0]])
    p_m = p_l @ T[:3, :3].T + T[:3, 3]
    assert carve.passed_through(p_m, S, T, lay).tolist() == [True, False]


def live_module():
    pytest.importorskip("rclpy")
    pytest.importorskip("cv2")
    path = os.path.join(os.path.dirname(__file__), "..", "scripts", "r17_live_colorize.py")
    spec = importlib.util.spec_from_file_location("r17_live_colorize", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_voxel_map_carves_after_min_free_scans_and_never_adds_the_skin_again():
    VoxelMap = live_module().VoxelMap
    S = ground_scan(pit=(4.0, 6.0, -1.0, 1.0))
    lay = carve.scan_layout(S)
    g = np.mgrid[3.0:7.0:0.05, -2.0:2.0:0.05].reshape(2, -1).T + 0.025
    skin = np.column_stack([g, np.full(len(g), -1.0 + 0.01)])
    vm = VoxelMap(0.05, 10 ** 6)
    vm.add(skin, np.full((len(skin), 3), 100), np.zeros(3))
    n0 = len(vm)
    assert vm.carve(S, np.eye(4), lay, radius=10.0, min_free=2) == 0      # one pass-through is not enough
    gone = vm.carve(S, np.eye(4), lay, radius=10.0, min_free=2)
    assert gone > 0 and len(vm) == n0 - gone and len(vm.void) == gone
    vm.add(skin, np.full((len(skin), 3), 100), np.zeros(3))               # a far scan draws the skin again
    assert len(vm) == n0 - gone
    c, rgb = vm.arrays()
    assert len(c) == len(rgb) == len(vm.free) == len(vm.cnt)
    assert not ((c[:, 0] > 4.3) & (c[:, 0] < 5.5) & (np.abs(c[:, 1]) < 0.7)).any()
    assert vm.carve(S, np.eye(4), lay, radius=2.0, min_free=1) == 0        # nothing within 2 m of the LiDAR


def test_supported_finds_a_voxel_straight_below():
    keys = np.array([100, 205, 300], np.int64)
    assert carve.supported(np.array([101, 102, 103, 206, 300]), keys, below=2).tolist() == [True, True, False, True,
                                                                                            False]
    assert not carve.supported(keys, np.zeros(0, np.int64)).any()


def test_voxel_map_keeps_the_upper_layer_of_ground_in_front_of_a_pit():
    VoxelMap = live_module().VoxelMap
    S = ground_scan(pit=(4.0, 6.0, -1.0, 1.0))
    lay = carve.scan_layout(S)
    g = np.mgrid[2.0:3.95:0.05, -0.5:0.5:0.05].reshape(2, -1).T + 0.025
    # noisy ground: layers with voxel centres 7.5 / 2.5 cm above and 2.5 cm below the ground; rays into the pit graze
    # the top layer
    layers = [np.column_stack([g, np.full(len(g), z)]) for z in (-0.91, -0.96, -1.01)]
    removed = {}
    for below in (0, 1):
        vm = VoxelMap(0.05, 10 ** 6)
        vm.add(np.vstack(layers), np.full((3 * len(g), 3), 100), np.zeros(3))
        removed[below] = sum(vm.carve(S, np.eye(4), lay, radius=10.0, min_free=1, below=below) for _ in range(2))
    assert removed[0] > 0                                 # without the rule the grazed upper layer is carved
    assert removed[1] == 0
