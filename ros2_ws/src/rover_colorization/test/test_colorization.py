"""R17 colorization core on synthetic scenes (numpy ray casting; no Gazebo, no ROS)."""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from rover_colorization import calibrate, colorize, panorama, virtual  # noqa: E402
from rover_colorization.camera import (Camera, LINK_FROM_OPTICAL, camera_extrinsic, link_rotation,  # noqa: E402
                                       lidar_pose_in_base, load_calibration, rpy_matrix, save_calibration,
                                       transform)

T_BL = lidar_pose_in_base([0.68, 0.0, 0.466], [0.0, 1.5707963, 0.0])   # dome-forward LiDAR (sim mount)

# Axis-aligned boxes in base_link: (lo, hi, rgb).
SCENE = [
    ((4.0, -3.0, -0.12), (4.3, 3.0, 2.0), (200, 40, 40)),      # red wall 4 m ahead
    ((2.5, -0.6, -0.12), (2.8, 0.2, 0.9), (40, 180, 60)),      # green box in front of it
    ((1.5, 1.2, -0.12), (2.2, 1.6, 1.4), (40, 70, 210)),       # blue post front-left
    ((-5.0, -5.0, -0.17), (8.0, 5.0, -0.12), (120, 120, 120)),  # grey ground slab
]


def cast(origin, dirs):
    """(range, box index) of the first hit for rays from origin (base_link); inf / -1 for a miss."""
    best = np.full(len(dirs), np.inf)
    idx = np.full(len(dirs), -1)
    for k, (lo, hi, _) in enumerate(SCENE):
        with np.errstate(divide="ignore", invalid="ignore"):
            t1 = (np.asarray(lo) - origin) / dirs
            t2 = (np.asarray(hi) - origin) / dirs
        tmin = np.nanmax(np.minimum(t1, t2), axis=1)
        tmax = np.nanmin(np.maximum(t1, t2), axis=1)
        hit = (tmax >= np.maximum(tmin, 1e-6)) & (tmin < best)
        best = np.where(hit, tmin, best)
        idx = np.where(hit, k, idx)
    return best, idx


def render(cam: Camera):
    """RGB image of SCENE for a camera (T_lidar_cam) by ray casting."""
    v, u = np.mgrid[0:cam.height, 0:cam.width]
    uv = np.stack([u.ravel() + 0.5, v.ravel() + 0.5], 1)
    T_base_cam = T_BL @ cam.T_lidar_cam
    d = cam.rays(uv) @ T_base_cam[:3, :3].T
    _, idx = cast(T_base_cam[:3, 3], d)
    col = np.array([s[2] for s in SCENE] + [(0, 0, 0)], np.uint8)
    return col[idx].reshape(cam.height, cam.width, 3)


def lidar_scan(rings=64, cols=720):
    """Organized dome-forward scan: (rings, cols, 3) LiDAR-frame points, nan where no return; and box index."""
    el = np.radians(np.linspace(0.5, 89.5, rings))
    az = np.radians(np.linspace(-180, 180, cols, endpoint=False))
    A, E = np.meshgrid(az, el)
    d_l = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1).reshape(-1, 3)
    d_b = d_l @ T_BL[:3, :3].T
    r, idx = cast(T_BL[:3, 3], d_b)
    r = np.where(r < 40, r, np.nan)
    return (d_l * r[:, None]).reshape(rings, cols, 3), idx.reshape(rings, cols)


def front_cam(width=320, height=240, hfov=90.0, xyz=(0.60, 0.0, 0.55), yaw=0.0, elev=-5.0):
    return Camera.from_fov("front", "pinhole", width, height, hfov, camera_extrinsic(list(xyz), yaw, elev, T_BL))


def test_pinhole_and_fisheye_project_back_their_own_rays():
    for cam in (front_cam(), Camera.from_fov("fish", "equidistant", 400, 300, 190.0,
                                             camera_extrinsic([0.6, 0.07, 0.5], 65, 10, T_BL))):
        uv = np.array([[cam.cx, cam.cy], [30.5, 140.5], [cam.width - 120.5, cam.height - 15.5]])
        pts_opt = cam.rays(uv) * 3.0
        pts = pts_opt @ cam.T_lidar_cam[:3, :3].T + cam.T_lidar_cam[:3, 3]
        uv2, rng, inside = cam.project(pts)
        assert inside.all() and np.allclose(uv2, uv, atol=1e-6) and np.allclose(rng, 3.0)


