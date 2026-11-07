#!/usr/bin/env python3
"""Project the canonical LiDAR cloud to the level /sensors/lidar/scan (MVP R6)."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory("rover_navigation")
    return LaunchDescription(
        [
            DeclareLaunchArgument("use_sim_time", default_value="false"),
            # Unique name: included launches share configurations (local_ekf declares params_file).
            DeclareLaunchArgument("scan_params_file", default_value=os.path.join(share, "config", "scan_projection.yaml")),
            Node(
                package="pointcloud_to_laserscan",
                executable="pointcloud_to_laserscan_node",
                name="pointcloud_to_laserscan",
                output="log",
                parameters=[
                    LaunchConfiguration("scan_params_file"),
                    {"use_sim_time": ParameterValue(LaunchConfiguration("use_sim_time"), value_type=bool)},
                ],
                remappings=[("cloud_in", "/sensors/lidar/points"), ("scan", "/sensors/lidar/scan")],
            ),
        ]
    )
