"""base_footprint (ROS 1.5.0): base_link's ground point with roll/pitch removed (ADR 2026-12-01)."""
import importlib.util
import math
import sys
import types
from pathlib import Path

import numpy as np

# The ROS imports are not needed for the pure transform; stub them so the test runs without a graph.
for name in ["geometry_msgs", "geometry_msgs.msg", "nav_msgs", "nav_msgs.msg", "rclpy", "rclpy.executors",
             "rclpy.node", "tf2_ros"]:
    sys.modules.setdefault(name, types.ModuleType(name))
sys.modules["geometry_msgs.msg"].TransformStamped = object
sys.modules["nav_msgs.msg"].Odometry = object
sys.modules["rclpy.executors"].ExternalShutdownException = Exception
sys.modules["rclpy.node"].Node = object
sys.modules["tf2_ros"].TransformBroadcaster = object
SPEC = importlib.util.spec_from_file_location(
    "base_footprint_publisher", Path(__file__).resolve().parents[1] / "scripts" / "base_footprint_publisher.py")
bf = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bf)


def rot(roll, pitch, yaw):
    cr, sr, cp, sp, cy, sy = map(lambda f: f, (math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch),
                                               math.cos(yaw), math.sin(yaw)))
    rx = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])
    ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
    rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    return rz @ ry @ rx


def quat_matrix(x, y, z, w):
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def test_base_footprint_is_level_on_the_ground_under_base_link():
    for roll, pitch, yaw in ((0.0, 0.0, 0.3), (0.05, -0.2, 1.0), (-0.17, 0.28, -2.5)):
        base = rot(roll, pitch, yaw)
        t, q = bf.level_transform(roll, pitch, 0.12)
        footprint = base @ quat_matrix(*q)                      # base_footprint orientation in odom
        assert np.allclose(footprint, rot(0.0, 0.0, yaw), atol=1e-9)   # yaw only: level
        assert np.allclose(base @ np.array(t), [0.0, 0.0, -0.12], atol=1e-9)  # 0.12 m straight down


def test_horizontal_distance_is_exact_in_base_footprint():
    """EXP_ROBUST_002: 3.36 m up, ~2.5 deg tilt; base_link shortened the 0.35 m to the goal."""
    roll, pitch, yaw = math.radians(2.0), math.radians(-1.5), math.radians(54.0)
    base_pos = np.array([19.74, 1.76, 3.36])
    goal = np.array([20.0, 2.0, 0.0])
    base = rot(roll, pitch, yaw)
    in_base = base.T @ (goal - base_pos)
    t, q = bf.level_transform(roll, pitch, 0.12)
    in_footprint = quat_matrix(*q).T @ (in_base - np.array(t))
    true = math.hypot(*(goal - base_pos)[:2])
    assert abs(math.hypot(*in_footprint[:2]) - true) < 1e-9
    assert abs(math.hypot(*in_base[:2]) - true) > 0.03             # tilted base_link: 3.5 cm off here


def test_roll_pitch_of_a_quaternion():
    r, p = bf.roll_pitch(*np.array([math.sin(0.1), 0.0, 0.0, math.cos(0.1)]))
    assert abs(r - 0.2) < 1e-9 and abs(p) < 1e-9