def test_camera_axis_follows_yaw_and_elevation_in_base_link():
    T = camera_extrinsic([0.6, 0.0, 0.5], 30.0, 20.0, T_BL)
    axis_base = (T_BL @ T)[:3, :3] @ np.array([0, 0, 1.0])
    want = np.array([math.cos(math.radians(20)) * math.cos(math.radians(30)),
                     math.cos(math.radians(20)) * math.sin(math.radians(30)), math.sin(math.radians(20))])
    assert np.allclose(axis_base, want, atol=1e-6)
    right_base = (T_BL @ T)[:3, :3] @ np.array([1.0, 0, 0])
    assert right_base[2] < 1e-9 and right_base[1] < 0                     # image right is to the rover's right


def test_occluded_points_do_not_take_the_occluders_colour():
    cam = front_cam()
    scan, idx = lidar_scan()
    pts, idx = scan.reshape(-1, 3), idx.reshape(-1)
    ok = np.isfinite(pts).all(1)
    pts, idx = pts[ok], idx[ok]
    rgb, src, names, _ = colorize.colorize(pts, {"front": cam}, {"front": render(cam)})
    painted = src >= 0
    truth = np.array([s[2] for s in SCENE])[idx]
    correct = np.all(np.abs(rgb.astype(int) - truth) < 40, axis=1)
    assert painted.sum() > 500
    assert correct[painted].mean() > 0.97                  # silhouettes may blend; occlusion must hold
    wall_behind_box = painted & (idx == 0)
    assert np.all(np.abs(rgb[wall_behind_box].astype(int) - SCENE[0][2]) < 40, axis=1).mean() > 0.97


def test_the_camera_seeing_a_point_nearest_its_centre_wins():
    left = Camera.from_fov("left", "pinhole", 320, 240, 90.0, camera_extrinsic([0.6, 0.0, 0.55], 40.0, 0.0, T_BL))
    front = front_cam(elev=0.0)
    pts_base = np.array([[4.0, 0.0, 0.466], [4.0, 3.3, 0.466]])             # straight ahead; 40 deg left
    pts = (pts_base - T_BL[:3, 3]) @ T_BL[:3, :3]
    imgs = {"left": np.full((240, 320, 3), 10, np.uint8), "front": np.full((240, 320, 3), 250, np.uint8)}
    rgb, src, names, _ = colorize.colorize(pts, {"left": left, "front": front}, imgs, splat_px=0)
    assert [names[s] for s in src] == ["front", "left"]


def test_fisheye_composed_from_faces_matches_a_directly_rendered_fisheye():
    fish = Camera.from_fov("fish", "equidistant", 200, 150, 190.0, camera_extrinsic([0.6, 0.07, 0.5], 65, 10, T_BL))
    faces = {}
    for suffix, dyaw, delev in virtual.FACES:
        R = link_rotation(65, 10) @ rpy_matrix(0.0, -math.radians(delev), math.radians(dyaw))
        T = np.linalg.inv(T_BL) @ transform(R @ LINK_FROM_OPTICAL, [0.6, 0.07, 0.5])
        faces[suffix] = Camera.from_fov(suffix, "pinhole", 256, 256, 90.0, T)
    composed = virtual.compose(fish, faces, {k: render(c) for k, c in faces.items()})
    direct = render(fish)
    x = (np.arange(200) + 0.5 - fish.cx) / fish.fx
    y = (np.arange(150) + 0.5 - fish.cy) / fish.fy
    X, Y = np.meshgrid(x, y)
    inside = np.hypot(X, Y) <= fish.max_theta - 0.05
    same = np.all(np.abs(composed.astype(int) - direct.astype(int)) < 30, axis=2)
    assert same[inside].mean() > 0.97                     # differences only on silhouettes (resampling)


