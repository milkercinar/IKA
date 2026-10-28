#!/usr/bin/env python3
"""Start the canonical Gazebo Fortress world and the ROS-Gazebo bridge."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
    SetEnvironmentVariable,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import EnvironmentVariable, LaunchConfiguration
from launch_ros.actions import Node


def gazebo(context):
    world = LaunchConfiguration("world").perform(context)
    headless = LaunchConfiguration("headless").perform(context).lower() == "true"
    gz_args = f"-r -v 3 {'-s ' if headless else ''}{world}"
    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory("ros_gz_sim"), "launch", "gz_sim.launch.py"
                )
            ),
            launch_arguments={"gz_args": gz_args}.items(),
        )
    ]


def generate_launch_description():
    share = get_package_share_directory("rover_simulation")

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "world",
                default_value=os.path.join(share, "worlds", "ika_survey_field.sdf"),
                description="SDF world file.",
            ),
            DeclareLaunchArgument(
                "headless",
                default_value="false",
                description="true runs the Gazebo server only (no GUI).",
            ),
            # Fortress (ign-transport 11) reads IGN_PARTITION only. The project
            # identity variable is GZ_PARTITION; map it so profiles stay isolated.
            # A missing GZ_PARTITION fails the launch instead of sharing a partition.
            SetEnvironmentVariable("IGN_PARTITION", EnvironmentVariable("GZ_PARTITION")),
            OpaqueFunction(function=gazebo),
            Node(
                package="ros_gz_bridge",
                executable="parameter_bridge",
                name="gz_bridge",
                output="screen",
                parameters=[{"config_file": os.path.join(share, "config", "gz_bridge.yaml")}],
            ),
        ]
    )
