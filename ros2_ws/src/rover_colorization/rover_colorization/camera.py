"""Camera models and rig files for hemisphere LiDAR colorization (R17).

Frames: every camera pose is given in the LiDAR frame (the colorizer's reference) as a 4x4 transform from the
camera OPTICAL frame (+z along the axis, +x image right, +y image down) to the LiDAR frame. Rig files describe
the camera links in base_link (x forward, y left, z up) with yaw/elevation like the R17 layout file; load_rig()
turns them into optical-frame extrinsics relative to the LiDAR. Simulation placeholders, not a product choice.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import yaml


def rpy_matrix(roll: float, pitch: float, yaw: float) -> np.ndarray:
    cr, sr, cp, sp, cy, sy = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def transform(R: np.ndarray, t) -> np.ndarray:
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = np.asarray(t, float)
    return T


# Camera link (x forward, y left, z up) -> optical frame (z forward, x right, y down).
LINK_FROM_OPTICAL = np.array([[0.0, 0.0, 1.0], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]])


def link_rotation(yaw_deg: float, elev_deg: float, roll_deg: float = 0.0) -> np.ndarray:
    """Rotation of a camera link whose axis has the given yaw (+left) and elevation (+up); roll turns the image
    about the optical axis (90: the long image side vertical)."""
    return rpy_matrix(math.radians(roll_deg), -math.radians(elev_deg), math.radians(yaw_deg))


@dataclass
class Camera:
    name: str
    model: str                      # "pinhole" or "equidistant" (fisheye: Kannala-Brandt, k = 0 is equidistant)
    width: int
    height: int
    fx: float
    fy: float
    cx: float
    cy: float
    T_lidar_cam: np.ndarray = field(repr=False)   # optical frame -> LiDAR frame
    max_theta: float = math.pi      # equidistant: largest angle off the axis that is imaged
    # Fisheye distortion, Kannala-Brandt / OpenCV cv2.fisheye: theta_d = theta (1 + k1 t^2 + k2 t^4 + k3 t^6 + k4 t^8),
    # r_px = f theta_d. All zero: the ideal equidistant lens of the layout file; a calibration file sets them.
    k: tuple = (0.0, 0.0, 0.0, 0.0)

    @staticmethod
    def from_fov(name, model, width, height, hfov_deg, T_lidar_cam, vfov_deg=None):
        h = math.radians(hfov_deg)
        if model == "pinhole":
            fx = (width / 2) / math.tan(h / 2)
            fy = fx if vfov_deg is None else (height / 2) / math.tan(math.radians(vfov_deg) / 2)
            return Camera(name, model, width, height, fx, fy, width / 2, height / 2, T_lidar_cam)
        f = (width / 2) / (h / 2)
        fy = f if vfov_deg is None else (height / 2) / (math.radians(vfov_deg) / 2)
        return Camera(name, model, width, height, f, fy, width / 2, height / 2, T_lidar_cam,
                      max_theta=min(math.pi, h / 2 + 1e-9) if vfov_deg is None else max(h, math.radians(vfov_deg)) / 2)

    def distort(self, theta: np.ndarray) -> np.ndarray:
        t2 = theta * theta
        k1, k2, k3, k4 = self.k
        return theta * (1.0 + t2 * (k1 + t2 * (k2 + t2 * (k3 + t2 * k4))))

    def undistort(self, theta_d: np.ndarray) -> np.ndarray:
        """theta for theta_d (Newton; exact for k = 0)."""
        if not any(self.k):
            return theta_d
        k1, k2, k3, k4 = self.k
        th = np.array(theta_d, float)
        for _ in range(20):
            t2 = th * th
            f = th * (1.0 + t2 * (k1 + t2 * (k2 + t2 * (k3 + t2 * k4)))) - theta_d
            df = 1.0 + t2 * (3 * k1 + t2 * (5 * k2 + t2 * (7 * k3 + t2 * 9 * k4)))
            th = th - f / np.where(np.abs(df) > 1e-9, df, 1e-9)
        return th

    def pixel_theta(self, uv: np.ndarray) -> np.ndarray:
        """Angle off the optical axis for fisheye pixel coordinates (N, 2)."""
        return self.undistort(np.hypot((uv[:, 0] - self.cx) / self.fx, (uv[:, 1] - self.cy) / self.fy))

    def to_camera(self, pts_lidar: np.ndarray) -> np.ndarray:
        T = np.linalg.inv(self.T_lidar_cam)
        return pts_lidar @ T[:3, :3].T + T[:3, 3]

    def project(self, pts_lidar: np.ndarray, margin: float = 0.0):
        """Return (uv (N, 2), depth along the ray (N,), inside mask) for points in the LiDAR frame."""
        p = self.to_camera(pts_lidar)
        rng = np.linalg.norm(p, axis=1)
        if self.model == "pinhole":
            z = p[:, 2]
            ok = z > 1e-6
            zs = np.where(ok, z, 1.0)
            u = self.fx * p[:, 0] / zs + self.cx
            v = self.fy * p[:, 1] / zs + self.cy
        else:
            theta = np.arccos(np.clip(p[:, 2] / np.maximum(rng, 1e-12), -1.0, 1.0))
            phi = np.arctan2(p[:, 1], p[:, 0])
            ok = (theta <= self.max_theta) & (rng > 1e-6)
            td = self.distort(theta)
            u = self.fx * td * np.cos(phi) + self.cx
            v = self.fy * td * np.sin(phi) + self.cy
        mx, my = margin * self.width, margin * self.height
        inside = ok & (u >= mx) & (u <= self.width - 1 - mx) & (v >= my) & (v <= self.height - 1 - my)
        return np.stack([u, v], axis=1), rng, inside

    def rays(self, uv: np.ndarray) -> np.ndarray:
        """Unit rays in the optical frame for pixel coordinates (N, 2)."""
        x = (uv[:, 0] - self.cx) / self.fx
        y = (uv[:, 1] - self.cy) / self.fy
        if self.model == "pinhole":
            d = np.stack([x, y, np.ones_like(x)], axis=1)
        else:
            theta = self.undistort(np.hypot(x, y))
            phi = np.arctan2(y, x)
            d = np.stack([np.sin(theta) * np.cos(phi), np.sin(theta) * np.sin(phi), np.cos(theta)], axis=1)
        return d / np.linalg.norm(d, axis=1, keepdims=True)

    def center_weight(self, uv: np.ndarray) -> np.ndarray:
        """1 on the optical axis, 0 at the image corner: prefers points imaged near the centre."""
        r = np.hypot((uv[:, 0] - self.cx) / (self.width / 2), (uv[:, 1] - self.cy) / (self.height / 2))
        return np.clip(1.0 - r / math.sqrt(2.0), 0.0, 1.0)

    def with_extrinsic(self, T_lidar_cam: np.ndarray) -> "Camera":
        return Camera(self.name, self.model, self.width, self.height, self.fx, self.fy, self.cx, self.cy,
                      np.array(T_lidar_cam, float), self.max_theta, tuple(self.k))

    def to_dict(self) -> dict:
        return {"model": self.model, "width": self.width, "height": self.height,
                "fx": float(self.fx), "fy": float(self.fy), "cx": float(self.cx), "cy": float(self.cy),
                "max_theta_rad": float(self.max_theta), "kb_k": [float(v) for v in self.k],
                "T_lidar_cam": [[float(v) for v in row] for row in self.T_lidar_cam]}

    @staticmethod
    def from_dict(name: str, d: dict) -> "Camera":
        return Camera(name, d["model"], int(d["width"]), int(d["height"]), float(d["fx"]), float(d["fy"]),
                      float(d["cx"]), float(d["cy"]), np.array(d["T_lidar_cam"], float),
                      float(d.get("max_theta_rad", math.pi)), tuple(float(v) for v in d.get("kb_k", (0, 0, 0, 0))))


def lidar_pose_in_base(lidar_xyz, lidar_rpy) -> np.ndarray:
    return transform(rpy_matrix(*lidar_rpy), lidar_xyz)


def camera_extrinsic(cam_xyz, yaw_deg, elev_deg, T_base_lidar: np.ndarray, roll_deg: float = 0.0) -> np.ndarray:
    """Optical frame -> LiDAR frame for a camera link at cam_xyz (base_link) with the given yaw/elevation/roll."""
    T_base_cam_opt = transform(link_rotation(yaw_deg, elev_deg, roll_deg) @ LINK_FROM_OPTICAL, cam_xyz)
    return np.linalg.inv(T_base_lidar) @ T_base_cam_opt


def save_calibration(path: str, cameras: dict, meta: dict | None = None) -> None:
    doc = {"schema": "ika_hemisphere_calibration_v0", "status": "simulation_only",
           "meta": meta or {}, "cameras": {n: c.to_dict() for n, c in cameras.items()}}
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(doc, f, sort_keys=False)


def load_calibration(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        doc = yaml.safe_load(f)
    return {n: Camera.from_dict(n, d) for n, d in doc["cameras"].items()}
