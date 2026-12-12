#!/usr/bin/env python3
"""Live R17 hemisphere colorization for the simulation demo (simulation only, display only).

A LiDAR scan (/sensors/lidar/points) is painted with the newest image of each rig camera
(/sim/r17/cam/<name>/image, sim.launch.py camera_rig:=RIG.yaml). The last --scan-buffer seconds of scans are kept
and the unpainted scan closest in time to the images is used: pairing only the newest scan with the newest image
locked into a constant 0.4 s offset after ~50 s and every scan was skipped (EXP_COLOR_012 pilots). The camera is moved to the scan time with the
odom->base_link transform (motion compensation), the rover's own body is masked (vehicle URDF), and the nearest
visible point wins per pixel (rover_colorization.colorize). With --dense STEP (default 2) the organized scan is
meshed (rings x columns, rover_colorization.dense) and every STEP x STEP camera pixel on the mesh becomes a coloured
point, so the colour has camera density instead of LiDAR density (--dense 0: paint the LiDAR points only).
Published, both simulation-only display topics:
  /sim/r17/colorized_scan  PointCloud2 xyz+rgb, the painted points of the newest scan, in the LiDAR frame
  /sim/r17/colorized_map   PointCloud2 xyz+rgb, painted voxels accumulated in the map frame
Colours are appearance only: never a traversability or ground-safety statement. Nothing commands the vehicle.
Default (EXP_COLOR_017, 2026-12-07): --mode surface: the scan mesh is sampled every --spacing m and each sample is
coloured from the camera that sees it best (rover_colorization.dense.surface_points), silhouettes are not coloured
(--erode), only colours seen within --map-max-range (ground: --map-max-range-level) enter the map, and they are
fused by a range weight (dense.view_weight): no stripes on far ground, no sky on tree rims, the nearest views win.
Usage: r17_live_colorize.py RIG.yaml ROBOT.urdf [--mode surface|pixels] [--spacing 0.04] [--erode 2]
       [--map-max-range 30] [--map-max-range-level 25] [--dense 2] [--voxel 0.05] [--max-dt 0.8] [--hz 1.0]
       [--scan-buffer 3] [--map-frame map] [--map-cap 3000000] [--map-every 2] [--carve-radius 10]
Free-space carving (EXP_COLOR_019): voxels later scans look through (the false skin a far scan draws over a pit or
trench) are removed from the map (rover_colorization.carve); --carve-radius 0 turns it off.
"""

import argparse
import array
import os
import sys
import time

import numpy as np
import rclpy
import rclpy.executors
import yaml
from rclpy.duration import Duration
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import Image, PointCloud2, PointField
from tf2_ros import Buffer, TransformListener

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))

from rover_colorization import bodymask, carve, dense, drive, rig as rigmod  # noqa: E402
from rover_colorization.camera import rpy_matrix  # noqa: E402
from rover_colorization.colorize import colorize  # noqa: E402


def cloud_xyz(m):
    """(height, width, 3) float64: rings x columns for an organized scan, NaN where there is no return."""
    off = {f.name: f.offset for f in m.fields}
    dt = np.dtype({"names": ["x", "y", "z"], "formats": ["<f4"] * 3,
                   "offsets": [off["x"], off["y"], off["z"]], "itemsize": m.point_step})
    rows = np.frombuffer(bytes(m.data), dtype=np.uint8).reshape(m.height, m.row_step)[:, :m.width * m.point_step]
    a = np.frombuffer(rows.tobytes(), dtype=dt)
    return np.stack([a["x"], a["y"], a["z"]], -1).astype(np.float64).reshape(m.height, m.width, 3)


def stamp(msg):
    return msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9


def tf_matrix(t):
    q, p = t.transform.rotation, t.transform.translation
    T = np.eye(4)
    T[:3, :3] = drive.quat_matrix(q.x, q.y, q.z, q.w)
    T[:3, 3] = (p.x, p.y, p.z)
    return T


