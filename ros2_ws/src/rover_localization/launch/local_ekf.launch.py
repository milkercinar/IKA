#!/usr/bin/env python3
"""Local robot_localization EKF: sole odom -> base_link publisher (MVP R5).

Fuses /sensors/odometry/wheel and /sensors/imu/data and publishes
/localization/odometry. Mode-independent: the same node runs in Fake, Gazebo
and Physical bringup; map -> odom belongs to the mode-specific owner.
base_footprint_publisher (ROS 1.5.0) derives base_link -> base_footprint (level,
on the ground) from the EKF orientation, in every mode alike.
"""

import os

from ament_index_python.packages import get_package_share_directory
import yaml

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    dimensions = os.path.join(get_package_share_directory("rover_description"), "config", "sandbox_dimensions.yaml")
    with open(dimensions, encoding="utf-8") as stream:
        base_height = yaml.safe_load(stream)["tracked_base"]["base_link_height_above_ground_m"]
    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "use_sim_time",
                default_value="false",
                description="Set true when a Gazebo /clock is running.",
            ),
            DeclareLaunchArgument(
                "params_file",
                default_value=PathJoinSubstitution(
                    [FindPackageShare("rover_localization"), "config", "local_ekf.yaml"]
                ),
            ),
            Node(
                package="robot_localization",
                executable="ekf_node",
                name="local_ekf",
                output="screen",
                parameters=[
                    LaunchConfiguration("params_file"),
                    {
                        "use_sim_time": ParameterValue(
                            LaunchConfiguration("use_sim_time"), value_type=bool
                        )
                    },
                ],
                remappings=[("odometry/filtered", "/localization/odometry")],
            ),
            Node(
                package="rover_localization",
                executable="base_footprint_publisher.py",
                name="base_footprint_publisher",
                output="screen",
                parameters=[
                    {
                        "height_above_ground_m": float(base_height),
                        "use_sim_time": ParameterValue(
                            LaunchConfiguration("use_sim_time"), value_type=bool
                        ),
                    }
                ],
            ),
        ]
    )
