#!/usr/bin/env python3
"""Live R17 hemisphere colorization for the simulation demo (simulation only, display only).

Every LiDAR scan (/sensors/lidar/points) is painted with the newest image of each rig camera
(/sim/r17/cam/<name>/image, sim.launch.py camera_rig:=RIG.yaml). The camera is moved to the scan time with the
odom->base_link transform (motion compensation), the rover's own body is masked (vehicle URDF), and the nearest
visible point wins per pixel (rover_colorization.colorize). Published, both simulation-only display topics:
  /sim/r17/colorized_scan  PointCloud2 xyz+rgb, the painted points of the newest scan, in the LiDAR frame
  /sim/r17/colorized_map   PointCloud2 xyz+rgb, painted voxels accumulated in the map frame
Colours are appearance only: never a traversability or ground-safety statement. Nothing commands the vehicle.
Usage: r17_live_colorize.py RIG.yaml ROBOT.urdf [--voxel 0.1] [--max-dt 0.4] [--hz 1.0] [--map-frame map]
"""

import argparse
import os
import sys
import time

import numpy as np
import rclpy
import rclpy.executors
import yaml
from rclpy.duration import Duration
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import Image, PointCloud2, PointField
from tf2_ros import Buffer, TransformListener

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))

from rover_colorization import bodymask, drive, rig as rigmod  # noqa: E402
from rover_colorization.camera import rpy_matrix  # noqa: E402
from rover_colorization.colorize import colorize  # noqa: E402


def cloud_xyz(m):
    off = {f.name: f.offset for f in m.fields}
    dt = np.dtype({"names": ["x", "y", "z"], "formats": ["<f4"] * 3,
                   "offsets": [off["x"], off["y"], off["z"]], "itemsize": m.point_step})
    rows = np.frombuffer(bytes(m.data), dtype=np.uint8).reshape(m.height, m.row_step)[:, :m.width * m.point_step]
    a = np.frombuffer(rows.tobytes(), dtype=dt)
    return np.stack([a["x"], a["y"], a["z"]], -1).astype(np.float64)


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
    m.data = buf.tobytes()
    return m


class VoxelMap:
    """Running mean colour per voxel (painted points only); the newest scans weigh like the older ones."""

    def __init__(self, voxel, cap):
        self.voxel, self.cap = voxel, cap
        self.sum, self.cnt = {}, {}

    def add(self, pts, rgb):
        keys = np.floor(pts / self.voxel).astype(np.int64)
        uk, inv = np.unique(keys, axis=0, return_inverse=True)
        inv = inv.ravel()
        cnt = np.bincount(inv, minlength=len(uk))
        sums = np.stack([np.bincount(inv, weights=rgb[:, c].astype(float), minlength=len(uk)) for c in range(3)], 1)
        for k, s, c in zip(map(tuple, uk), sums, cnt):
            if k in self.sum:
                self.sum[k] += s
                self.cnt[k] += c
            elif len(self.sum) < self.cap:
                self.sum[k], self.cnt[k] = s.copy(), int(c)

    def arrays(self):
        if not self.sum:
            return np.zeros((0, 3)), np.zeros((0, 3), np.uint8)
        k = np.array(list(self.sum.keys()), float)
        s = np.array(list(self.sum.values()))
        c = np.array(list(self.cnt.values()), float)
        return (k + 0.5) * self.voxel, np.clip(s / c[:, None], 0, 255).astype(np.uint8)


