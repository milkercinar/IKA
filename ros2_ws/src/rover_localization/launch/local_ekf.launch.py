#!/usr/bin/env python3
"""Local robot_localization EKF: sole odom -> base_link publisher (MVP R5).

Fuses /sensors/odometry/wheel and /sensors/imu/data and publishes
/localization/odometry. Mode-independent: the same node runs in Fake, Gazebo
and Physical bringup; map -> odom belongs to the mode-specific owner.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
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
        ]
    )
