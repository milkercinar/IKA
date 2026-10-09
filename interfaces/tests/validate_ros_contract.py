#!/usr/bin/env python3
"""Fail CI when the frozen ROS 1.1 velocity authority chain drifts."""

from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
TOPIC_CONTRACT = ROOT / "compatibility" / "topic_contract.yaml"
MQTT_CONTRACT = ROOT / "compatibility" / "mqtt_contract.yaml"
VERSIONS = ROOT / "compatibility" / "versions.yaml"
SAFE_LAUNCH = (
    ROOT
    / "ros2_ws"
    / "src"
    / "rover_navigation"
    / "launch"
    / "safe_navigation.launch.py"
)
CONTROL_CONFIG = (
    ROOT
    / "ros2_ws"
    / "src"
    / "rover_navigation"
    / "config"
    / "safe_control_simulation.yaml"
)


def load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    topics = load_yaml(TOPIC_CONTRACT)
    mqtt = load_yaml(MQTT_CONTRACT)
    versions = load_yaml(VERSIONS)["interfaces"]
    control = load_yaml(CONTROL_CONFIG)
    launch_text = SAFE_LAUNCH.read_text(encoding="utf-8")

    require(topics["contract_version"] == "1.1.0", "ROS contract must be 1.1.0")
    require(
        topics["contract_version"] == versions["ros_contract_version"],
        "versions.yaml ROS contract drift",
    )
    require(
        mqtt["contract_version"] == versions["mqtt_contract_version"] == "1.0.0",
        "MQTT schema/version changed or drifted without its own decision",
    )

    nav_publishers = topics["topics"]["cmd_vel_nav"]["producers"]
    require(
        set(nav_publishers) == {"nav2_controller_server", "nav2_behavior_server"},
        "both Nav2 controller and behavior server must use /cmd_vel_nav",
    )
    require(
        topics["topics"]["cmd_vel"]["producer"] == "nav2_collision_monitor",
        "Collision Monitor must own final /cmd_vel",
    )
    require(
        topics["control_chain"]["final_cmd_vel_publisher_count"] == 1,
        "final /cmd_vel publisher count must remain one",
    )
    require(
        topics["control_chain"]["canonical_launch"]
        == "rover_navigation/launch/safe_navigation.launch.py",
        "canonical launch registry drift",
    )

    required_launch_fragments = {
        '("cmd_vel", "/cmd_vel_nav")': 2,
        '("cmd_vel", "/cmd_vel_selected")': 1,
        '("cmd_vel_smoothed", "/cmd_vel_smoothed")': 1,
        '("/map", "/mapping/map")': 1,
        '("/scan", "/sensors/lidar/scan")': 1,
        '("/odom", "/localization/odometry")': 1,
    }
    for fragment, expected_count in required_launch_fragments.items():
        require(
            launch_text.count(fragment) == expected_count,
            f"launch remap drift: {fragment}",
        )
    require(
        'DeclareLaunchArgument(\n                "params_file",\n                description=' in launch_text,
        "params_file must stay required; do not add silent example defaults",
    )

    mux_topics = control["twist_mux"]["ros__parameters"]["topics"]
    require(
        mux_topics["navigation"]["topic"] == "/cmd_vel_nav"
        and mux_topics["authorized_local_teleop"]["topic"] == "/cmd_vel_teleop",
        "twist_mux input contract drift",
    )
    collision = control["collision_monitor"]["ros__parameters"]
    require(
        collision["cmd_vel_in_topic"] == "/cmd_vel_smoothed"
        and collision["cmd_vel_out_topic"] == "/cmd_vel",
        "Collision Monitor input/output contract drift",
    )

    print("validated ROS contract 1.1 velocity authority; MQTT schema remains 1.0.0")


if __name__ == "__main__":
    main()
