"""Unit tests for detection localization from LiDAR points (no ROS, no data files)."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rover_perception.colorize import intrinsics_from_camera_info, quaternion_matrix  # noqa: E402
from rover_perception.localize import localize  # noqa: E402

W, H, F = 640, 480, 320.0
INTRINSICS = intrinsics_from_camera_info(W, H, [F, 0, W / 2, 0, F, H / 2, 0, 0, 1], [0.0] * 5, "plumb_bob")
IDENTITY = np.eye(4)


def plane(z, x_range, y_range, step=0.05):
    xs, ys = np.meshgrid(np.arange(*x_range, step), np.arange(*y_range, step))
    return np.column_stack([xs.ravel(), ys.ravel(), np.full(xs.size, z)])


def box_of(points):
    u = F * points[:, 0] / points[:, 2] + W / 2
    v = F * points[:, 1] / points[:, 2] + H / 2
    return (u.min(), v.min(), u.max(), v.max())


def test_object_in_front_of_background_is_placed_on_its_surface():
    obj = plane(5.0, (-0.3, 0.3), (-0.8, 0.8))
    background = plane(15.0, (-6, 6), (-4, 4), step=0.2)
    box = box_of(obj)
    out = localize(np.vstack([obj, background]), [box], IDENTITY, IDENTITY, INTRINSICS)[0]
    assert out.points >= 5
    assert abs(out.position[2] - 5.0) < 0.05          # background at 15 m ignored
    assert abs(out.range_m - np.hypot(out.position[0], out.position[1])) < 1e-9  # camera at origin


def test_box_without_points_is_unsupported():
    out = localize(plane(5.0, (-0.3, 0.3), (-0.8, 0.8)), [(10, 10, 30, 30)], IDENTITY, IDENTITY, INTRINSICS)[0]
    assert out.position is None and out.range_m is None


def test_target_frame_transform_and_camera_origin():
    obj = plane(4.0, (-0.2, 0.2), (-0.5, 0.5))
    lidar_to_target = quaternion_matrix([2.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0])  # target = lidar shifted 2 m in x
    out = localize(obj, [box_of(obj)], IDENTITY, lidar_to_target, INTRINSICS)[0]
    assert abs(out.position[0] - 2.0) < 0.05 and abs(out.position[2] - 4.0) < 0.05
    # camera origin is at target (2, 0, 0); horizontal range uses target x/y only
    assert abs(out.range_m - np.hypot(out.position[0] - 2.0, out.position[1])) < 1e-9