def main():
    import cv2  # noqa: F401  (colorize's depth buffer needs OpenCV)
    ap = argparse.ArgumentParser()
    ap.add_argument("rig")
    ap.add_argument("urdf")
    ap.add_argument("--voxel", type=float, default=0.1)
    ap.add_argument("--max-dt", type=float, default=0.4)
    ap.add_argument("--hz", type=float, default=1.0)
    ap.add_argument("--map-frame", default="map")
    ap.add_argument("--map-cap", type=int, default=600000)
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

    rclpy.init()
    node = rclpy.create_node("r17_live_colorize", parameter_overrides=[Parameter("use_sim_time", value=True)])
    log = node.get_logger()
    tfb = Buffer(cache_time=Duration(seconds=30.0))
    TransformListener(tfb, node)
    latest = {"scan": None}
    images = {}
    pub_scan = node.create_publisher(PointCloud2, "/sim/r17/colorized_scan", 2)
    pub_map = node.create_publisher(PointCloud2, "/sim/r17/colorized_map", 1)
    vmap = VoxelMap(a.voxel, a.map_cap)

    def cam_cb(name):
        def cb(m):
            im = np.frombuffer(m.data, np.uint8).reshape(m.height, m.width, -1)[:, :, :3]
            if m.encoding.lower().startswith("bgr"):
                im = im[:, :, ::-1]
            images[name] = (stamp(m), np.ascontiguousarray(im))
        return cb

    for n in cams:
        node.create_subscription(Image, f"/sim/r17/cam/{n}/image", cam_cb(n), qos_profile_sensor_data)
    node.create_subscription(PointCloud2, "/sensors/lidar/points", lambda m: latest.__setitem__("scan", m),
                             qos_profile_sensor_data)

    def lookup(target, source, t):
        try:
            return tf_matrix(tfb.lookup_transform(target, source, Time(seconds=t)))
        except Exception:  # noqa: BLE001  (not yet available / extrapolation: skip this pairing)
            return None

    stats = {"n": 0, "t0": time.time()}

    def step():
        m = latest["scan"]
        if m is None:
            return
        latest["scan"] = None
        ts = stamp(m)
        pts = cloud_xyz(m).reshape(-1, 3)
        pts = pts[np.isfinite(pts).all(1)]
        pb = pts @ T_bl[:3, :3].T + T_bl[:3, 3]
        self_hit = (pb[:, 0] > foot[0]) & (pb[:, 0] < foot[1]) & (np.abs(pb[:, 1]) < foot[2]) & (pb[:, 2] > -0.05)
        pts = pts[~self_hit]
        T_ob_scan = lookup("odom", "base_link", ts)
        sc, si = {}, {}
        for n, cam in cams.items():
            if n not in images:
                continue
            ti, im = images[n]
            if abs(ti - ts) > a.max_dt:
                continue
            T_ob_img = lookup("odom", "base_link", ti) if T_ob_scan is not None else None
            T = drive.compensated(cam.T_lidar_cam, T_bl, T_ob_scan, T_ob_img) if T_ob_img is not None \
                else cam.T_lidar_cam
            sc[n], si[n] = cam.with_extrinsic(T), im
        if not sc:
            return
        rgb, src, _, _ = colorize(pts, sc, si, masks={n: masks[n] for n in sc})
        painted = src >= 0
        pub_scan.publish(xyzrgb_cloud(m.header, pts[painted], rgb[painted]))
        T_ml = lookup(a.map_frame, m.header.frame_id, ts)
        if T_ml is not None and painted.any():
            vmap.add(pts[painted] @ T_ml[:3, :3].T + T_ml[:3, 3], rgb[painted])
            c, col = vmap.arrays()
            h = type(m.header)()
            h.stamp, h.frame_id = m.header.stamp, a.map_frame
            pub_map.publish(xyzrgb_cloud(h, c, col))
        stats["n"] += 1
        if stats["n"] % 10 == 1:
            log.info(f"scan {ts:.1f}: {len(sc)}/{len(cams)} cameras, painted {100 * painted.mean():.0f}% of "
                     f"{len(pts)} points, map {len(vmap.sum)} voxels")

    node.create_timer(1.0 / a.hz, step)
    log.info(f"R17 live colorization: {len(cams)} cameras ({rig.get('layout')}), simulation display only")
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass


if __name__ == "__main__":
    main()
