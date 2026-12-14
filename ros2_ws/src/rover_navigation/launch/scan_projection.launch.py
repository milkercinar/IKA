#!/usr/bin/env python3
"""Project the canonical LiDAR cloud to the level /sensors/lidar/scan (MVP R6).

`lidar_self_filter` first drops the rover's own body and front module from the
cloud (private /lidar_self_filter/points, ADR 2026-11-07 R7) and the near-field
ground, a climbable ramp face included (EXP_TERRAIN_005; same lethal slope as
map_projection.yaml, so a steeper face still reaches the slice); a stopped filter
stops the scan, which the rover_vehicle freshness interlock treats as stale. Both
run as components of one container so the ~2.7 MB filtered cloud is passed
intra-process; a separate DDS hop lost clouds under simulation load.
"""

import os

import yaml

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory("rover_navigation")
    dimensions = os.path.join(get_package_share_directory("rover_description"), "config", "sandbox_dimensions.yaml")
    with open(dimensions, encoding="utf-8") as stream:
        dims = yaml.safe_load(stream)
    # Own-body box in base_link: measured envelope plus the front module (ground
    # detector origin) and a margin; ground excluded. Same formula as map_projection's
    # box in lio_mapping.launch.py.
    envelope = dims["base_envelope"]
    base_height = dims["tracked_base"]["base_link_height_above_ground_m"]
    front = max(envelope["length_m"] / 2.0, dims["sensor_mounts"]["ground_detector_link"]["xyz"][0] + 0.1)
    self_filter = {
        "self_box_min": [-envelope["length_m"] / 2.0 - 0.05, -envelope["width_m"] / 2.0 - 0.05, -base_height + 0.03],
        "self_box_max": [front + 0.05, envelope["width_m"] / 2.0 + 0.05, envelope["height_m"] - base_height + 0.05],
        "lidar_xyz": [float(v) for v in dims["sensor_mounts"]["lidar_link"]["xyz"]],
        "lidar_rpy": [float(v) for v in dims["sensor_mounts"]["lidar_link"]["rpy"]],
    }
    with open(os.path.join(share, "config", "map_projection.yaml"), encoding="utf-8") as stream:
        projection = yaml.safe_load(stream)["map_projection"]["ros__parameters"]
    lethal_slope = projection["max_slope_deg"]
    # Negotiable height (EXP_VEG_002): the map's obstacle band and this slice start at the same height above
    # the ground, so grass, stones and clods below it are ground for the map, Nav2's scan layer and the
    # rover_vehicle front stop zone alike. One knob: map_projection.yaml obstacle_min_height_m.
    slice_min = {"min_height": float(projection["obstacle_min_height_m"]) - float(base_height)}
    self_filter.update({
        "ground_filter.enabled": True,
        "ground_filter.max_slope_deg": float(lethal_slope),
        "ground_filter.base_height_m": float(base_height),
    })
    use_sim_time = {"use_sim_time": ParameterValue(LaunchConfiguration("use_sim_time"), value_type=bool)}
    return LaunchDescription(
        [
            DeclareLaunchArgument("use_sim_time", default_value="false"),
            # Unique name: included launches share configurations (local_ekf declares params_file).
            DeclareLaunchArgument("scan_params_file", default_value=os.path.join(share, "config", "scan_projection.yaml")),
            ComposableNodeContainer(
                name="lidar_scan_container",
                namespace="",
                # Own container: executor destroyed before the component libraries unload (EXP_SHUTDOWN_001).
                package="rover_navigation",
                executable="scan_container",
                output="log",
                parameters=[use_sim_time],
                composable_node_descriptions=[
                    ComposableNode(
                        package="rover_navigation",
                        plugin="rover_navigation::LidarSelfFilter",
                        name="lidar_self_filter",
                        parameters=[self_filter, use_sim_time],
                        extra_arguments=[{"use_intra_process_comms": True}],
                    ),
                    ComposableNode(
                        package="pointcloud_to_laserscan",
                        plugin="pointcloud_to_laserscan::PointCloudToLaserScanNode",
                        name="pointcloud_to_laserscan",
                        parameters=[LaunchConfiguration("scan_params_file"), slice_min, use_sim_time],
                        remappings=[("cloud_in", "/lidar_self_filter/points"), ("scan", "/sensors/lidar/scan")],
                        extra_arguments=[{"use_intra_process_comms": True}],
                    ),
                ],
            ),
        ]
    )
