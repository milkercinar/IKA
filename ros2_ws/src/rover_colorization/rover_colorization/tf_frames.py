"""Static TF of the R17 hemisphere cameras from the calibration file (ROS 1.6.0, ADR 2026-12-06).

Contract frames: lidar_link -> camera_<id>_link -> camera_<id>_optical_frame for <id> in left/right only.
The calibration file (ika_hemisphere_calibration_v0) stores T_lidar_cam = optical frame -> LiDAR frame; the
link frame follows REP-103 (x forward, y left, z up) and the optical frame the ROS optical convention.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation

from .camera import LINK_FROM_OPTICAL, transform

CONTRACT_CAMERA_IDS = ("left", "right")
PARENT_FRAME = "lidar_link"
T_LINK_OPTICAL = transform(LINK_FROM_OPTICAL, [0.0, 0.0, 0.0])   # optical frame -> camera link


def static_transforms(cameras: dict, parent: str = PARENT_FRAME) -> list:
    """[(parent, child, 4x4 child->parent)] for every contract camera in the calibration.

    Any other camera name is refused: a further camera id needs an ADR, not a calibration file."""
    unknown = sorted(set(cameras) - set(CONTRACT_CAMERA_IDS))
    if unknown:
        raise ValueError(f"calibration cameras {unknown} are not ROS contract camera ids {list(CONTRACT_CAMERA_IDS)}")
    out = []
    for cid in CONTRACT_CAMERA_IDS:
        if cid not in cameras:
            continue
        T_lidar_opt = np.asarray(cameras[cid].T_lidar_cam, float)
        R = T_lidar_opt[:3, :3]
        if not (np.allclose(R @ R.T, np.eye(3), atol=1e-6) and np.isclose(np.linalg.det(R), 1.0, atol=1e-6)):
            raise ValueError(f"camera {cid}: T_lidar_cam rotation is not a proper rotation")
        link = f"camera_{cid}_link"
        out.append((parent, link, T_lidar_opt @ np.linalg.inv(T_LINK_OPTICAL)))
        out.append((link, f"camera_{cid}_optical_frame", T_LINK_OPTICAL.copy()))
    return out


def translation_quaternion(T: np.ndarray):
    """((x, y, z), (qx, qy, qz, qw)) of a 4x4 transform, as geometry_msgs/Transform wants them."""
    return tuple(float(v) for v in T[:3, 3]), tuple(float(v) for v in Rotation.from_matrix(T[:3, :3]).as_quat())
