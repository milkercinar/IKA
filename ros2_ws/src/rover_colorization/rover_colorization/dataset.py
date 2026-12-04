"""Calibration dataset on disk, the same for the simulation and the real tank.

  DIR/scan.npy          LiDAR points in the LiDAR frame: organized (rings, columns, 3) or (N, 3); nan = no return
  DIR/<camera>.png      one image per camera (taken while the rover stands still)
  DIR/calibration.yaml  ika_hemisphere_calibration_v0: intrinsics + T_lidar_cam per camera, meta.T_base_lidar
  DIR/<camera>_mask.png optional body mask (white = the camera sees the rover itself; bodymask.py)
The GUI and the colorizer read only this; a real-tank recorder writes the same files from its own topics
(names decided in the R17 ADR). Calibration is per platform and versioned (HEMISPHERE_RGB_COLORIZATION.md 3.3).
"""

from __future__ import annotations

import os

import numpy as np
import yaml

from .camera import load_calibration, save_calibration


class Dataset:
    def __init__(self, path: str):
        import cv2
        self.path = path
        self.scan = np.load(os.path.join(path, "scan.npy"))
        cal = os.path.join(path, "calibration.yaml")
        self.cameras = load_calibration(cal)
        doc = yaml.safe_load(open(cal, encoding="utf-8"))
        self.meta = doc.get("meta", {})
        self.T_base_lidar = np.array(self.meta.get("T_base_lidar", np.eye(4).tolist()), float)
        self.images, self.masks = {}, {}
        for n in self.cameras:
            p = os.path.join(path, f"{n}.png")
            if os.path.exists(p):
                self.images[n] = cv2.imread(p)[:, :, ::-1].copy()
            p = os.path.join(path, f"{n}_mask.png")
            if os.path.exists(p):
                self.masks[n] = cv2.imread(p, cv2.IMREAD_GRAYSCALE) > 127

    @property
    def points(self) -> np.ndarray:
        p = self.scan.reshape(-1, 3)
        return p[np.isfinite(p).all(1)]

    def organized(self) -> np.ndarray:
        return self.scan if self.scan.ndim == 3 else self.scan[None]

    def save_calibration(self, cameras: dict, path: str | None = None, note: str = "") -> str:
        meta = dict(self.meta)
        if note:
            meta["note"] = note
        out = path or os.path.join(self.path, "calibration.yaml")
        save_calibration(out, cameras, meta)
        return out


def write(path: str, scan: np.ndarray, images: dict, cameras: dict, T_base_lidar: np.ndarray, meta: dict,
          masks: dict | None = None) -> None:
    import cv2
    os.makedirs(path, exist_ok=True)
    np.save(os.path.join(path, "scan.npy"), scan.astype(np.float32))
    for n, im in images.items():
        cv2.imwrite(os.path.join(path, f"{n}.png"), im[:, :, ::-1])
    for n, m in (masks or {}).items():
        cv2.imwrite(os.path.join(path, f"{n}_mask.png"), m.astype(np.uint8) * 255)
    save_calibration(os.path.join(path, "calibration.yaml"), cameras,
                     {**meta, "T_base_lidar": [[float(v) for v in row] for row in T_base_lidar]})