def test_panorama_puts_the_front_wall_in_the_middle_and_leaves_unseen_directions_black():
    cam = front_cam(width=320, height=240, hfov=100.0, elev=0.0)
    pano, src, names = panorama.render({"front": cam}, {"front": render(cam)}, T_BL, width=360, height=180)
    assert tuple(pano[90, 180]) == SCENE[0][2] or tuple(pano[90, 180]) == SCENE[1][2]
    assert src[90, 0] == -1 and pano[90, 0].sum() == 0           # straight behind: no camera


def test_edge_refinement_recovers_a_perturbed_extrinsic():
    true = front_cam(width=480, height=360, hfov=90.0)
    image = render(true)
    scan, _ = lidar_scan(rings=96, cols=900)
    edges = calibrate.lidar_edges(scan)
    bad = true.with_extrinsic(calibrate.perturb(true.T_lidar_cam, [1.5, -1.0, 1.0], [0.02, -0.01, 0.0]))
    ang0, tr0 = calibrate.extrinsic_error(bad.T_lidar_cam, true.T_lidar_cam)
    fixed, c0, c1 = calibrate.refine(bad, edges, image)
    ang1, tr1 = calibrate.extrinsic_error(fixed.T_lidar_cam, true.T_lidar_cam)
    assert c1 < c0 and ang1 < ang0 / 2 and ang1 < 0.8, (ang0, ang1, c0, c1)


def test_calibration_file_round_trip(tmp_path):
    cams = {"front": front_cam()}
    p = tmp_path / "cal.yaml"
    save_calibration(str(p), cams, {"platform": "sim"})
    back = load_calibration(str(p))
    assert np.allclose(back["front"].T_lidar_cam, cams["front"].T_lidar_cam) and back["front"].fx == cams["front"].fx


def test_drive_motion_compensation_moves_the_camera_to_the_scan_time():
    from rover_colorization import drive
    rows = np.array([[0.0, 0, 0, 0, 0, 0, 0, 1], [1.0, 1.0, 0, 0, 0, 0, 0, 1]])
    tr = drive.PoseTrack(rows, max_gap=2.0)
    T = tr.at(0.5)
    assert np.allclose(T[:3, 3], [0.5, 0, 0]) and tr.at(1.5) is None
    T_bl = np.eye(4)
    T_bl[2, 3] = 0.5
    T_lc = np.eye(4)
    # the image was taken 1 s after the scan, 1 m further: in the scan frame the camera is 1 m ahead
    T = drive.compensated(T_lc, T_bl, tr.at(0.0), tr.at(1.0))
    assert np.allclose(T[:3, 3], [1.0, 0, 0])
    assert drive.nearest([0.0, 0.5, 1.0], 0.6, 0.2) == 1 and drive.nearest([0.0, 1.0], 0.5, 0.2) is None
    # quarter turn interpolates through 45 deg
    q90 = [0, 0, np.sin(np.pi / 4), np.cos(np.pi / 4)]
    tr = drive.PoseTrack(np.array([[0.0, 0, 0, 0, 0, 0, 0, 1], [1.0, 0, 0, 0, *q90]]), max_gap=2.0)
    R = tr.at(0.5)[:3, :3]
    assert abs(np.degrees(np.arctan2(R[1, 0], R[0, 0])) - 45.0) < 1e-6


def test_voxel_colors_report_disagreement_between_scans():
    from rover_colorization import drive
    v = drive.VoxelColors(0.1)
    p = np.array([[0.01, 0.01, 0.01]])
    v.add(p, np.array([[100, 100, 100]]), np.array([True]))
    v.add(p, np.array([[120, 120, 120]]), np.array([True]))
    v.add(np.array([[1.0, 1.0, 1.0]]), np.array([[0, 0, 0]]), np.array([False]))
    c, rgb, painted, spread, hits = v.result()
    i = int(np.argmin(np.linalg.norm(c, axis=1)))
    assert painted[i] and rgb[i, 0] == 110 and abs(spread[i] - 10.0) < 1e-6 and hits[i] == 2
    assert (~painted).sum() == 1


