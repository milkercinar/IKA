"""R17 dense colour (organized-scan mesh) and fisheye lens masks on synthetic data (numpy only; no Gazebo, no ROS)."""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from rover_colorization import dense, rig  # noqa: E402
from rover_colorization.camera import Camera, rpy_matrix  # noqa: E402


def plane_scan(rings=16, cols=90, z=-1.0, wall_x=None):
    """Organized scan (rings x cols x 3) of a level plane z below the sensor, optionally cut by a wall x = wall_x."""
    el = np.radians(np.linspace(-40, -10, rings))[:, None]
    az = np.radians(np.linspace(-60, 60, cols))[None, :]
    d = np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el) * np.ones_like(az)], -1)
    t = z / d[..., 2]
    P = d * t[..., None]
    if wall_x is not None:
        tw = wall_x / d[..., 0]
        hit = tw < t
        P[hit] = d[hit] * tw[hit][:, None]
    return P


def forward_camera(w=160, h=120, hfov=100.0):
    # optical z forward (= +x), x right (= -y), y down (= -z)
    T = np.eye(4)
    T[:3, :3] = np.column_stack([[0, -1, 0], [0, 0, -1], [1, 0, 0]])
    return Camera.from_fov("f", "pinhole", w, h, hfov, T)


def test_grid_mesh_keeps_level_ground_and_drops_the_jump_to_a_wall():
    flat = plane_scan()
    _, tris = dense.grid_triangles(flat, edge_abs=0.2, edge_rel=0.03, up=[0, 0, 1], flat_deg=20, flat_max_edge=3.0,
                                   wrap=False)
    assert len(tris) == 2 * 15 * 89                      # every quad of a level plane is kept
    cut = plane_scan(wall_x=2.0)
    P, tris_c = dense.grid_triangles(cut, edge_abs=0.2, edge_rel=0.03, up=None, wrap=False)
    e = np.stack([np.linalg.norm(P[tris_c[:, a]] - P[tris_c[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
    r = np.linalg.norm(P[tris_c], axis=2).mean(1)
    assert np.all(e.max(1) <= 0.2 + 0.03 * r + 1e-9)    # no triangle bridges the ground/wall jump


def sliver_scan(step=0.0, noise=0.015, seed=1):
    """Ground ahead as the dome LiDAR sees it near its axis (EXP_COLOR_018): rings 1 m apart (x 4..12 m), columns
    1 cm apart (y), the sensor 0.6 m up, gaussian height noise; optionally a step of `step` m up from x 8 m on."""
    x = np.arange(4.0, 12.5, 1.0)[:, None] * np.ones((1, 60))
    y = np.ones((len(x), 1)) * (np.arange(60) * 0.01)[None, :]
    z = -0.6 + np.where(x >= 8.0, step, 0.0) + np.random.default_rng(seed).normal(0.0, noise, x.shape)
    return np.stack([x, y, z], -1)


def test_level_tol_keeps_noisy_ground_slivers_and_still_drops_steep_ones():
    kw = dict(edge_abs=0.2, edge_rel=0.03, up=[0, 0, 1], flat_deg=20, flat_max_edge=3.0, wrap=False)
    scan = sliver_scan()
    n_all = 2 * (scan.shape[0] - 1) * (scan.shape[1] - 1)
    _, normal = dense.grid_triangles(scan, **kw)
    _, edge = dense.grid_triangles(scan, level_tol=0.05, **kw)
    assert len(normal) < 0.6 * n_all                    # the normal test drops most noisy slivers (the holes)
    assert len(edge) >= 0.97 * n_all                    # the edge slope test keeps level ground (3 sigma tol)
    P, t = dense.grid_triangles(sliver_scan(step=0.5), level_tol=0.05, **kw)
    bridged = (P[t][:, :, 0].min(1) < 8.0) & (P[t][:, :, 0].max(1) >= 8.0)
    assert not bridged.any()                            # a 0.5 m rise over 1 m (27 deg) is not level ground
    assert len(t) >= 0.97 * (n_all - 2 * (scan.shape[1] - 1))   # the rest of the ground is kept


def test_rendered_range_matches_the_plane_and_nearest_surface_wins():
    cam = forward_camera()
    flat = plane_scan(rings=40, cols=200)
    P, tris = dense.grid_triangles(flat, up=[0, 0, 1], wrap=False)
    R = dense.render_range(cam, P, tris, step=2)
    v, u = np.nonzero(np.isfinite(R))
    assert len(v) > 500
    pts, _ = dense.backproject(cam, R, 2)
    assert np.allclose(pts[:, 2], -1.0, atol=0.02)      # back-projected pixels lie on the plane
    cut = plane_scan(rings=40, cols=200, wall_x=2.0)
    P2, t2 = dense.grid_triangles(cut, up=[0, 0, 1], wrap=False)
    p2, _ = dense.backproject(cam, dense.render_range(cam, P2, t2, step=2), 2)
    assert p2[:, 0].max() <= 2.0 + 0.02                 # nothing is drawn behind the wall


def test_lens_mask_keeps_only_the_narrow_fisheye_image_of_each_face():
    cfg = {"sensor_px": [1640, 1232], "layouts": {"L": {"cameras": {
        "c": {"xyz": [0.6, 0.0, 0.5], "yaw_deg": 0, "elev_deg": 0, "model": "fisheye", "fov_deg": [128, 96],
              "sensor_px": [1640, 1232]}}}}}
    dims = {"sensor_mounts": {"lidar_link": {"xyz": [0.68, 0.0, 0.466], "rpy": [0.0, 1.5707963, 0.0]}}}
    _, renders, _ = rig.build(cfg["layouts"]["L"], cfg, dims, face_px=64)

    def rpy(R):
        return [math.atan2(R[2, 1], R[2, 2]), -math.asin(max(-1.0, min(1.0, R[2, 0]))), math.atan2(R[1, 0], R[0, 0])]

    doc = {"layout": "L", "cameras": [{"name": r["name"], "camera": r["camera"], "xyz": r["xyz"], "rpy": rpy(r["R"]),
                                       "hfov_deg": r["hfov_deg"], "width": r["width"], "height": r["height"]}
                                      for r in renders]}
    m = rig.lens_masks(doc, cfg, dims)
    keep = {k: 1.0 - v.mean() for k, v in m.items()}
    assert keep["c_f"] == 1.0                            # the forward face lies inside 128 x 96 deg
    assert 0.1 < keep["c_l"] < 0.35 and 0.1 < keep["c_r"] < 0.35     # 45..64 deg of the side faces
    assert keep["c_u"] < keep["c_l"] and keep["c_d"] < keep["c_l"]   # vertical half angle 48 deg
    assert rig.lens_masks({**doc, "layout": "unknown"}, cfg, dims) == {}


def test_circular_fisheye_images_its_200_deg_circle_and_leaves_the_corners_black():
    dims = {"sensor_mounts": {"lidar_link": {"xyz": [0.68, 0.0, 0.466], "rpy": [0.0, 1.5707963, 0.0]}}}
    cfg = {"sensor_px": [1640, 1232], "layouts": {"c": {"cameras": {"c": {
        "xyz": [0.6, 0.0, 0.5], "yaw_deg": 0, "elev_deg": 0, "roll_deg": 0, "model": "fisheye", "fov_deg": [200, 182],
        "focal_px": 388.4, "circle_deg": 200, "face_px": 64, "sensor_px": [1640, 1232]}}}}}
    cams, renders, _ = rig.build(cfg["layouts"]["c"], cfg, dims)
    cam = cams["c"]
    assert abs(cam.fx - 388.4) < 1e-6 and abs(math.degrees(cam.max_theta) - 100.0) < 1e-6
    assert {r["width"] for r in renders} == {64}
    # rays in the optical frame (z forward): 95 deg off the axis to the side is imaged, 105 deg is not
    d = lambda deg: np.array([[math.sin(math.radians(deg)), 0.0, math.cos(math.radians(deg))]]) * 5.0
    P = lambda v: v @ cam.T_lidar_cam[:3, :3].T + cam.T_lidar_cam[:3, 3]
    assert cam.project(P(d(95)))[2][0] and not cam.project(P(d(105)))[2][0]
    # the circle (radius f * 100 deg = 678 px) is wider than the sensor's half height (616 px: top/bottom cropped)
    # and narrower than its half width (820 px) and corners (1026 px): the sides and corners stay black
    radius = cam.fx * cam.max_theta
    assert cam.cy < radius < cam.cx < math.hypot(cam.cx, cam.cy)


def test_pov_view_looks_forward_left_and_up():
    from rover_colorization import panorama
    d = panorama.view_directions(0.0, 0.0, 90.0, 5, 3)
    assert np.allclose(d[1, 2], [1.0, 0.0, 0.0])                          # centre pixel: straight ahead
    assert d[1, 0, 1] > 0.5 and d[0, 2, 2] > 0.3                         # left column looks left, top row up
    d = panorama.view_directions(90.0, 0.0, 90.0, 5, 3)
    assert np.allclose(d[1, 2], [0.0, 1.0, 0.0], atol=1e-9)               # yaw +90: to the left


def test_triangle_samples_cover_the_mesh_at_the_spacing():
    P = np.array([[0.0, 0, 0], [2.0, 0, 0], [0.0, 2.0, 0], [0.01, 0, 0], [0.02, 0, 0], [0.01, 0.01, 0]])
    big = dense.sample_triangles(P, np.array([[0, 1, 2]]), spacing=0.1)
    assert np.all(big[:, 0] + big[:, 1] <= 2.0 + 1e-9) and np.all(big >= -1e-9)
    # every point of the big triangle has a sample within the spacing
    g = np.stack(np.meshgrid(np.linspace(0, 2, 41), np.linspace(0, 2, 41)), -1).reshape(-1, 2)
    g = g[g.sum(1) <= 2.0]
    d = np.min(np.linalg.norm(g[:, None, :] - big[None, :, :2], axis=2), axis=1)
    assert d.max() <= 0.1
    tiny = dense.sample_triangles(P, np.array([[3, 4, 5]]), spacing=0.1)
    assert len(tiny) == 1 and np.allclose(tiny[0], P[3:].mean(0))   # a triangle below the spacing: its centroid


def test_silhouette_cells_are_unreliable():
    R = np.full((20, 20), 5.0, np.float32)
    R[:, :8] = np.nan                                      # sky to the left
    R[10:, 12:] = 2.0                                      # a nearer object
    bad = dense.unreliable(R, k=1)
    assert bad[:, :8].all()                                # no surface
    assert bad[5, 8] and not bad[5, 10]                    # one-cell rim next to the sky, interior kept
    assert bad[12, 11] and bad[12, 12] and not bad[3, 15] and not bad[16, 17]   # both sides of the jump
    # a ramp of ranges (ground at a grazing angle) is no jump
    G = np.tile(np.linspace(2.0, 20.0, 30, dtype=np.float32) ** 1.5, (10, 1)).T.copy()
    assert not dense.unreliable(G, k=1)[1:-1, 1:-1].any()


def test_surface_points_colour_the_plane_uniformly_and_never_the_sky_rim():
    cam = forward_camera(w=320, h=240, hfov=100.0)
    flat = plane_scan(rings=40, cols=200)
    img = np.zeros((240, 320, 3), np.uint8)
    img[:120] = (200, 220, 250)                            # sky above the horizon (never on the plane)
    img[120:] = (120, 100, 80)
    p, c, r = dense.surface_points(flat, {"f": cam}, {"f": img}, step=2, spacing=0.05, max_range=30.0,
                                   max_range_level=6.0, erode=1, up=[0, 0, 1], wrap=False)
    assert len(p) > 1000 and np.allclose(p[:, 2], -1.0, atol=0.02)
    assert np.all(r <= 6.0 + 0.5) and np.all(c == (120, 100, 80))
    # density: far samples are as close together as near ones (no grazing stripes)
    far = p[(r > 4.5) & (r < 5.5)]
    from scipy.spatial import cKDTree
    d, _ = cKDTree(far[:, :2]).query(far[:, :2], k=2)
    assert np.median(d[:, 1]) < 0.06


def test_view_weight_prefers_mid_range_views():
    w = dense.view_weight(np.array([0.5, 1.5, 2.25, 3.0, 8.0, 16.0]), near=1.5, full=3.0, far=8.0)
    assert w[0] == w[1] == 0.05 and abs(w[2] - 0.5) < 1e-9 and w[3] == w[4] == 1.0 and abs(w[5] - 0.25) < 1e-9
