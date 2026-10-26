#!/usr/bin/env python3
"""Fail CI when the frozen ROS 1.3 command/survey/color-map contracts drift."""

from pathlib import Path
import xml.etree.ElementTree as ET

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
CYCLONEDDS_CONFIG = ROOT / "compatibility" / "cyclonedds.xml"
SANDBOX_DIMENSIONS = ROOT / "config" / "simulation" / "sandbox_dimensions.yaml"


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
    sandbox = load_yaml(SANDBOX_DIMENSIONS)
    launch_text = SAFE_LAUNCH.read_text(encoding="utf-8")
    cyclone_root = ET.parse(CYCLONEDDS_CONFIG).getroot()
    cyclone_ns = {"cdds": "https://cdds.io/config"}

    require(topics["contract_version"] == "1.3.0", "ROS contract must be 1.3.0")
    require(
        topics["contract_version"] == versions["ros_contract_version"],
        "versions.yaml ROS contract drift",
    )
    require(
        mqtt["contract_version"] == versions["mqtt_contract_version"] == "1.1.0"
        and mqtt["payload_schema_version"]
        == versions["payload_schema_version"]
        == "1.0.0",
        "MQTT registry/payload schema version drift",
    )

    required_survey_topics = {
        "ground_detector_reading": ("/sensors/ground_detector/reading", "rover_interfaces/msg/GroundDetectorReading"),
        "map_3d": ("/mapping/points", "sensor_msgs/msg/PointCloud2"),
        "traversability": ("/mapping/traversability", "nav_msgs/msg/OccupancyGrid"),
        "survey_state": ("/mapping/survey_state", "rover_interfaces/msg/SurveyGrid"),
        "hazard_zones": ("/mapping/hazard_zones", "rover_interfaces/msg/HazardZoneArray"),
        "survey_route": ("/navigation/survey_route", "nav_msgs/msg/Path"),
        "survey_status": ("/mission/survey_status", "rover_interfaces/msg/SurveyStatus"),
        "ground_anomalies": ("/perception/ground_anomalies", "rover_interfaces/msg/GroundAnomalyArray"),
    }
    for key, (name, message_type) in required_survey_topics.items():
        require(
            topics["topics"][key]["name"] == name
            and topics["topics"][key]["type"] == message_type,
            f"survey topic contract drift: {key}",
        )
    require(
        topics["navigation"]["survey_action"] == "rover_interfaces/action/SurveyArea",
        "SurveyArea action contract drift",
    )
    require(
        topics["survey_policy"]["forbidden_inference"]
        == "no_indication_or_rover_traversal_means_safe_or_cleared",
        "survey safety terminology drift",
    )
    require(
        topics["topics"]["map_3d"]["availability"] == "core_3d_mapping",
        "3D mapping must remain core",
    )
    require(
        topics["topics"]["colorized_points"]
        == {
            "name": "/perception/lidar/colorized_points",
            "type": "sensor_msgs/msg/PointCloud2",
            "frame": "map",
            "qos": "sensor_stream",
            "availability": "core_minimum_front_camera_colorization",
            "purpose": "colorized_3d_map_view_points_outside_camera_fov_may_remain_uncolored",
        },
        "minimum front-camera colorized point-cloud contract drift",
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
    require(
        topics["namespace_policy"]
        == {
            "canonical_topics": "global_absolute",
            "launch_namespace_argument": "forbidden",
            "developer_isolation": "ROS_DOMAIN_ID_and_GZ_PARTITION",
        },
        "namespace/isolation policy drift",
    )
    require(
        topics["control_chain"]["humble_collision_monitor_stale_source_policy"]
        == "ignore_source_fail_open"
        and topics["control_chain"][
            "required_downstream_lidar_freshness_interlock_owner"
        ]
        == "rover_vehicle",
        "Humble stale-source safety boundary drift",
    )
    participant_index = cyclone_root.find(
        ".//cdds:Discovery/cdds:ParticipantIndex", cyclone_ns
    )
    max_auto_participant_index = cyclone_root.find(
        ".//cdds:Discovery/cdds:MaxAutoParticipantIndex", cyclone_ns
    )
    require(
        participant_index is not None and participant_index.text == "auto",
        "CycloneDDS ParticipantIndex must remain auto",
    )
    require(
        max_auto_participant_index is not None
        and int(max_auto_participant_index.text) >= 16,
        "CycloneDDS participant range is too small for the multi-process Nav2 graph",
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
    require(
        'LaunchConfiguration("namespace")' not in launch_text
        and 'DeclareLaunchArgument("namespace"' not in launch_text
        and "namespace=namespace" not in launch_text,
        "safe launch must not expose unsupported ROS namespace behavior",
    )
    require(
        'context.launch_configurations.get("namespace", "")' in launch_text
        and "ROS namespace is unsupported" in launch_text,
        "safe launch must fail fast on silently injected namespace arguments",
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
    sandbox_polygon = [
        coordinate
        for point in sandbox["base_envelope"]["collision_monitor_polygon_xy_m"]
        for coordinate in point
    ]
    require(
        sandbox["status"] == "simulation_only"
        and sandbox["evidence_source"]
        == "generic_software_sandbox_not_bom_cad_or_measurement",
        "sandbox dimensions must remain explicitly non-physical",
    )
    envelope = sandbox["base_envelope"]
    tracked = sandbox["tracked_base"]
    track = tracked["track"]
    chassis = tracked["chassis"]

    def close(a: float, b: float) -> bool:
        return abs(a - b) < 1e-9

    require(
        close(track["length_m"], envelope["length_m"])
        and close(track["separation_m"] / 2 + track["width_m"] / 2, envelope["width_m"] / 2),
        "tracked base no longer fills the sandbox envelope",
    )
    require(
        close(tracked["base_link_height_above_ground_m"], track["height_m"] / 2),
        "base_link must sit at the track centerline height",
    )
    require(
        chassis["width_m"] <= track["separation_m"] - track["width_m"] + 1e-9
        and chassis["length_m"] <= track["length_m"] + 1e-9,
        "chassis must fit between the tracks",
    )
    frames = load_yaml(ROOT / "compatibility" / "frames.yaml")
    require(
        set(sandbox["sensor_mounts"]) | set(frames["structural_frames"])
        == set(frames["tree"]["base_link"]["children"]),
        "sensor mounts/structural frames drifted from compatibility/frames.yaml",
    )
    require(
        collision["SandboxStop"]["points"] == sandbox_polygon,
        "Collision Monitor sandbox polygon drifted from the single dimensions source",
    )

    print(
        "validated ROS contract 1.3.0 command/survey/color-map authority, global namespace and "
        "Humble stale-source boundary; MQTT registry 1.1.0 / payload schema 1.0.0"
    )


if __name__ == "__main__":
    main()