def xyzrgb_cloud(header, pts, rgb):
    """PointCloud2 with float32 x, y, z and the packed float32 rgb field RViz reads."""
    n = len(pts)
    buf = np.zeros(n, dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("rgb", "<u4")])
    buf["x"], buf["y"], buf["z"] = pts[:, 0], pts[:, 1], pts[:, 2]
    rgb = rgb.astype(np.uint32)
    buf["rgb"] = (rgb[:, 0] << 16) | (rgb[:, 1] << 8) | rgb[:, 2]
    m = PointCloud2()
    m.header = header
    m.height, m.width = 1, n
    m.fields = [PointField(name=k, offset=4 * i, datatype=PointField.FLOAT32, count=1)
                for i, k in enumerate(("x", "y", "z", "rgb"))]
    m.is_bigendian, m.point_step, m.row_step, m.is_dense = False, 16, 16 * n, True
    m.data = array.array("B", buf.tobytes())   # bytes go through a per-byte Python check in rclpy (1 s per 1 M points)
    return m


class VoxelMap:
    """Weighted mean colour per voxel, vectorised (one int64 key per voxel); the weight of an observation comes from
    dense.view_weight (EXP_COLOR_017), all 1 = plain running mean. Over the cap, the voxels farthest from the newest
    scan are dropped, so the map is a rolling window around the rover. carve() removes voxels that later scans looked
    through (rover_colorization.carve, EXP_COLOR_019); their keys are kept (void): a far scan cannot add them again."""

    B = 1 << 20

    def __init__(self, voxel, cap):
        self.voxel, self.cap = voxel, cap
        self.key = np.zeros(0, np.int64)
        self.sum = np.zeros((0, 3))
        self.cnt = np.zeros(0)
        self.free = np.zeros(0)                     # scans that passed through each voxel
        self.void = np.zeros(0, np.int64)           # sorted keys of carved voxels

    def __len__(self):
        return len(self.key)

    def keys(self, pts):
        v = np.floor(pts / self.voxel).astype(np.int64) + self.B // 2
        return (v[:, 0] << 42) | (v[:, 1] << 21) | v[:, 2]

    def add(self, pts, rgb, centre, weight=None):
        w = np.ones(len(rgb)) if weight is None else np.asarray(weight, float)
        k = self.keys(pts)
        if len(self.void):
            new = ~np.isin(k, self.void)
            k, rgb, w = k[new], rgb[new], w[new]
        k = np.concatenate([self.key, k])
        s = np.concatenate([self.sum, rgb.astype(float) * w[:, None]])
        c = np.concatenate([self.cnt, w])
        f = np.concatenate([self.free, np.zeros(len(w))])
        uk, inv = np.unique(k, return_inverse=True)
        self.key = uk
        self.cnt = np.bincount(inv, weights=c, minlength=len(uk))
        self.free = np.bincount(inv, weights=f, minlength=len(uk))
        self.sum = np.stack([np.bincount(inv, weights=s[:, i], minlength=len(uk)) for i in range(3)], 1)
        if len(uk) > self.cap:
            d = np.linalg.norm(self.centres() - centre, axis=1)
            self._keep(np.sort(np.argpartition(d, self.cap)[:self.cap]))
            if len(self.void) > self.cap:           # forget the carved keys farthest from the rover
                vd = np.linalg.norm(self.centres(self.void) - centre, axis=1)
                self.void = np.sort(self.void[np.argpartition(vd, self.cap)[:self.cap]])

    def _keep(self, idx):
        self.key, self.sum, self.cnt, self.free = self.key[idx], self.sum[idx], self.cnt[idx], self.free[idx]

    def carve(self, scan, T_ml, layout, radius, min_free=2, abs_m=0.15, rel=0.03, below=1):
        """Count the scan's pass-throughs of the voxels within radius (m) of the LiDAR and remove the voxels passed
        through by >= min_free scans that have no voxel 1..below voxels under them. Returns the number removed."""
        if not len(self.key) or layout is None or radius <= 0:
            return 0
        c = self.centres()
        near = np.nonzero(np.sum((c - T_ml[:3, 3]) ** 2, 1) < radius * radius)[0]
        hit = carve.passed_through(c[near], scan, T_ml, layout, abs_m, rel)
        self.free[near[hit]] += 1
        gone = self.free >= min_free
        if below > 0 and gone.any():
            g = np.nonzero(gone)[0]
            gone[g[carve.supported(self.key[g], self.key, below)]] = False
        n = int(gone.sum())
        if n:
            self.void = np.union1d(self.void, self.key[gone])
            self._keep(np.nonzero(~gone)[0])
        return n

    def centres(self, key=None):
        key = self.key if key is None else key
        m = (1 << 21) - 1
        v = np.stack([(key >> 42) & m, (key >> 21) & m, key & m], 1) - self.B // 2
        return (v + 0.5) * self.voxel

    def arrays(self):
        mean = self.sum / np.maximum(self.cnt, 1e-9)[:, None]
        return self.centres(), np.clip(np.round(mean), 0, 255).astype(np.uint8)


