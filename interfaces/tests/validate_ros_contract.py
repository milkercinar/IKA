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
NAV2_CONFIG = ROOT / "ros2_ws" / "src" / "rover_navigation" / "config" / "nav2_simulation.yaml"
SIM_LAUNCH = ROOT / "ros2_ws" / "src" / "rover_bringup" / "launch" / "sim.launch.py"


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

    require(topics["contract_version"] == "1.6.0", "ROS contract must be 1.6.0")
    require(
        topics["contract_version"] == versions["ros_contract_version"],
        "versions.yaml ROS contract drift",
    )
    require(
        mqtt["contract_version"] == versions["mqtt_contract_version"] == "1.2.0"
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

    # ROS 1.6.0 (ADR 2026-12-06): R17 hemisphere cameras left/right, same pattern as the front camera.
    for side in ("left", "right"):
        for key, leaf, message_type in (("image", "image_raw", "Image"), ("info", "camera_info", "CameraInfo")):
            spec = topics["topics"][f"camera_{side}_{key}"]
            require(
                spec["name"] == f"/sensors/camera/{side}/{leaf}"
                and spec["type"] == f"sensor_msgs/msg/{message_type}"
                and spec["frame"] == f"camera_{side}_optical_frame"
                and spec["qos"] == "sensor_stream",
                f"hemisphere camera topic contract drift: camera_{side}_{key}",
            )
    camera_ids = sorted(
        spec["name"].split("/")[3] for spec in topics["topics"].values() if spec["name"].startswith("/sensors/camera/")
    )
    require(camera_ids == ["front", "front", "left", "left", "right", "right"], "camera ids must be front/left/right only")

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
            "private_namespaces": {
                "/sim": "simulation_only_test_and_gazebo_adapter_channels",
                "/glim_ros": "glim_internals_including_remapped_tf_consumed_only_by_lio_map_bridge",
                "/lidar_self_filter": "own_body_removed_lidar_cloud_consumed_only_by_pointcloud_to_laserscan",
                "/rover_hazard": "keepout_mask_and_costmap_filter_info_derived_from_hazard_zones_consumed_only_by_nav2_keepout_filter",
                "/rover_survey": "transit_cost_mask_and_costmap_filter_info_derived_from_survey_evidence_consumed_only_by_nav2_global_costmap_filter",
                "/rover_map_archive": "restored_per_mission_map_archive_for_review_in_the_archived_session_map_frame_never_live_mapping",
            },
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
        for point in sandbox["base_envelope"]["collision_monitor_slowdown_polygon_xy_m"]
        for coordinate in point
    ]
    require(
        sandbox["status"] == "simulation_only"
        and sandbox["evidence_source"]
        == "owner_reported_as_is_envelope_plus_simulation_placeholders"
        and sandbox["as_is_measurements"]["method"].endswith("TBD")
        and sandbox["base_envelope"]["length_m"] == sandbox["as_is_measurements"]["overall_length_m"]
        and sandbox["base_envelope"]["width_m"] == sandbox["as_is_measurements"]["overall_width_m"],
        "sandbox dimensions must stay simulation-only; only the owner-reported envelope is evidence",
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
        set(sandbox["sensor_mounts"]) | set(frames["structural_frames"]) | set(frames["navigation_frames"])
        == set(frames["tree"]["base_link"]["children"]),
        "sensor mounts/structural/navigation frames drifted from compatibility/frames.yaml",
    )
    require(
        frames["tree"]["lidar_link"]["children"] == ["camera_left_link", "camera_right_link"]
        and frames["tree"]["camera_left_link"]["child"] == "camera_left_optical_frame"
        and frames["tree"]["camera_right_link"]["child"] == "camera_right_optical_frame"
        and not {"camera_left_link", "camera_right_link"} & set(frames["forbidden_current_frames"])
        and frames["ownership"]["hemisphere_camera_static_transforms"]
        == "rover_colorization_from_hemisphere_calibration_file",
        "hemisphere camera frames must hang from lidar_link with calibration-file transforms (ROS 1.6.0)",
    )
    # ROS 1.5.0 (ADR 2026-12-01): Nav2 works in the level base_footprint, published only by
    # base_footprint_publisher from the local EKF orientation, in every mode (the EKF launch).
    nav2_text = (ROOT / "ros2_ws" / "src" / "rover_navigation" / "config" / "nav2_simulation.yaml").read_text(encoding="utf-8")
    ekf_launch = (ROOT / "ros2_ws" / "src" / "rover_localization" / "launch" / "local_ekf.launch.py").read_text(encoding="utf-8")
    require(
        frames["navigation_frames"] == ["base_footprint"]
        and frames["ownership"]["base_link_to_base_footprint"]["all_modes"] == "base_footprint_publisher"
        and '"base_footprint_publisher.py"' in ekf_launch
        and "robot_base_frame: base_link" not in nav2_text and nav2_text.count("robot_base_frame: base_footprint") == 4,
        "base_footprint must be Nav2's robot_base_frame and come only from base_footprint_publisher",
    )

    # R3 simulation sensors: placeholders stay labeled, the world georeference
    # copy matches its single source and the bridge only uses contract names.
    sensor_models = load_yaml(ROOT / "config" / "simulation" / "sensor_models.yaml")
    require(
        sensor_models["status"] == "simulation_only"
        and sensor_models["evidence_source"] == "generic_sandbox_plus_candidate_datasheet_lidar",
        "sensor model parameters must remain explicitly simulation-only",
    )
    # The LiDAR profile follows a candidate datasheet, never a selected/received
    # device: it must name its source and must not claim calibration.
    lidar_model = sensor_models["lidar"]
    require(
        lidar_model["evidence"]["state"] == "candidate_datasheet_not_selected_or_calibrated"
        and lidar_model["evidence"]["source_url"].startswith("https://")
        and lidar_model["vertical"]["samples"] == lidar_model["evidence"]["channels"],
        "sim LiDAR profile must trace to a candidate datasheet and stay uncalibrated",
    )
    vehicle_model = load_yaml(ROOT / "config" / "simulation" / "vehicle_model.yaml")
    require(
        vehicle_model["status"] == "simulation_only"
        and vehicle_model["evidence_source"] == "generic_software_sandbox_not_datasheet_or_measurement"
        and vehicle_model["watchdog"]["command_timeout_s"] > 0,
        "vehicle model must stay simulation-only with a positive command watchdog",
    )
    dockerfile = (ROOT / "docker" / "Dockerfile.sim").read_text(encoding="utf-8")
    require(
        "dart/constraint/ContactSurface.hpp - found" in dockerfile
        and "ignition-physics5-dartsim-plugin" in dockerfile,
        "sim image must keep the contact-surface DART build needed for tracked physics",
    )
    world = ET.parse(
        ROOT / "ros2_ws" / "src" / "rover_simulation" / "worlds" / "ika_survey_field.sdf"
    ).getroot()
    spherical = world.find("world/spherical_coordinates")
    origin = sensor_models["gnss"]["world_origin"]
    require(
        spherical is not None
        and float(spherical.findtext("latitude_deg")) == origin["latitude_deg"]
        and float(spherical.findtext("longitude_deg")) == origin["longitude_deg"]
        and float(spherical.findtext("elevation")) == origin["elevation_m"]
        and float(spherical.findtext("heading_deg")) == origin["heading_deg"],
        "world spherical_coordinates drifted from sensor_models.yaml gnss.world_origin",
    )
    contract_names = {spec["name"] for spec in topics["topics"].values()} | {"/clock"}
    bridge = load_yaml(ROOT / "ros2_ws" / "src" / "rover_simulation" / "config" / "gz_bridge.yaml")
    for entry in bridge:
        ros_name = entry["ros_topic_name"]
        require(
            ros_name in contract_names or ros_name.startswith("/sim/"),
            f"simulation bridge publishes non-contract ROS topic {ros_name}",
        )
    targets = load_yaml(
        ROOT / "ros2_ws" / "src" / "rover_simulation" / "config" / "synthetic_ground_targets.yaml"
    )
    require(
        targets["status"] == "simulation_only_test_ground_truth",
        "synthetic target scenario must stay labeled as test-only ground truth",
    )
    # R5 local EKF: sole odom -> base_link owner on contract inputs; integrated
    # odometry pose and absolute IMU yaw are never fused (ADR 2026-10-28).
    ekf = load_yaml(ROOT / "ros2_ws" / "src" / "rover_localization" / "config" / "local_ekf.yaml")
    ekf = ekf["local_ekf"]["ros__parameters"]
    localization = topics["topics"]["localization_odometry"]
    require(
        frames["ownership"]["odom_to_base_link"]["all_modes"] == localization["tf_owner"]
        == "robot_localization_local_ekf"
        and ekf["publish_tf"] is True
        and (ekf["world_frame"], ekf["odom_frame"], ekf["base_link_frame"])
        == (localization["frame"], "odom", localization["child_frame"])
        and ekf["odom0"] == topics["topics"]["wheel_odometry"]["name"]
        and ekf["imu0"] == topics["topics"]["imu_data"]["name"]
        and not any(ekf["odom0_config"][:6])
        and not ekf["imu0_config"][5],
        "local EKF drifted from odom -> base_link ownership or its contract inputs",
    )
    require(
        collision["SandboxSlowdown"]["points"] == sandbox_polygon,
        "Collision Monitor sandbox polygon drifted from the single dimensions source",
    )
    # R8 ek (ADR 2026-11-11): Humble stop zones block backing away, so Collision
    # Monitor only slows; the hard stop is rover_vehicle's direction-aware front gate.
    require(
        all(collision[name]["action_type"] != "stop" for name in collision["polygons"])
        and "front_stop_min_points" in load_yaml(ROOT / "config" / "simulation" / "vehicle_model.yaml")["interlocks"]
        and "front_stop_zone_xy_m" in sandbox["base_envelope"],
        "Collision Monitor must not use stop zones; rover_vehicle front gate must be configured",
    )

    # R8 (ADR 2026-11-11): project Nav2 parameters. Footprint copied from the
    # dimensions source; inputs are contract topics; no Nav2 path that consumes
    # /cmd_vel_teleop (assisted_teleop); sim bringup passes this file explicitly.
    nav2_text = NAV2_CONFIG.read_text(encoding="utf-8")
    nav2 = yaml.safe_load(nav2_text)
    footprint = str(
        [[float(c) for c in point] for point in sandbox["base_envelope"]["navigation_footprint_xy_m"]]
    )
    for costmap in ("local_costmap", "global_costmap"):
        params = nav2[costmap][costmap]["ros__parameters"]
        require(
            str(yaml.safe_load(params["footprint"])) == footprint,
            f"{costmap} footprint drifted from navigation_footprint_xy_m",
        )
        require(
            params["obstacle_layer"]["scan"]["topic"] == topics["topics"]["lidar_scan_2d"]["name"]
            and params["obstacle_layer"]["scan"]["inf_is_valid"] is False,
            f"{costmap} obstacle source must be the contract scan without clearing on inf (blind zone)",
        )
    local_params = nav2["local_costmap"]["local_costmap"]["ros__parameters"]
    require(
        "traversability_layer" in local_params["plugins"]
        and local_params["traversability_layer"]["map_topic"] == topics["topics"]["traversability"]["name"],
        "local costmap must remember the mapped area behind the rover (traversability layer)",
    )
    vehicle_gate = load_yaml(ROOT / "config" / "simulation" / "vehicle_model.yaml")["interlocks"]
    vehicle_source = (ROOT / "ros2_ws" / "src" / "rover_vehicle" / "scripts" / "rover_vehicle_node.py").read_text(encoding="utf-8")
    require(
        "map_gate" in vehicle_gate and f'"{topics["topics"]["traversability"]["name"]}"' in vehicle_source,
        "rover_vehicle must check reversing/turning against the contract traversability grid",
    )
    global_params = nav2["global_costmap"]["global_costmap"]["ros__parameters"]
    require(
        global_params["global_frame"] == "map"
        and global_params["traversability_layer"]["map_topic"] == topics["topics"]["traversability"]["name"],
        "global costmap must plan in map on the contract traversability grid",
    )
    require(
        nav2["bt_navigator"]["ros__parameters"]["odom_topic"] == topics["topics"]["localization_odometry"]["name"]
        and nav2["velocity_smoother"]["ros__parameters"]["odom_topic"] == topics["topics"]["localization_odometry"]["name"],
        "Nav2 odometry input drifted from /localization/odometry",
    )
    require(
        "assisted_teleop" not in nav2["behavior_server"]["ros__parameters"]["behavior_plugins"],
        "behavior_server must not consume operator teleop (assisted_teleop)",
    )
    require(
        "SIMULATION-ONLY" in nav2_text.splitlines()[0],
        "nav2_simulation.yaml must stay labeled simulation-only",
    )
    sim_launch_text = SIM_LAUNCH.read_text(encoding="utf-8")
    require(
        '"safe_navigation.launch.py"' in sim_launch_text
        and '"nav2_simulation.yaml"' in sim_launch_text
        and "navigation_launch.py" not in sim_launch_text,
        "sim bringup must start Nav2 only through safe_navigation.launch.py with the project params",
    )
    require(
        '"navigation_status_relay.py"' in launch_text
        and topics["topics"]["navigation_status"]["name"] == "/navigation/status",
        "safe launch must provide the contract /navigation/status",
    )

    # R6 (ROS 1.4.0): GLIM LiDAR-inertial mapping. Only lio_map_bridge owns
    # map -> odom; GLIM's own TF stays on its private /glim_ros namespace; the
    # scan is a level base_link projection; producers are named.
    lio_launch = (ROOT / "ros2_ws" / "src" / "rover_navigation" / "launch" / "lio_mapping.launch.py").read_text(encoding="utf-8")
    require(
        frames["ownership"]["map_to_odom"]["mapping_and_slam_localization_modes"] == "lio_map_bridge"
        and frames["mode_rules"]["mapping"]["map_to_odom"] == "lio_map_bridge"
        and frames["mode_rules"]["outdoor_gnss_global"]["lio_map_bridge_tf_publish"] is False,
        "map -> odom must belong to lio_map_bridge in mapping modes and be disabled in GNSS-global mode",
    )
    require(
        frames["mode_rules"]["mapping"]["gnss_role"] == frames["mode_rules"]["slam_localization"]["gnss_role"]
        == "drift_bound_input_to_lio_map_bridge_not_tf_owner_not_georeference"
        and topics["topics"]["gnss_fix"]["consumers"] == ["lio_map_bridge"]
        and '"/sensors/gnss/fix"' in (ROOT / "ros2_ws" / "src" / "rover_navigation" / "scripts" / "lio_map_bridge.py").read_text(encoding="utf-8"),
        "GNSS must only bound GLIM drift inside lio_map_bridge (ROS 1.5.0)",
    )
    require(
        '("/tf", "/glim_ros/tf")' in lio_launch and '("/tf_static", "/glim_ros/tf_static")' in lio_launch
        and "/glim_ros" in topics["namespace_policy"]["private_namespaces"],
        "GLIM TF must stay on the private /glim_ros namespace",
    )
    require(
        topics["topics"]["lidar_scan_2d"]["frame"] == "base_link"
        and topics["topics"]["localization_pose"]["producer"] == "lio_map_bridge"
        and topics["topics"]["map_3d"]["producer"].startswith("map_projection")
        and topics["topics"]["map_2d"]["producer"] == topics["topics"]["traversability"]["producer"] == "map_projection",
        "R6 scan frame or map producer drifted",
    )

    print(
        "validated ROS contract 1.6.0 command/survey/color-map/LIO-map/GNSS-bound/base_footprint/hemisphere-camera authority, global namespace and "
        "Humble stale-source boundary; MQTT registry 1.2.0 / payload schema 1.0.0"
    )


if __name__ == "__main__":
    main()
