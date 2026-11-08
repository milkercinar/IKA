#!/usr/bin/env python3
"""Gateway telemetry slice: ROS 2 -> MQTT pose/status/battery.

Needs ROVER_ID, ROVER_MODE (gazebo|real) and the broker (MQTT_HOST/MQTT_PORT)
in the environment. Works with a live simulation or a `ros2 bag play` replay.
"""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription(
        [
            Node(
                package="rover_gateway",
                executable="telemetry_gateway",
                name="rover_gateway_telemetry",
                output="screen",
            ),
        ]
    )
