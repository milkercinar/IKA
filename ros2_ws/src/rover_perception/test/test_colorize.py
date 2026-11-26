"""Unit tests for the RGB-LiDAR colorization math (no ROS, no data files)."""

from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rover_perception.colorize import (  # noqa: E402
    colorize, intrinsics_from_camera_info, quaternion_matrix, xyz_from_cloud, xyzrgb_bytes)

W, H, F = 640, 480, 320.0
INTRINSICS = intrinsics_from_camera_info(W, H, [F, 0, W / 2, 0, F, H / 2, 0, 0, 1], [0.0] * 5, "plumb_bob")
IMAGE = np.zeros((H, W, 3), dtype=np.uint8)
IMAGE[:, : W // 2] = (0, 0, 255)   # BGR red on the left
IMAGE[:, W // 2:] = (255, 0, 0)    # BGR blue on the right
RED, BLUE = 0xFF0000, 0x0000FF
IDENTITY = np.eye(4)


def test_points_get_the_colour_of_their_pixel():
    points = np.array([[-1.0, 0.0, 5.0], [1.0, 0.0, 5.0]])  # left / right of the optical axis
    out = colorize(points, IDENTITY, IDENTITY, IMAGE, INTRINSICS)
    assert out.rgb.tolist() == [RED, BLUE]
    assert np.allclose(out.points_map, points)


def test_behind_camera_and_outside_image_are_dropped():
    points = np.array([[0.0, 0.0, -2.0], [50.0, 0.0, 2.0], [0.0, 0.0, 0.05], [0.5, 0.0, 3.0]])
    out = colorize(points, IDENTITY, IDENTITY, IMAGE, INTRINSICS, min_depth=0.1)
    assert (out.in_front, out.in_image, out.visible) == (2, 1, 1)
    assert np.allclose(out.points_map, [[0.5, 0.0, 3.0]])


def test_occluded_point_is_not_coloured():
    near, far = [1.0, 0.2, 2.0], [5.0, 1.0, 10.0]  # same pixel direction, 8 m apart
    out = colorize(np.array([near, far]), IDENTITY, IDENTITY, IMAGE, INTRINSICS, tolerance_m=0.2)
    assert np.allclose(out.points_map, [near])


def test_map_transform_applied_to_output_only():
    lidar_to_map = quaternion_matrix([10.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0])
    out = colorize(np.array([[1.0, 0.0, 5.0]]), IDENTITY, lidar_to_map, IMAGE, INTRINSICS)
    assert np.allclose(out.points_map, [[11.0, 0.0, 5.0]]) and out.rgb.tolist() == [BLUE]


def test_quaternion_matrix_rotates():
    yaw90 = quaternion_matrix([0, 0, 0], [0.0, 0.0, np.sin(np.pi / 4), np.cos(np.pi / 4)])
    assert np.allclose(yaw90[:3, :3] @ [1, 0, 0], [0, 1, 0])


@pytest.mark.parametrize("args", [
    (0, H, [F, 0, 0, 0, F, 0, 0, 0, 1], [], ""),
    (W, H, [0, 0, 0, 0, 0, 0, 0, 0, 0], [], "plumb_bob"),
    (W, H, [F, 0, 0, 0, F, 0, 0, 0, 1], [0.1], "equidistant"),
])
def test_unusable_camera_info_is_rejected(args):
    with pytest.raises(ValueError):
        intrinsics_from_camera_info(*args)


def test_image_size_mismatch_is_rejected():
    with pytest.raises(ValueError):
        colorize(np.zeros((1, 3)), IDENTITY, IDENTITY, IMAGE[:10], INTRINSICS)


def test_pointcloud_roundtrip_and_nan_filter():
    fields = [SimpleNamespace(name=n, offset=4 * i, datatype=7) for i, n in enumerate("xyz")]
    xyz = np.array([[1, 2, 3, 0], [np.nan, 0, 0, 0], [4, 5, 6, 0]], dtype="<f4")  # 16-byte points, 4th unused
    out = xyz_from_cloud(fields, xyz.tobytes(), 16, 3, False)
    assert np.allclose(out, [[1, 2, 3], [4, 5, 6]])
    packed = np.frombuffer(xyzrgb_bytes(out, np.array([RED, BLUE], dtype=np.uint32)), dtype="<u4").reshape(2, 4)
    assert packed[:, 3].tolist() == [RED, BLUE]
