#!/usr/bin/env python3
"""Suspected-hazard zones and Nav2 keep-out mask (MVP R14). sim.launch.py navigation:=true includes it."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory("rover_hazard")
    return LaunchDescription(
        [
            DeclareLaunchArgument("use_sim_time", default_value="false"),
            # Own argument name: an included launch shares the parent's launch
            # configurations, and survey.launch.py already sets "policy_file".
            DeclareLaunchArgument("hazard_policy_file", default_value=os.path.join(share, "config", "hazard_simulation.yaml")),
            Node(
                package="rover_hazard",
                executable="hazard_zone_manager",
                name="hazard_zone_manager",
                output="screen",
                parameters=[{
                    "use_sim_time": ParameterValue(LaunchConfiguration("use_sim_time"), value_type=bool),
                    "policy_file": LaunchConfiguration("hazard_policy_file"),
                }],
            ),
        ]
    )
