"""Launch the front-camera RGB-LiDAR colorization node (MVP I6) with the contract registries."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    share = get_package_share_directory("rover_perception")
    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        Node(
            package="rover_perception",
            executable="colorizer_node.py",
            name="perception_colorizer",
            output="screen",
            parameters=[
                os.path.join(share, "config", "colorizer_node.yaml"),
                {
                    "use_sim_time": LaunchConfiguration("use_sim_time"),
                    "topic_contract_file": os.path.join(share, "contract", "topic_contract.yaml"),
                    "qos_profiles_file": os.path.join(share, "contract", "qos_profiles.yaml"),
                },
            ],
        ),
    ])
