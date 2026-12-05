#!/usr/bin/env python3
"""Core 3D LiDAR-inertial mapping (MVP R6): GLIM + lio_map_bridge + map_projection.

GLIM always broadcasts its own map -> odom -> imu TF, so it runs with private
`glim_*` frame names and its TF remapped to `/glim_ros/tf`; `/glim_ros/*` is an
internal implementation namespace (ADR 2026-11-04). `lio_map_bridge` alone turns
the GLIM pose into the canonical `map -> odom` edge, `/localization/pose` and
`/mapping/points`; `map_projection` makes `/mapping/map` and
`/mapping/traversability`. The local EKF keeps `odom -> base_link`.

The run-time GLIM config is the package's `config/glim/` plus values derived at
launch: the LiDAR-IMU extrinsic and the ground-band crop box come from the
rover description's sensor mounts (single source), the LiDAR timing model from
`lidar_timing` (`frame` for Gazebo's instantaneous clouds, `per_point` for a
driver that stamps every point).
"""

import json
import math
from pathlib import Path
import shutil
import tempfile

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import EnvironmentVariable, LaunchConfiguration
from launch_ros.actions import Node
import numpy as np
import yaml


def transform(xyz, rpy):
    """4x4 homogeneous transform from URDF-style xyz and fixed-axis roll/pitch/yaw."""
    roll, pitch, yaw = rpy
    cr, sr, cp, sp, cy, sy = (math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw))
    out = np.eye(4)
    out[:3, :3] = [
        [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
        [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
        [-sp, cp * sr, cp * cr],
    ]
    out[:3, 3] = xyz
    return out


def quaternion(rotation):
    """(x, y, z, w) of a rotation matrix."""
    w = math.sqrt(max(0.0, 1.0 + np.trace(rotation))) / 2.0
    if w > 1e-6:
        return [
            (rotation[2, 1] - rotation[1, 2]) / (4 * w),
            (rotation[0, 2] - rotation[2, 0]) / (4 * w),
            (rotation[1, 0] - rotation[0, 1]) / (4 * w),
            w,
        ]
    axis = int(np.argmax(np.diag(rotation)))
    j, k = (axis + 1) % 3, (axis + 2) % 3
    s = math.sqrt(1.0 + rotation[axis, axis] - rotation[j, j] - rotation[k, k]) * 2.0
    q = [0.0, 0.0, 0.0, (rotation[k, j] - rotation[j, k]) / s]
    q[axis] = s / 4.0
    q[j] = (rotation[j, axis] + rotation[axis, j]) / s
    q[k] = (rotation[k, axis] + rotation[axis, k]) / s
    return q


def glim_config(context):
    timing = LaunchConfiguration("lidar_timing").perform(context)
    if timing not in ("frame", "per_point"):
        raise RuntimeError("lidar_timing must be 'frame' or 'per_point'")
    ground_band_m = float(LaunchConfiguration("ground_band_m").perform(context))
    glim_ground = LaunchConfiguration("glim_ground").perform(context)
    if glim_ground not in ("crop", "thin", "fall"):
        raise RuntimeError("glim_ground must be 'crop', 'thin' or 'fall'")
    use_sim_time = LaunchConfiguration("use_sim_time").perform(context).lower() == "true"

    dims_file = Path(get_package_share_directory("rover_description")) / "config" / "sandbox_dimensions.yaml"
    dims = yaml.safe_load(dims_file.read_text(encoding="utf-8"))
    mounts = dims["sensor_mounts"]
    base_to_lidar = transform(mounts["lidar_link"]["xyz"], mounts["lidar_link"]["rpy"])
    base_to_imu = transform(mounts["imu_link"]["xyz"], mounts["imu_link"]["rpy"])
    lidar_to_imu = np.linalg.inv(base_to_lidar) @ base_to_imu  # p_lidar = T_lidar_imu * p_imu
    if not np.allclose(base_to_imu[:3, :3], np.eye(3)):
        raise RuntimeError("the ground-band crop assumes imu_link axes aligned with base_link")
    # Ground in the imu frame while the rover stands on flat ground.
    ground_z_imu = -(dims["tracked_base"]["base_link_height_above_ground_m"] + mounts["imu_link"]["xyz"][2])

    run_dir = Path(tempfile.mkdtemp(prefix="ika_glim_"))
    config_dir = run_dir / "config"
    shutil.copytree(Path(get_package_share_directory("rover_navigation")) / "config" / "glim", config_dir)

    def update(name, section, values):
        path = config_dir / name
        data = json.loads(path.read_text(encoding="utf-8"))
        data[section].update(values)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    update("config_sensors.json", "sensors", {
        "T_lidar_imu": [float(v) for v in lidar_to_imu[:3, 3]] + quaternion(lidar_to_imu[:3, :3]),
        "global_shutter_lidar": timing == "frame",
    })
    # EXP_SLAM_003: with the dome-forward mount, ground points suppress yaw in
    # sparse scenes, so registration ignores the band near the ground plane.
    if glim_ground == "crop":
        update("config_preprocess.json", "preprocess", {
            # R16 (EXP_TERRAIN_002 r14): everything below the band too. On the rough-terrain plateau the
            # lower ground 1.5 m below the edges entered the registration as one large plane (the same yaw
            # suppression as EXP_SLAM_003) and GLIM drifted 1.2 m, then jumped to 3.9 m.
            "crop_bbox_min": [-100.0, -100.0, ground_z_imu - 100.0],
            "crop_bbox_max": [100.0, 100.0, ground_z_imu + ground_band_m],
        })
    else:
        # R16 experiment (EXP_TERRAIN_004): no body-plane crop; glim_ground_thinning thins the ground
        # relative to the local terrain instead and GLIM reads its output (an empty crop box far away).
        update("config_preprocess.json", "preprocess", {
            "crop_bbox_min": [1000.0, 1000.0, 1000.0],
            "crop_bbox_max": [1000.1, 1000.1, 1000.1],
        })
        update("config_ros.json", "glim_ros", {"points_topic": "/glim_ros/points_thinned"})
    update("config_logging.json", "logging", {"log_dir": str(run_dir)})

    imu = mounts["imu_link"]
    # Own-body box in base_link for the projection: measured envelope plus the
    # front module (ground detector origin) and a small margin; ground excluded.
    # Same formula as the lidar_self_filter box in scan_projection.launch.py.
    envelope = dims["base_envelope"]
    base_height = dims["tracked_base"]["base_link_height_above_ground_m"]
    front = max(envelope["length_m"] / 2.0, mounts["ground_detector_link"]["xyz"][0] + 0.1)
    self_box_min = [-envelope["length_m"] / 2.0 - 0.05, -envelope["width_m"] / 2.0 - 0.05, -base_height + 0.03]
    self_box_max = [front + 0.05, envelope["width_m"] / 2.0 + 0.05, envelope["height_m"] - base_height + 0.05]
    return [
        Node(
            package="glim_ros",
            executable="glim_rosnode",
            name="glim_ros",
            output="log",
            parameters=[{
                "config_path": str(config_dir),
                "dump_path": str(run_dir / "dump"),
                "use_sim_time": use_sim_time,
            }],
            remappings=[("/tf", "/glim_ros/tf"), ("/tf_static", "/glim_ros/tf_static")],
        ),
        *([Node(
            package="rover_navigation",
            executable="glim_ground_thinning.py",
            name="glim_ground_thinning",
            output="screen",
            parameters=[{"band_m": ground_band_m, "use_sim_time": use_sim_time,
                         # IKA_GLIM_SELF_FILTER=0 keeps the rover's own body in GLIM's input (R18.1 A/B)
                         **({"self_box_min": self_box_min, "self_box_max": self_box_max}
                            if EnvironmentVariable("IKA_GLIM_SELF_FILTER", default_value="1").perform(context) != "0"
                            else {}),
                         # 'fall': the crop, but ground falling > 0.3 m below the body plane is thinned
                         **({"fall_m": 0.3, "plane_z": -dims["tracked_base"]["base_link_height_above_ground_m"]}
                            if glim_ground == "fall" else {})}],
        )] if glim_ground != "crop" else []),
        Node(
            package="rover_navigation",
            executable="lio_map_bridge.py",
            name="lio_map_bridge",
            output="screen",
            parameters=[{
                "imu_xyz": [float(v) for v in imu["xyz"]],
                "imu_rpy": [float(v) for v in imu["rpy"]],
                "use_sim_time": use_sim_time,
                # ROS 1.5.0 (ADR 2026-12-01): /sensors/gnss/fix bounds GLIM's drift (lio_map_bridge.GnssAnchor);
                # without fixes nothing changes. 0 turns it off (A/B runs).
                "gnss_correction": EnvironmentVariable("IKA_GLIM_GNSS", default_value="1").perform(context) != "0",
                # With the ground thinned (not cropped) GLIM's height is constrained by the ground, so
                # map -> odom z follows it (2 s, also while turning): the EKF height drifted with track
                # slip and smeared the map near the mountain top (EXP_TERRAIN_004 hm28-hm30).
                **({"level_z_time_constant_s": float(EnvironmentVariable(
                        "IKA_GLIM_LEVEL_Z_TAU", default_value="2.0").perform(context)),
                    "level_z_max_yaw_rate": 100.0,
                    # hybrid: GLIM odometry anchored on the settled global pose (lio_map_bridge.OdomAnchor):
                    # the global pose drifted 0.6-1 m on the mountain descent while the odometry held, and
                    # the odometry alone never relocalised after a LiDAR outage (EXP_TERRAIN_004 evening)
                    "glim_pose_source": EnvironmentVariable("IKA_GLIM_POSE_SOURCE", default_value="hybrid").perform(context),
                    # R18.2 degeneracy gate (0: off): smallest observability eigenvalue below which GLIM's
                    # corrections are held (glim_ground_thinning publishes it). 1.0: Z6 bare plain 0.0-0.3
                    # driving (0.8 standing), R18 lanes >= 1.1, mountain recording >= 4.9 (EXP_ROBUST_002)
                    "degeneracy_min_eig": float(EnvironmentVariable(
                        "IKA_GLIM_DEGENERACY_MIN", default_value="1.0").perform(context)),
                    # After a long LiDAR outage GLIM came back 1.4 m off and was held for good (36 s sim,
                    # EXP_RELEASE_005 attempt 3): re-anchor it on the EKF if the rover moved at most this far
                    # (lio_map_bridge.outage_reanchor; 0: off). ADR 2026-12-05, EXP_SLAM_005.
                    "relock_reanchor_max_m": float(EnvironmentVariable(
                        "IKA_GLIM_RELOCK_REANCHOR_M", default_value="1.0").perform(context)),
                    # R18: follow a too-fast but plausible correction at the rate limit (0: hold and jump)
                    "slew_rate_limited_corrections": EnvironmentVariable(
                        "IKA_GLIM_SLEW", default_value="1").perform(context) != "0"}
                   if glim_ground != "crop" else {}),
            }],
        ),
        Node(
            package="rover_navigation",
            executable="map_projection.py",
            name="map_projection",
            output="screen",
            parameters=[
                str(Path(get_package_share_directory("rover_navigation")) / "config" / "map_projection.yaml"),
                {"self_box_min": self_box_min, "self_box_max": self_box_max, "use_sim_time": use_sim_time},
            ],
        ),
    ]


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument("use_sim_time", default_value="false"),
            DeclareLaunchArgument(
                "lidar_timing",
                default_value="per_point",
                description="'frame' when every point shares the cloud stamp (Gazebo), 'per_point' for a timestamping driver.",
            ),
            DeclareLaunchArgument(
                "ground_band_m",
                default_value="0.225",
                description="Height above the ground plane excluded from LiDAR odometry registration (EXP_SLAM_003).",
            ),
            DeclareLaunchArgument(
                "glim_ground",
                default_value=EnvironmentVariable("IKA_GLIM_GROUND", default_value="thin"),
                description="'thin' (default, R16: terrain-relative area-uniform ground thinning, "
                            "glim_ground_thinning.py), 'crop' (the earlier body-plane ground crop, EXP_SLAM_003) or "
                            "'fall' (the crop, but ground falling > 0.3 m below the body plane thinned; experiment).",
            ),
            OpaqueFunction(function=glim_config),
        ]
    )

