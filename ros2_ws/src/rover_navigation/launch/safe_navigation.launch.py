#!/usr/bin/env python3
"""Canonical non-composed Nav2 launch for the İKA velocity safety chain.

Do not replace this with Humble nav2_bringup/navigation_launch.py: its default
behavior-server and velocity-smoother remaps do not satisfy this repository's
single-authority /cmd_vel contract.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterFile
from nav2_common.launch import RewrittenYaml


def generate_launch_description():
    rover_navigation_share = get_package_share_directory("rover_navigation")

    namespace = LaunchConfiguration("namespace")
    use_sim_time = LaunchConfiguration("use_sim_time")
    autostart = LaunchConfiguration("autostart")
    params_file = LaunchConfiguration("params_file")
    control_params_file = LaunchConfiguration("control_params_file")
    use_respawn = LaunchConfiguration("use_respawn")
    log_level = LaunchConfiguration("log_level")

    nav2_params = ParameterFile(
        RewrittenYaml(
            source_file=params_file,
            root_key=namespace,
            param_rewrites={"use_sim_time": use_sim_time, "autostart": autostart},
            convert_types=True,
        ),
        allow_substs=True,
    )
    control_params = ParameterFile(
        RewrittenYaml(
            source_file=control_params_file,
            root_key=namespace,
            param_rewrites={"use_sim_time": use_sim_time},
            convert_types=True,
        ),
        allow_substs=True,
    )

    common_remaps = [
        ("/tf", "tf"),
        ("/tf_static", "tf_static"),
        ("/map", "/mapping/map"),
        ("/scan", "/sensors/lidar/scan"),
        ("/odom", "/localization/odometry"),
    ]
    common_node_options = {
        "namespace": namespace,
        "output": "screen",
        "respawn": use_respawn,
        "respawn_delay": 2.0,
        "parameters": [nav2_params],
        "arguments": ["--ros-args", "--log-level", log_level],
    }

    lifecycle_nodes = [
        "controller_server",
        "smoother_server",
        "planner_server",
        "behavior_server",
        "bt_navigator",
        "waypoint_follower",
        "velocity_smoother",
        "collision_monitor",
    ]

    nodes = [
        Node(
            package="nav2_controller",
            executable="controller_server",
            remappings=common_remaps + [("cmd_vel", "/cmd_vel_nav")],
            **common_node_options,
        ),
        Node(
            package="nav2_smoother",
            executable="smoother_server",
            name="smoother_server",
            remappings=common_remaps,
            **common_node_options,
        ),
        Node(
            package="nav2_planner",
            executable="planner_server",
            name="planner_server",
            remappings=common_remaps,
            **common_node_options,
        ),
        Node(
            package="nav2_behaviors",
            executable="behavior_server",
            name="behavior_server",
            remappings=common_remaps + [("cmd_vel", "/cmd_vel_nav")],
            **common_node_options,
        ),
        Node(
            package="nav2_bt_navigator",
            executable="bt_navigator",
            name="bt_navigator",
            remappings=common_remaps,
            **common_node_options,
        ),
        Node(
            package="nav2_waypoint_follower",
            executable="waypoint_follower",
            name="waypoint_follower",
            remappings=common_remaps,
            **common_node_options,
        ),
        Node(
            package="twist_mux",
            executable="twist_mux",
            name="twist_mux",
            namespace=namespace,
            output="screen",
            parameters=[control_params],
            remappings=[("/cmd_vel_out", "/cmd_vel_selected")],
            arguments=["--ros-args", "--log-level", log_level],
        ),
        Node(
            package="nav2_velocity_smoother",
            executable="velocity_smoother",
            name="velocity_smoother",
            remappings=common_remaps
            + [
                ("cmd_vel", "/cmd_vel_selected"),
                ("cmd_vel_smoothed", "/cmd_vel_smoothed"),
            ],
            **common_node_options,
        ),
        Node(
            package="nav2_collision_monitor",
            executable="collision_monitor",
            name="collision_monitor",
            namespace=namespace,
            output="screen",
            parameters=[control_params],
            arguments=["--ros-args", "--log-level", log_level],
        ),
        Node(
            package="nav2_lifecycle_manager",
            executable="lifecycle_manager",
            name="lifecycle_manager_navigation",
            namespace=namespace,
            output="screen",
            parameters=[
                {"use_sim_time": use_sim_time},
                {"autostart": autostart},
                {"node_names": lifecycle_nodes},
            ],
            arguments=["--ros-args", "--log-level", log_level],
        ),
    ]

    return LaunchDescription(
        [
            SetEnvironmentVariable("RCUTILS_LOGGING_BUFFERED_STREAM", "1"),
            DeclareLaunchArgument("namespace", default_value=""),
            DeclareLaunchArgument("use_sim_time", default_value="true"),
            DeclareLaunchArgument("autostart", default_value="true"),
            DeclareLaunchArgument("use_respawn", default_value="false"),
            DeclareLaunchArgument("log_level", default_value="info"),
            DeclareLaunchArgument(
                "params_file",
                description=(
                    "Required project Nav2 parameters. Never silently use upstream "
                    "TurtleBot/example dimensions or limits."
                ),
            ),
            DeclareLaunchArgument(
                "control_params_file",
                default_value=os.path.join(
                    rover_navigation_share,
                    "config",
                    "safe_control_simulation.yaml",
                ),
                description=(
                    "Mux/Collision Monitor parameters. The default is simulation-only "
                    "and forbidden for unreviewed physical operation."
                ),
            ),
            *nodes,
        ]
    )
