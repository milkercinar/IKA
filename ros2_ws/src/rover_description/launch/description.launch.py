#!/usr/bin/env python3
"""Publish the canonical İKA rover description and its fixed TF tree."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    use_sim_time = LaunchConfiguration("use_sim_time")
    xacro_file = PathJoinSubstitution(
        [FindPackageShare("rover_description"), "urdf", "ika_rover.urdf.xacro"]
    )
    robot_description = ParameterValue(
        Command([FindExecutable(name="xacro"), " ", xacro_file, " camera_rig:=", LaunchConfiguration("camera_rig")]),
        value_type=str
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "camera_rig",
                default_value="",
                description="R17 (simulation only): rig file of extra camera render sensors; empty = none.",
            ),
            DeclareLaunchArgument(
                "use_sim_time",
                default_value="false",
                description="Set true when a Gazebo /clock is running.",
            ),
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                output="screen",
                parameters=[
                    {"robot_description": robot_description, "use_sim_time": use_sim_time}
                ],
            ),
        ]
    )
