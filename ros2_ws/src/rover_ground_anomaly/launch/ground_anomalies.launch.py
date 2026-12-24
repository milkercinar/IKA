"""Launch the ground-anomaly filtering and clustering node (Hat B, MVP B4)."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    share = get_package_share_directory("rover_ground_anomaly")
    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        Node(
            package="rover_ground_anomaly",
            executable="ground_anomaly_node.py",
            name="perception_ground_anomaly",
            output="screen",
            parameters=[
                os.path.join(share, "config", "ground_anomaly_node.yaml"),
                {
                    "use_sim_time": LaunchConfiguration("use_sim_time"),
                    "topic_contract_file": os.path.join(share, "contract", "topic_contract.yaml"),
                    "qos_profiles_file": os.path.join(share, "contract", "qos_profiles.yaml"),
                },
            ],
        ),
    ])