def main():
    import cv2  # noqa: F401  (colorize's depth buffer needs OpenCV)
    ap = argparse.ArgumentParser()
    ap.add_argument("rig")
    ap.add_argument("urdf")
    ap.add_argument("--mode", choices=["surface", "pixels"], default="surface",
                    help="surface: the scan mesh sampled every --spacing m and coloured (EXP_COLOR_017); pixels: one "
                         "point per --dense camera pixel step (EXP_COLOR_012..016)")
    ap.add_argument("--spacing", type=float, default=0.04, help="surface mode: sample spacing on the mesh (m)")
    ap.add_argument("--erode", type=int, default=2,
                    help="surface mode: grid cells around a silhouette / depth jump a camera does not colour")
    ap.add_argument("--map-max-range", type=float, default=30.0,
                    help="only colours seen within this range (m) enter the map (trees, walls)")
    ap.add_argument("--map-max-range-level", type=float, default=25.0,
                    help="level surfaces (ground) only within this range (m): far ground is grazed and coarse")
    ap.add_argument("--w-near", type=float, default=0.6, help="fusion weight ramp start (m, dense.view_weight)")
    ap.add_argument("--w-full", type=float, default=1.2, help="fusion weight 1 from here (m)")
    ap.add_argument("--w-far", type=float, default=4.0, help="fusion weight falls as (w_far / range)^2 beyond (m)")
    ap.add_argument("--dense", type=int, default=2, help="camera pixel step of the mesh render (0: LiDAR points only)")
    ap.add_argument("--voxel", type=float, default=0.05)
    ap.add_argument("--margin", type=float, default=0.02, help="image-border margin for point painting")
    ap.add_argument("--max-dt", type=float, default=0.8,
                    help="largest image-scan stamp gap (s); 0.8 bridges one dropped 2 Hz frame, the camera "
                         "pose is motion compensated to the scan stamp (EXP_COLOR_016: partial sets 12 -> 0)")
    ap.add_argument("--hz", type=float, default=1.0)
    ap.add_argument("--scan-buffer", type=float, default=3.0, help="seconds of LiDAR scans kept for image pairing")
    ap.add_argument("--map-frame", default="map")
    ap.add_argument("--map-cap", type=int, default=3000000,
                    help="voxel cap; the demo filled 1.5 M and then dropped mapped areas (EXP_COLOR_017)")
    ap.add_argument("--map-every", type=int, default=2, help="publish the map every N coloured scans")
    ap.add_argument("--carve-radius", type=float, default=10.0,
                    help="free-space carving: voxels within this range (m) of the LiDAR that later scans look through "
                         "are removed (false skin over pits and trenches, EXP_COLOR_019); 0 = off")
    ap.add_argument("--carve-min-free", type=int, default=2, help="scans that must pass through a voxel to remove it")
    ap.add_argument("--carve-abs", type=float, default=0.15, help="a ray passes a voxel when it hits this far (m) ...")
    ap.add_argument("--carve-rel", type=float, default=0.03, help="... plus this share of its range beyond the voxel")
    ap.add_argument("--carve-below", type=int, default=1,
                    help="a voxel with a voxel 1..N voxels under it is a surface layer and is never carved (0: off)")
    ap.add_argument("--edge-abs", type=float, default=0.2)
    ap.add_argument("--edge-rel", type=float, default=0.03)
    ap.add_argument("--flat-deg", type=float, default=20.0)
    ap.add_argument("--flat-max-edge", type=float, default=3.0)
    a = ap.parse_args()
    load = lambda p: yaml.safe_load(open(os.path.join(ROOT, p), encoding="utf-8"))
    dims = load("config/simulation/sandbox_dimensions.yaml")
    fp = np.array(dims["base_envelope"]["navigation_footprint_xy_m"])
    foot = (fp[:, 0].min() - 0.1, fp[:, 0].max() + 0.1, np.abs(fp[:, 1]).max() + 0.1)
    rig = yaml.safe_load(open(a.rig, encoding="utf-8"))
    T_bl = rigmod.base_lidar(dims)
    cams = {c["name"]: rigmod.render_camera({**c, "R": rpy_matrix(*c["rpy"])}, T_bl) for c in rig["cameras"]}
    shapes = bodymask.shapes_from_urdf(open(a.urdf, encoding="utf-8").read())
    masks = {n: bodymask.mask(c, shapes, T_bl) for n, c in cams.items()}
    for n, m in rigmod.lens_masks(rig, load("docs/15_research/r17_camera_layouts.yaml"), dims).items():
        masks[n] = masks[n] | m                            # fisheye faces: only the real lens image
    up = T_bl[:3, :3].T @ np.array([0.0, 0.0, 1.0])        # vehicle up in the LiDAR frame (level triangles)
    tri_kw = dict(edge_abs=a.edge_abs, edge_rel=a.edge_rel, up=up if a.flat_deg > 0 else None,
                  flat_deg=a.flat_deg, flat_max_edge=a.flat_max_edge)

    rclpy.init()
    node = rclpy.create_node("r17_live_colorize", parameter_overrides=[Parameter("use_sim_time", value=True)])
    log = node.get_logger()
    tfb = Buffer(cache_time=Duration(seconds=30.0))
    # TF on its own node and thread (EXP_COLOR_017 live): a paint step takes 2-4 s; spun by this node's executor,
    # /tf (~43 msg/s) overflowed the 100-message queue in every step and the lookups interpolated over the gaps,
    # so far trees were smeared and their silhouettes' sky pixels landed beside the crowns (0.53 % sky voxels live,
    # 0.003 % replaying the same recording). The buffer is thread safe.
    tf_listener = TransformListener(tfb, None, spin_thread=True, qos=QoSProfile(
        depth=2000, durability=DurabilityPolicy.VOLATILE, history=HistoryPolicy.KEEP_LAST))
    latest = {"scans": [], "done": -1.0}            # recent scans (stamp, msg); stamp of the last painted scan
    images = {}                                     # camera -> (stamp, image) of the last --scan-buffer + --max-dt s, oldest first
    pub_scan = node.create_publisher(PointCloud2, "/sim/r17/colorized_scan", 2)
    pub_map = node.create_publisher(PointCloud2, "/sim/r17/colorized_map", 1)
    vmap = VoxelMap(a.voxel, a.map_cap)

    def cam_cb(name):
        def cb(m):
            im = np.frombuffer(m.data, np.uint8).reshape(m.height, m.width, -1)[:, :, :3]
            if m.encoding.lower().startswith("bgr"):
                im = im[:, :, ::-1]
            # Keep every frame as long as a buffered scan may still need it (EXP_COLOR_014: with only the last 3
            # frames, ~1.5 s, a colorizer 1-2 s behind found only frames 0.5-0.7 s newer than its scan).
            t = stamp(m)
            images[name] = [e for e in images.get(name, []) if e[0] > t - a.scan_buffer - a.max_dt] + \
                [(t, np.ascontiguousarray(im))]
        return cb

    for n in cams:
        node.create_subscription(Image, f"/sim/r17/cam/{n}/image", cam_cb(n), qos_profile_sensor_data)
    def scan_cb(m):
        t = stamp(m)
        latest["scans"] = [(ts, sm) for ts, sm in latest["scans"] if ts > t - a.scan_buffer] + [(t, m)]

    node.create_subscription(PointCloud2, "/sensors/lidar/points", scan_cb, qos_profile_sensor_data)

    def lookup(target, source, t):
        try:
            return tf_matrix(tfb.lookup_transform(target, source, Time(seconds=t)))
        except Exception:  # noqa: BLE001  (not yet available / extrapolation: skip this pairing)
            return None

    stats = {"n": 0, "carved": 0, "t0": time.time(), "no_scan": 0, "old_images": 0, "waiting": 0, "partial": 0,
             "no_tf": 0, "last_skip_log": time.time()}

    def skipped(reason, detail=""):
        stats[reason] += 1
        if time.time() - stats["last_skip_log"] > 10.0:
            stats["last_skip_log"] = time.time()
            log.warn(f"skipping scans: no new scan {stats['no_scan']}, images older than --max-dt "
                     f"{stats['old_images']}, waiting for late faces {stats['waiting']}, painted with a partial face "
                     f"set {stats['partial']}, no motion-compensation TF yet {stats['no_tf']} {detail}")

    def step():
        todo = [(ts, sm) for ts, sm in latest["scans"] if ts > latest["done"]]
        if not todo:
            skipped("no_scan")
            return
        if len(images) < len(cams):                 # start only once every face sent a frame (EXP_COLOR_013: 2/10)
            skipped("waiting")
            return

        def nearest(n, t):
            return min(images[n], key=lambda e: abs(e[0] - t))

        if images:
            # The scan whose worst camera is closest in time; each camera then uses its own closest image (the
            # cameras' images arrive separately, so one may already hold the next frame: pilot 3 lost a side).
            ts, m = min(todo, key=lambda c: max(abs(nearest(n, c[0])[0] - c[0]) for n in images))
        else:
            ts, m = todo[-1]
        # A camera face whose frame for this time has not arrived yet (its newest frame is older than the scan and
        # outside --max-dt): wait for the next step instead of painting with a partial face set (EXP_COLOR_012 B:
        # 8/10 or only the upward faces were used). A scan about to leave the buffer is painted with what there is.
        leaving = ts <= latest["scans"][-1][0] - a.scan_buffer + 1.0
        late = [n for n in cams if n in images and abs(nearest(n, ts)[0] - ts) > a.max_dt and images[n][-1][0] < ts]
        if late and not leaving:
            skipped("waiting")
            return
        # Motion compensation needs odom -> base_link at the scan and at every image time. A face is never painted
        # uncompensated (EXP_COLOR_017 live: while turning, a pairing 0.5 s apart is ~14 deg off and painted half a
        # tree crown with sky): wait for the TF, or leave the face out once the scan is about to leave the buffer.
        T_ob_scan = lookup("odom", "base_link", ts)
        if T_ob_scan is None:
            if leaving:
                latest["done"] = ts
            skipped("no_tf", f"(no odom -> base_link at scan {ts:.2f})")
            return
        sc, si, no_tf = {}, {}, []
        for n, cam in cams.items():
            if n not in images:
                continue
            ti, im = nearest(n, ts)
            if abs(ti - ts) > a.max_dt:
                continue
            T_ob_img = lookup("odom", "base_link", ti)
            if T_ob_img is None:
                no_tf.append(n)
                continue
            sc[n], si[n] = cam.with_extrinsic(drive.compensated(cam.T_lidar_cam, T_bl, T_ob_scan, T_ob_img)), im
        if no_tf and not leaving:
            skipped("no_tf", f"(no odom -> base_link at the image time of {no_tf})")
            return
        scan = cloud_xyz(m)
        flat = scan.reshape(-1, 3)
        fin = np.isfinite(flat).all(1)
        pb = np.where(fin[:, None], flat, 0.0) @ T_bl[:3, :3].T + T_bl[:3, 3]
        self_hit = (pb[:, 0] > foot[0]) & (pb[:, 0] < foot[1]) & (np.abs(pb[:, 1]) < foot[2]) & (pb[:, 2] > -0.05)
        pts = flat[fin & ~self_hit]
        if not sc:
            ages = {n: round(ts - nearest(n, ts)[0], 2) for n in cams if n in images}
            skipped("old_images", f"(image age at scan time per camera: {ages})")
            return
        latest["done"] = ts
        if len(sc) < len(cams):
            stats["partial"] += 1
            log.warn(f"scan {ts:.1f} painted with {len(sc)}/{len(cams)} faces; missing (image age s) "
                     f"{ {n: round(ts - nearest(n, ts)[0], 2) for n in cams if n not in sc and n in images} }")
        t0 = time.time()
        if a.mode == "surface" and a.dense > 0 and m.height > 1:
            S = scan.copy()
            S.reshape(-1, 3)[~(fin & ~self_hit)] = np.nan
            cp, cc, rng = dense.surface_points(S, sc, si, step=a.dense, masks={n: masks[n] for n in sc},
                                               spacing=a.spacing, max_range=a.map_max_range,
                                               max_range_level=a.map_max_range_level, erode=a.erode, **tri_kw)
            share = f"{len(cp)} surface points from {len(pts)} LiDAR points"
        elif a.dense > 0 and m.height > 1:
            S = scan.copy()
            S.reshape(-1, 3)[~(fin & ~self_hit)] = np.nan
            cp, cc, _ = dense.dense_points_grid(S, sc, si, step=a.dense, masks={n: masks[n] for n in sc}, **tri_kw)
            share = f"{len(cp)} dense points from {len(pts)} LiDAR points"
        else:
            rgb, src, _, _ = colorize(pts, sc, si, margin=a.margin, masks={n: masks[n] for n in sc})
            painted = src >= 0
            cp, cc = pts[painted], rgb[painted]
            share = f"painted {100 * painted.mean():.0f}% of {len(pts)} points"
        pub_scan.publish(xyzrgb_cloud(m.header, cp, cc))
        T_ml = lookup(a.map_frame, m.header.frame_id, ts)
        stats["n"] += 1
        rng = np.linalg.norm(cp, axis=1)
        near = rng <= a.map_max_range
        if T_ml is not None and a.carve_radius > 0:
            stats["carved"] += vmap.carve(scan, T_ml, carve.scan_layout(scan), a.carve_radius, a.carve_min_free,
                                          a.carve_abs, a.carve_rel, a.carve_below)
        if T_ml is not None and near.any():
            vmap.add(cp[near] @ T_ml[:3, :3].T + T_ml[:3, 3], cc[near], T_ml[:3, 3],
                     dense.view_weight(rng[near], a.w_near, a.w_full, a.w_far))
            if stats["n"] % max(a.map_every, 1) == 0:
                c, col = vmap.arrays()
                h = type(m.header)()
                h.stamp, h.frame_id = m.header.stamp, a.map_frame
                pub_map.publish(xyzrgb_cloud(h, c, col))
        if stats["n"] % 10 == 1:
            log.info(f"scan {ts:.1f}: {len(sc)}/{len(cams)} cameras, {share}, map {len(vmap)} voxels "
                     f"({stats['carved']} carved), {time.time() - t0:.2f} s")

    node.create_timer(1.0 / a.hz, step)
    log.info(f"R17 live colorization: {len(cams)} cameras ({rig.get('layout')}), simulation display only")
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        tf_listener.executor.shutdown()


if __name__ == "__main__":
    main()
