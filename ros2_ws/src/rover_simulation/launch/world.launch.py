#!/usr/bin/env python3
"""Start the canonical Gazebo Fortress world and the ROS-Gazebo bridge."""

import os
import shlex
import shutil
import tempfile

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    AppendEnvironmentVariable,
    DeclareLaunchArgument,
    ExecuteProcess,
    OpaqueFunction,
    SetEnvironmentVariable,
)
from launch.substitutions import EnvironmentVariable, LaunchConfiguration
from launch_ros.actions import Node
import yaml


def gazebo(context):
    world = LaunchConfiguration("world").perform(context)
    headless = LaunchConfiguration("headless").perform(context).lower() == "true"
    # Rendering sensors (LiDAR, camera) need EGL headless rendering without a GUI.
    gz_args = f"-r -v 3 {'-s --headless-rendering ' if headless else ''}{world}"
    # Same command and plugin path as ros_gz_sim gz_sim.launch.py (no package here
    # exports gazebo_ros model/plugin paths), but without its shell=True: through
    # /bin/sh the launch SIGINT/SIGTERM reach only the shell, and every test run
    # left its Gazebo server running at full CPU (2026-11-07: five servers at once
    # starved the later Gazebo tests).
    plugin_path = os.pathsep.join(
        [os.environ.get("IGN_GAZEBO_SYSTEM_PLUGIN_PATH", ""), os.environ.get("LD_LIBRARY_PATH", "")]
    )
    return [
        ExecuteProcess(
            cmd=["ruby", shutil.which("ign"), "gazebo", *shlex.split(gz_args), "--force-version", "6"],
            name="ign_gazebo",
            output="screen",
            additional_env={"IGN_GAZEBO_SYSTEM_PLUGIN_PATH": plugin_path, "GZ_SIM_SYSTEM_PLUGIN_PATH": plugin_path},
        )
    ]


# R12 test hook: with lidar_fault_gate:=true the bridge publishes the LiDAR on this
# simulation-private name and sim_sensor_fault_gate.py forwards it to the contract
# topic until a test suspends it. The default simulation bridges it directly.
LIDAR_CONTRACT_TOPIC = "/sensors/lidar/points"
LIDAR_GATE_INPUT = "/sim/sensors/lidar/points_raw"


def load_yaml(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def bridge_entries(share: str, lidar_fault_gate: bool) -> list:
    entries = load_yaml(share, "config", "gz_bridge.yaml")
    if lidar_fault_gate:
        for entry in entries:
            if entry["ros_topic_name"] == LIDAR_CONTRACT_TOPIC:
                entry["ros_topic_name"] = LIDAR_GATE_INPUT
    return entries


def bridge_qos_overrides(share: str, entries: list) -> dict:
    """Publisher QoS for each bridged ROS topic, taken from the contract registries."""
    contract = {t["name"]: t.get("qos") for t in load_yaml(share, "contract", "topic_contract.yaml")["topics"].values()}
    profiles = load_yaml(share, "contract", "qos_profiles.yaml")["profiles"]
    overrides = {}
    for entry in entries:
        profile = profiles.get(contract.get(entry["ros_topic_name"]))
        if entry["direction"] != "GZ_TO_ROS" or profile is None:
            continue  # /clock and /sim/* keep the bridge default (reliable)
        prefix = f"qos_overrides.{entry['ros_topic_name']}.publisher"
        overrides.update(
            {
                f"{prefix}.reliability": profile["reliability"],
                f"{prefix}.durability": profile["durability"],
                f"{prefix}.history": profile["history"],
                f"{prefix}.depth": profile["depth"],
            }
        )
    return overrides


def bridge(context):
    share = get_package_share_directory("rover_simulation")
    gate = LaunchConfiguration("lidar_fault_gate").perform(context).lower() == "true"
    config_file = os.path.join(share, "config", "gz_bridge.yaml")
    entries = bridge_entries(share, gate)
    actions = []
    if gate:
        with tempfile.NamedTemporaryFile("w", prefix="gz_bridge_lidar_gate_", suffix=".yaml", delete=False) as out:
            yaml.safe_dump(entries, out, sort_keys=False)
            config_file = out.name
        actions.append(
            Node(
                package="rover_simulation",
                executable="sim_sensor_fault_gate.py",
                name="sim_sensor_fault_gate",
                output="screen",
                parameters=[{"input_topic": LIDAR_GATE_INPUT, "output_topic": LIDAR_CONTRACT_TOPIC}],
            )
        )
    actions.insert(
        0,
        Node(
            package="ros_gz_bridge",
            executable="parameter_bridge",
            name="gz_bridge",
            output="screen",
            parameters=[{"config_file": config_file}, bridge_qos_overrides(share, entries)],
        ),
    )
    return actions


# The spawn pose comes from `create -x/-y/-z`: a <pose> inside the string is
# overridden by create's default origin, which put every marker at (0, 0).
TARGET_MARKER_SDF = """<sdf version="1.8"><model name="{name}"><static>true</static>
<link name="link"><visual name="marker">
<transparency>0.4</transparency>
<geometry><cylinder><radius>0.12</radius><length>0.006</length></cylinder></geometry>
<material><ambient>0.85 0.45 0.05 1</ambient><diffuse>0.85 0.45 0.05 1</diffuse></material>
</visual></link></model></sdf>"""


def inert_target_markers(context):
    """Visual-only markers (no collision) for the inert targets of the scenario file."""
    with open(LaunchConfiguration("targets_file").perform(context), encoding="utf-8") as stream:
        scenario = yaml.safe_load(stream)
    return [
        Node(
            package="ros_gz_sim",
            executable="create",
            name=f"spawn_{target['id']}",
            output="log",
            arguments=[
                "-world", "ika_survey_field",
                "-string", TARGET_MARKER_SDF.format(name=f"inert_target_{target['id']}"),
                # Markers sit above the visual micro-relief (terrain.yaml relief.max_height_m 0.06).
                "-x", str(target["x"]), "-y", str(target["y"]), "-z", "0.065",
            ],
        )
        for target in scenario["targets"]
    ]


def generate_launch_description():
    share = get_package_share_directory("rover_simulation")

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "world",
                default_value=os.path.join(share, "worlds", "ika_survey_field.sdf"),
                description="SDF world file.",
            ),
            DeclareLaunchArgument(
                "targets_file",
                default_value=os.path.join(share, "config", "synthetic_ground_targets.yaml"),
                description="Test-only inert target scenario (ground truth).",
            ),
            DeclareLaunchArgument(
                "lidar_fault_gate",
                default_value="false",
                description="R12 test hook: route the LiDAR through sim_sensor_fault_gate.py (suspendable).",
            ),
            DeclareLaunchArgument(
                "headless",
                default_value="false",
                description="true runs the Gazebo server only (no GUI).",
            ),
            # Fortress (ign-transport 11) reads IGN_PARTITION only. The project
            # identity variable is GZ_PARTITION; map it so profiles stay isolated.
            # A missing GZ_PARTITION fails the launch instead of sharing a partition.
            SetEnvironmentVariable("IGN_PARTITION", EnvironmentVariable("GZ_PARTITION")),
            # model:// lookup for the build-generated terrain micro-relief.
            AppendEnvironmentVariable("IGN_GAZEBO_RESOURCE_PATH", os.path.join(share, "models")),
            OpaqueFunction(function=gazebo),
            OpaqueFunction(function=inert_target_markers),
            OpaqueFunction(function=bridge),
        ]
    )
