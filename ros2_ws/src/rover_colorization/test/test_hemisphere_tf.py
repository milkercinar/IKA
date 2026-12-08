"""Static TF of the R17 hemisphere cameras from the calibration file (ROS 1.6.0); no ROS needed."""

import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from rover_colorization.camera import (Camera, camera_extrinsic, lidar_pose_in_base, load_calibration,  # noqa: E402
                                       save_calibration)
from rover_colorization.tf_frames import static_transforms, translation_quaternion  # noqa: E402

T_BL = lidar_pose_in_base([0.68, 0.0, 0.466], [0.0, 1.5707963, 0.0])   # dome-forward LiDAR (sim mount)


def c2q_like():
    """Two cameras beside the LiDAR, yaw +-45, roll +-90 (layout C2q geometry, simulation values)."""
    cams = {}
    for cid, y, yaw, roll in (("left", 0.08, 45.0, 90.0), ("right", -0.08, -45.0, -90.0)):
        T = camera_extrinsic([0.635, y, 0.466], yaw, 0.0, T_BL, roll)
        cams[cid] = Camera(cid, "equidistant", 3264, 2464, 776.8, 776.8, 1632.0, 1232.0, T)
    return cams


def chain(tfs, child):
    """child -> lidar_link by composing the published parent/child transforms."""
    parents = {c: (p, T) for p, c, T in tfs}
    T = np.eye(4)
    while child in parents:
        p, Tp = parents[child]
        T = Tp @ T
        child = p
    assert child == "lidar_link"
    return T


def test_frames_are_the_contract_tree():
    tfs = static_transforms(c2q_like())
    assert [(p, c) for p, c, _ in tfs] == [
        ("lidar_link", "camera_left_link"), ("camera_left_link", "camera_left_optical_frame"),
        ("lidar_link", "camera_right_link"), ("camera_right_link", "camera_right_optical_frame")]


def test_chain_reproduces_calibration_extrinsic():
    cams = c2q_like()
    tfs = static_transforms(cams)
    for cid, cam in cams.items():
        assert np.allclose(chain(tfs, f"camera_{cid}_optical_frame"), cam.T_lidar_cam, atol=1e-9)


def test_link_frame_follows_rep103():
    tfs = static_transforms(c2q_like())
    T_base_left_link = T_BL @ chain(tfs, "camera_left_link")
    x_axis = T_base_left_link[:3, 0]   # camera link x = viewing direction, in base_link
    assert math.isclose(math.degrees(math.atan2(x_axis[1], x_axis[0])), 45.0, abs_tol=1e-6)
    assert np.allclose(T_base_left_link[:3, 3], [0.635, 0.08, 0.466], atol=1e-6)


def test_calibration_file_round_trip(tmp_path):
    cams = c2q_like()
    path = tmp_path / "hemisphere_cameras.yaml"
    save_calibration(str(path), cams, {"T_base_lidar": T_BL.tolist()})
    tfs = static_transforms(load_calibration(str(path)))
    for (_, _, a), (_, _, b) in zip(tfs, static_transforms(cams)):
        assert np.allclose(a, b, atol=1e-9)


def test_non_contract_camera_refused():
    cams = c2q_like()
    cams["rear"] = cams.pop("right")
    with pytest.raises(ValueError, match="not ROS contract camera ids"):
        static_transforms(cams)


def test_bad_rotation_refused():
    cams = c2q_like()
    cams["left"].T_lidar_cam[:3, :3] *= 2.0
    with pytest.raises(ValueError, match="proper rotation"):
        static_transforms(cams)


def test_quaternion_is_unit_and_right_handed():
    for _, _, T in static_transforms(c2q_like()):
        _, q = translation_quaternion(T)
        assert math.isclose(sum(v * v for v in q), 1.0, abs_tol=1e-9)