def test_balance_recovers_relative_camera_gains():
    from rover_colorization import balance
    rng = np.random.default_rng(3)
    true = rng.uniform(40, 180, (3000, 3))
    g = {"a": np.array([1.0, 1.0, 1.0]), "b": np.array([1.2, 0.9, 1.05]), "c": np.array([0.85, 1.1, 1.0])}
    vis = {"a": np.arange(3000) < 2000, "b": np.arange(3000) >= 1000, "c": (np.arange(3000) % 2) == 0}
    samples = {n: (vis[n], np.where(vis[n][:, None], true * g[n], np.nan)) for n in g}
    gains, pairs, linked = balance.solve_gains(samples)
    assert pairs > 0 and sorted(linked) == ["a", "b", "c"]
    for n in g:   # recovered up to a common factor (log-mean zero)
        ratio = gains[n] / gains["a"]
        assert np.allclose(ratio, g[n] / g["a"], rtol=1e-3), (n, ratio)
    fixed = {n: (vis[n], np.where(vis[n][:, None], true * g[n] / gains[n], np.nan)) for n in g}
    assert balance.seam_error(fixed) < 0.5 < balance.seam_error(samples)


def test_unmasked_blocks_points_on_masked_pixels():
    from rover_colorization.colorize import unmasked
    m = np.zeros((60, 80), bool)
    m[40:, 20:60] = True
    uv = np.array([[40.0, 50.0], [10.0, 10.0]])
    assert unmasked(np.array([True, True]), uv, m).tolist() == [False, True]

def test_body_mask_covers_a_box_below_a_downward_camera():
    from rover_colorization import bodymask
    from rover_colorization.camera import Camera, LINK_FROM_OPTICAL, link_rotation, transform
    urdf = ('<robot name="r"><link name="base_link"><visual><origin xyz="0 0 0"/><geometry><box size="1 1 0.2"/>'
            '</geometry></visual></link><link name="m"><visual><geometry><cylinder radius="0.05" length="0.4"/>'
            '</geometry></visual></link><joint name="j" type="fixed"><parent link="base_link"/><child link="m"/>'
            '<origin xyz="0.3 0 0.3"/></joint></robot>')
    shapes = bodymask.shapes_from_urdf(urdf)
    assert [s[1] for s in shapes] == ["box", "cylinder"] and np.allclose(shapes[1][0][:3, 3], [0.3, 0, 0.3])
    T_bl = np.eye(4)
    # camera 1 m above the box centre looking straight down, 90 deg
    cam = Camera.from_fov("d", "pinhole", 100, 100, 90.0, transform(link_rotation(0, -90) @ LINK_FROM_OPTICAL,
                                                                    [0, 0, 1.0]))
    m = bodymask.mask(cam, shapes, T_bl, grow_px=1, step=0.01)
    assert m[50, 50] and not m[2, 2]
    assert 0.3 < m.mean() < 0.8


def test_rig_refinement_refines_non_anchor_cameras_photometrically():
    """The front camera (many silhouettes) is the anchor; a second camera is fixed from the anchor's colours."""
    true_a = front_cam(width=480, height=360, hfov=90.0)
    true_b = Camera.from_fov("side", "pinhole", 480, 360, 90.0,
                             camera_extrinsic([0.55, -0.3, 0.30], -20.0, -10.0, T_BL))
    images = {"front": render(true_a), "side": render(true_b)}
    scan, _ = lidar_scan(rings=96, cols=900)
    pts = scan.reshape(-1, 3)
    pts = pts[np.isfinite(pts).all(1)]
    edges = calibrate.lidar_edges(scan)
    bad = {"front": true_a.with_extrinsic(calibrate.perturb(true_a.T_lidar_cam, [1.0, -1.0, 0.5], [0, 0, 0])),
           "side": true_b.with_extrinsic(calibrate.perturb(true_b.T_lidar_cam, [2.0, -1.0, 1.5], [0, 0, 0]))}
    fixed, report = calibrate.refine_rig(bad, edges, pts, images, anchors=["front"])
    assert report["front"]["method"] == "edge" and report["side"]["method"] == "photometric", report
    assert report["side"]["shared_points"] >= 200
    for n, true in (("front", true_a), ("side", true_b)):
        a0, _ = calibrate.extrinsic_error(bad[n].T_lidar_cam, true.T_lidar_cam)
        a1, _ = calibrate.extrinsic_error(fixed[n].T_lidar_cam, true.T_lidar_cam)
        assert a1 < a0 / 2 and a1 < 0.8, (n, a0, a1, report)
    auto, rep = calibrate.refine_rig(bad, edges, pts, images)          # sharp edge minima here: both anchors
    assert all(r["anchor"] and r["method"] == "edge" for r in rep.values()), rep


