#!/usr/bin/env python3
"""SurveyArea orchestrator (MVP R13). Needs Nav2 (navigate_to_pose), the map
products and the ground detector; sim.launch.py navigation:=true includes it."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory("rover_survey")
    dims = os.path.join(get_package_share_directory("rover_description"), "config", "sandbox_dimensions.yaml")
    return LaunchDescription(
        [
            DeclareLaunchArgument("use_sim_time", default_value="false"),
            DeclareLaunchArgument("policy_file", default_value=os.path.join(share, "config", "survey_simulation.yaml")),
            # R14: publish the deterministic anomaly baseline until the AI node (B4) exists.
            DeclareLaunchArgument("anomaly_baseline", default_value="false"),
            # Per-mission map archive (R13): outside the repository by default.
            DeclareLaunchArgument("map_archive_dir",
                                  default_value=os.path.join(os.path.expanduser("~"), ".ros", "ika_mission_maps")),
            Node(
                package="rover_survey",
                executable="survey_manager",
                name="survey_manager",
                output="screen",
                parameters=[{
                    "use_sim_time": ParameterValue(LaunchConfiguration("use_sim_time"), value_type=bool),
                    "policy_file": LaunchConfiguration("policy_file"),
                    "dimensions_file": dims,
                    "anomaly_baseline": ParameterValue(LaunchConfiguration("anomaly_baseline"), value_type=bool),
                }],
            ),
            Node(
                package="rover_survey",
                executable="mission_map_recorder",
                name="mission_map_recorder",
                output="screen",
                parameters=[{
                    "use_sim_time": ParameterValue(LaunchConfiguration("use_sim_time"), value_type=bool),
                    "archive_dir": LaunchConfiguration("map_archive_dir"),
                }],
            ),
        ]
    )
