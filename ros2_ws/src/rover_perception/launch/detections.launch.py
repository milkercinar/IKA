"""Launch the front-camera detection node with contract registries and the dataset class map.

The ONNX model is not in Git; pass model_path:=<file> (default under $IKA_DATA_ROOT).
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    share = get_package_share_directory("rover_perception")
    data_root = os.environ.get("IKA_DATA_ROOT", os.path.expanduser("~/ika_data"))
    default_model = os.path.join(data_root, "experiments", "EXP_AI_004", "onnx", "rfdetr-nano.onnx")
    return LaunchDescription([
        DeclareLaunchArgument("model_path", default_value=default_model),
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        Node(
            package="rover_perception",
            executable="detection_node.py",
            name="perception_detector",
            output="screen",
            parameters=[
                os.path.join(share, "config", "detection_node.yaml"),
                {
                    "model_path": LaunchConfiguration("model_path"),
                    "use_sim_time": LaunchConfiguration("use_sim_time"),
                    "topic_contract_file": os.path.join(share, "contract", "topic_contract.yaml"),
                    "qos_profiles_file": os.path.join(share, "contract", "qos_profiles.yaml"),
                    "classes_file": os.path.join(share, "datasets", "dataset_v0.1", "classes.yaml"),
                },
            ],
        ),
    ])