def test_rig_refinement_leaves_a_camera_without_evidence_where_it_was():
    """A camera that sees only sky (no LiDAR return, nothing shared with the anchor) is not moved."""
    true_a = front_cam(width=480, height=360, hfov=90.0)
    sky = Camera.from_fov("sky", "pinhole", 320, 240, 60.0, camera_extrinsic([0.55, 0.0, 0.60], 0.0, 85.0, T_BL))
    images = {"front": render(true_a), "sky": render(sky)}
    scan, _ = lidar_scan(rings=96, cols=900)
    pts = scan.reshape(-1, 3)
    pts = pts[np.isfinite(pts).all(1)]
    bad = {"front": true_a.with_extrinsic(calibrate.perturb(true_a.T_lidar_cam, [1.0, -1.0, 0.5], [0, 0, 0])),
           "sky": sky.with_extrinsic(calibrate.perturb(sky.T_lidar_cam, [1.5, 1.0, -1.0], [0, 0, 0]))}
    fixed, report = calibrate.refine_rig(bad, calibrate.lidar_edges(scan), pts, images, anchors=["front"])
    assert report["sky"]["method"] == "unobservable", report
    assert np.allclose(fixed["sky"].T_lidar_cam, bad["sky"].T_lidar_cam)


def test_half_step_silhouette_lies_outside_the_last_beam_on_the_object():
    scan, idx = lidar_scan(rings=32, cols=360)
    plain = calibrate.lidar_edges(scan, half_step=False)
    half = calibrate.lidar_edges(scan)
    assert len(half) >= len(plain) > 0
    r = lambda p: np.linalg.norm(p, axis=1)
    assert np.allclose(np.sort(r(half))[:5], np.sort(r(plain))[:5], atol=1e-4)  # same ranges, moved direction


def test_photometric_refinement_against_a_true_reference():
    true_a = front_cam(width=480, height=360, hfov=90.0)
    true_b = Camera.from_fov("side", "pinhole", 480, 360, 90.0,
                             camera_extrinsic([0.55, -0.3, 0.30], -20.0, -10.0, T_BL))
    scan, _ = lidar_scan(rings=96, cols=900)
    pts = scan.reshape(-1, 3)
    pts = pts[np.isfinite(pts).all(1)]
    rgb, src, _, _ = colorize.colorize(pts, {"front": true_a}, {"front": render(true_a)})
    bad = true_b.with_extrinsic(calibrate.perturb(true_b.T_lidar_cam, [2.0, -1.0, 1.5], [0, 0, 0]))
    fixed, shared = calibrate.photometric_refine(bad, pts, rgb, src >= 0, render(true_b))
    a0, _ = calibrate.extrinsic_error(bad.T_lidar_cam, true_b.T_lidar_cam)
    a1, _ = calibrate.extrinsic_error(fixed.T_lidar_cam, true_b.T_lidar_cam)
    assert shared >= 200 and a1 < 0.5 and a1 < a0 / 3, (shared, a0, a1)


def test_body_mask_fills_a_part_right_in_front_of_the_lens():
    """A box 5 cm in front of a camera covers most of the image; the mask must be solid, not a dot grid."""
    from rover_colorization import bodymask
    cam = front_cam(width=320, height=240, hfov=90.0, xyz=(0.60, 0.0, 0.55), elev=0.0)
    shapes = [(transform(np.eye(3), [0.66, 0.0, 0.55]), "box", [0.02, 0.3, 0.3])]
    m = bodymask.mask(cam, shapes, T_BL, grow_px=1)
    assert m[60:180, 80:240].mean() > 0.99, m.mean()


