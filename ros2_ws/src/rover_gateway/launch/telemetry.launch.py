#!/usr/bin/env python3
"""ROS-side Gateway: ROS 2 -> MQTT telemetry, MQTT commands -> Nav2.

Needs ROVER_ID, ROVER_MODE (gazebo|real) and the broker (MQTT_HOST/MQTT_PORT)
in the environment. Works with a live simulation or a `ros2 bag play` replay
(without Nav2, navigate/return_home answer failed NAV2_UNAVAILABLE).
home_xy:="x,y" (local_map metres) configures return_home; empty = not
configured, and return_home then fails instead of inventing a home. In the
simulation the map origin is the spawn pose, so home_xy:=0,0 is the start.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument("home_xy", default_value="", description="return_home target 'x,y' in local_map"),
            DeclareLaunchArgument(
                "detections", default_value="true",
                description="R11: /perception/detections -> MQTT perception/detections (needs the detector running).",
            ),
            Node(
                package="rover_gateway",
                executable="telemetry_gateway",
                name="rover_gateway_telemetry",
                output="screen",
                parameters=[{"home_xy": ParameterValue(LaunchConfiguration("home_xy"), value_type=str),
                             "detections": ParameterValue(LaunchConfiguration("detections"), value_type=bool)}],
            ),
        ]
    )
