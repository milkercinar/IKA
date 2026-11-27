"""Launch the front-camera detection node with contract registries and a model card.

model:=finetuned (default, EXP_AI_008/009) or model:=zeroshot (EXP_AI_004, rollback) picks the
card in share/rover_perception/models and the ONNX file under $IKA_DATA_ROOT (not in Git).
model_path:=... and model_card:=... override either.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# model -> (card file in share/models, ONNX path under the data root)
MODELS = {
    "finetuned": ("rfdetr-nano-ika-ft-v02v01-onnx-fp32-v0.2.yaml", ("experiments", "EXP_AI_009", "onnx", "rfdetr-nano.onnx")),
    "zeroshot": ("rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1.yaml", ("experiments", "EXP_AI_004", "onnx", "rfdetr-nano.onnx")),
}


def detector(context):
    share = get_package_share_directory("rover_perception")
    data_root = os.environ.get("IKA_DATA_ROOT", os.path.expanduser("~/ika_data"))
    name = LaunchConfiguration("model").perform(context)
    if name not in MODELS:
        raise RuntimeError(f"model:={name} unknown; choose one of {sorted(MODELS)}")
    card, onnx = MODELS[name]
    return [Node(
        package="rover_perception",
        executable="detection_node.py",
        name="perception_detector",
        output="screen",
        parameters=[
            os.path.join(share, "config", "detection_node.yaml"),
            {
                "model_card_file": LaunchConfiguration("model_card").perform(context) or os.path.join(share, "models", card),
                "model_path": LaunchConfiguration("model_path").perform(context) or os.path.join(data_root, *onnx),
                "use_sim_time": LaunchConfiguration("use_sim_time"),
                "topic_contract_file": os.path.join(share, "contract", "topic_contract.yaml"),
                "qos_profiles_file": os.path.join(share, "contract", "qos_profiles.yaml"),
            },
        ],
    )]


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription([
        DeclareLaunchArgument("model", default_value="finetuned", description="finetuned | zeroshot"),
        DeclareLaunchArgument("model_path", default_value="", description="override the ONNX file"),
        DeclareLaunchArgument("model_card", default_value="", description="override the model card"),
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        OpaqueFunction(function=detector),
    ])