def test_body_mask_ignores_a_box_the_camera_sits_in():
    """A camera inside a mount box sees none of its faces (back faces are not rendered)."""
    from rover_colorization import bodymask
    cam = front_cam(width=320, height=240, hfov=90.0, xyz=(0.60, 0.0, 0.55), elev=0.0)
    shapes = [(transform(np.eye(3), [0.60, 0.0, 0.55]), "box", [0.1, 0.1, 0.1])]
    m = bodymask.mask(cam, shapes, T_BL, grow_px=1)
    assert m.mean() < 0.2, m.mean()


def test_rig_refinement_with_position_frees_the_translation_within_bounds():
    """position=True: anchors take a second, six-degree edge search and the others a six-degree photometric one.
    On this synthetic scene the translation is only weakly observable, so the check is that both cameras still
    improve in rotation, the translation stays within its search bounds, and the anchors are reported."""
    true_a = front_cam(width=480, height=360, hfov=90.0)
    true_b = Camera.from_fov("side", "pinhole", 480, 360, 90.0,
                             camera_extrinsic([0.55, -0.3, 0.30], -20.0, -10.0, T_BL))
    images = {"front": render(true_a), "side": render(true_b)}
    scan, _ = lidar_scan(rings=96, cols=900)
    pts = scan.reshape(-1, 3)
    pts = pts[np.isfinite(pts).all(1)]
    bad = {"front": true_a.with_extrinsic(calibrate.perturb(true_a.T_lidar_cam, [1.0, -1.0, 0.5], [0.03, -0.03, 0.02])),
           "side": true_b.with_extrinsic(calibrate.perturb(true_b.T_lidar_cam, [2.0, -1.0, 1.5], [-0.03, 0.02, 0.03]))}
    fixed, report = calibrate.refine_rig(bad, calibrate.lidar_edges(scan), pts, images, anchors=["front"],
                                         position=True)
    assert report["front"].get("position") and report["side"]["method"] == "photometric", report
    for n, true in (("front", true_a), ("side", true_b)):
        a0, t0 = calibrate.extrinsic_error(bad[n].T_lidar_cam, true.T_lidar_cam)
        a1, t1 = calibrate.extrinsic_error(fixed[n].T_lidar_cam, true.T_lidar_cam)
        moved = calibrate.extrinsic_error(fixed[n].T_lidar_cam, bad[n].T_lidar_cam)[1]
        assert a1 < a0 / 1.4 and t1 < t0 + 0.01 and moved <= 0.1 * math.sqrt(3) + 1e-6, (n, a0, a1, t0, t1, report)


def test_kannala_brandt_fisheye_round_trip_and_equisolid_fit():
    """R17.4: a Kannala-Brandt fisheye (calibration file kb_k) projects and back-projects consistently up to the
    200 deg circle, and k = (-1/24, 1/1920, ...) reproduces an equisolid lens (r = 2 f sin(theta/2))."""
    f = 776.8
    k = (-1 / 24, 1 / 1920, -1 / 322560, 1 / 92897280)            # Taylor series of 2 sin(theta/2) / theta
    cam = Camera("kb", "equidistant", 3264, 2464, f, f, 1632.0, 1232.0, np.eye(4), math.radians(100.0), k)
    th = np.radians(np.arange(1.0, 100.0, 1.0))
    pts = np.stack([np.sin(th), np.zeros_like(th), np.cos(th)], 1) * 5.0
    uv, _, inside = cam.project(pts)
    assert np.allclose(np.hypot(uv[:, 0] - 1632.0, uv[:, 1] - 1232.0), 2 * f * np.sin(th / 2), atol=0.05)
    back = cam.rays(uv)
    assert np.degrees(np.arccos(np.clip(np.sum(back * pts / 5.0, 1), -1, 1))).max() < 1e-4
    assert np.allclose(cam.pixel_theta(uv), th, atol=1e-6)
    again = Camera.from_dict("kb", cam.to_dict())
    assert again.k == cam.k and again.with_extrinsic(np.eye(4)).k == cam.k
