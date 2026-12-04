#!/usr/bin/env python3
"""One-command simulation bringup: Fortress world, rover description and spawn.

R2: world + single rover entity + /clock + static TF on sim time.
R3: simulated LiDAR/IMU/GNSS/front camera via the bridge and the synthetic
ground detector. R4: rover_vehicle (watchdog + Gazebo track adapter) consuming
the final /cmd_vel. R5: sim IMU covariance adapter and the local EKF, the sole
odom -> base_link publisher (/localization/odometry). R6: GLIM 3D map and the
2D/2.5D products. R8: navigation:=true adds the canonical safe Nav2 chain
(safe_navigation.launch.py with config/nav2_simulation.yaml); then
collision_monitor is the only /cmd_vel publisher and operator teleop goes to
/cmd_vel_teleop. rviz:=true opens the manual-check view (rviz/sim.rviz).
R15: colorized_points:=true adds the AI front-camera RGB-LiDAR colorizer
(rover_perception colorized_points.launch.py, /perception/lidar/colorized_points
in map); off by default because it costs CPU (~150 ms per scan, EXP_FUSION_001).
R11: detections:=true adds the AI front-camera detector (rover_perception
detections.launch.py, /perception/detections); off by default. It starts only when
onnxruntime is importable and the model card's ONNX file exists under
$IKA_DATA_ROOT (ai/tools/fetch_models.sh); otherwise the simulation still starts
and the launch log says why the detector did not (ADR 2026-11-24 "R11/R15 Algılama").
"""

import importlib.util
import os
import tempfile

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    LogInfo,
    OpaqueFunction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import EnvironmentVariable, LaunchConfiguration
from launch_ros.actions import Node
import yaml

WORLD_NAME = "ika_survey_field"
# Drop clearance above the resting height so the tracks settle onto the ground.
SPAWN_DROP_M = 0.02


def detections(context):
    """R11: the detector only with onnxruntime and a model file; never blocks the simulation."""
    if LaunchConfiguration("detections").perform(context).lower() not in ("true", "1"):
        return []
    launch_file = os.path.join(get_package_share_directory("rover_perception"), "launch", "detections.launch.py")
    model = LaunchConfiguration("detections_model").perform(context)
    skip = "detections:=true but the detector is NOT started: {}. The simulation runs without /perception/detections."
    if importlib.util.find_spec("onnxruntime") is None:
        return [LogInfo(msg=skip.format("onnxruntime is not installed in this image (docker/Dockerfile.sim)"))]
    spec = importlib.util.spec_from_file_location("rover_perception_detections_launch", launch_file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # model -> (card, ONNX path under the data root): rover_perception's table
    if model not in module.MODELS:
        return [LogInfo(msg=skip.format(f"detections_model:={model} unknown; choose one of {sorted(module.MODELS)}"))]
    data_root = os.environ.get("IKA_DATA_ROOT", os.path.expanduser("~/ika_data"))
    onnx = os.path.join(data_root, *module.MODELS[model][1])
    if not os.path.isfile(onnx):
        return [LogInfo(msg=skip.format(f"model file {onnx} missing; run `bash ai/tools/fetch_models.sh` "
                                        "(ai/models/README.md)"))]
    return [IncludeLaunchDescription(PythonLaunchDescriptionSource(launch_file),
                                     launch_arguments={"model": model, "use_sim_time": "true"}.items())]


def r17_camera_bridge(context):
    """R17 (simulation only): bridge the extra rig cameras to the private /sim/r17/cam/<name>/image topics."""
    rig = LaunchConfiguration("camera_rig").perform(context)
    if not rig:
        return []
    with open(rig, encoding="utf-8") as stream:
        cameras = yaml.safe_load(stream)["cameras"]
    entries = [
        {
            "ros_topic_name": f"/sim/r17/cam/{c['name']}/image",
            "gz_topic_name": f"/ika/r17/{c['name']}/image",
            "ros_type_name": "sensor_msgs/msg/Image",
            "gz_type_name": "ignition.msgs.Image",
            "direction": "GZ_TO_ROS",
        }
        for c in cameras
    ]
    out = os.path.join(tempfile.mkdtemp(prefix="ika_r17_bridge_"), "bridge.yaml")
    with open(out, "w", encoding="utf-8") as stream:
        yaml.safe_dump(entries, stream, sort_keys=False)
    return [
        LogInfo(msg=f"R17 camera rig: {len(entries)} simulation-only cameras on /sim/r17/cam/*"),
        Node(
            package="ros_gz_bridge",
            executable="parameter_bridge",
            name="r17_camera_bridge",
            output="screen",
            parameters=[{"config_file": out, "use_sim_time": True}],
        ),
    ]


def spawn_rover(context):
    dims_file = os.path.join(
        get_package_share_directory("rover_description"), "config", "sandbox_dimensions.yaml"
    )
    with open(dims_file, encoding="utf-8") as stream:
        dims = yaml.safe_load(stream)
    rest_z = dims["tracked_base"]["base_link_height_above_ground_m"]

    return [
        Node(
            package="ros_gz_sim",
            executable="create",
            name="spawn_rover",
            output="screen",
            arguments=[
                "-world", WORLD_NAME,
                "-topic", "robot_description",
                "-name", LaunchConfiguration("rover_name").perform(context),
                "-x", LaunchConfiguration("x").perform(context),
                "-y", LaunchConfiguration("y").perform(context),
                "-z", str(float(LaunchConfiguration("z").perform(context)) + rest_z + SPAWN_DROP_M),
                "-Y", LaunchConfiguration("yaw").perform(context),
            ],
        )
    ]


def generate_launch_description():
    sim_share = get_package_share_directory("rover_simulation")
    description_share = get_package_share_directory("rover_description")
    localization_share = get_package_share_directory("rover_localization")
    navigation_share = get_package_share_directory("rover_navigation")

    return LaunchDescription(
        [
            DeclareLaunchArgument("headless", default_value="false"),
            DeclareLaunchArgument(
                "rviz", default_value="false", description="Open RViz with rviz/sim.rviz."
            ),
            DeclareLaunchArgument(
                "world", default_value=os.path.join(sim_share, "worlds", f"{WORLD_NAME}.sdf")
            ),
            DeclareLaunchArgument(
                "rover_name",
                # No default: a missing ROVER_ID fails instead of colliding with another profile.
                default_value=EnvironmentVariable("ROVER_ID"),
                description="Gazebo entity name; comes from the runtime profile ROVER_ID.",
            ),
            DeclareLaunchArgument(
                "targets_file",
                default_value=os.path.join(sim_share, "config", "synthetic_ground_targets.yaml"),
                description="Test-only inert target scenario for the synthetic detector.",
            ),
            DeclareLaunchArgument(
                "navigation",
                default_value="false",
                description="R8: start the safe Nav2 chain (Nav2 -> twist_mux -> smoother -> Collision Monitor -> /cmd_vel).",
            ),
            DeclareLaunchArgument(
                "colorized_points",
                default_value="false",
                description="R15: start the front-camera RGB-LiDAR colorizer (rover_perception).",
            ),
            DeclareLaunchArgument(
                "detections",
                default_value="false",
                description="R11: start the front-camera detector (rover_perception; needs onnxruntime and the "
                            "ONNX file from ai/tools/fetch_models.sh, else skipped with a message).",
            ),
            DeclareLaunchArgument(
                "detections_model",
                default_value="finetuned",
                description="R11: detector model card, finetuned | zeroshot (rover_perception detections.launch.py).",
            ),
            DeclareLaunchArgument(
                "lidar_fault_gate",
                default_value="false",
                description="R12 test hook: suspendable LiDAR (rover_simulation sim_sensor_fault_gate.py).",
            ),
            DeclareLaunchArgument(
                "camera_rig",
                default_value="",
                description="R17 (simulation only): rig file from rover_colorization r17_rig_renders.py; adds "
                            "camera render sensors and bridges them to /sim/r17/cam/*. Empty = none.",
            ),
            DeclareLaunchArgument("x", default_value="0.0"),
            DeclareLaunchArgument("y", default_value="0.0"),
            DeclareLaunchArgument(
                "z", default_value="0.0",
                description="R16: ground height under the spawn pose (e.g. on the rough-terrain plateau).",
            ),
            DeclareLaunchArgument("yaw", default_value="0.0"),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(sim_share, "launch", "world.launch.py")
                ),
                launch_arguments={
                    "world": LaunchConfiguration("world"),
                    "headless": LaunchConfiguration("headless"),
                    "targets_file": LaunchConfiguration("targets_file"),
                    "lidar_fault_gate": LaunchConfiguration("lidar_fault_gate"),
                }.items(),
            ),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(description_share, "launch", "description.launch.py")
                ),
                launch_arguments={"use_sim_time": "true", "camera_rig": LaunchConfiguration("camera_rig")}.items(),
            ),
            OpaqueFunction(function=spawn_rover),
            OpaqueFunction(function=r17_camera_bridge),
            Node(
                package="rover_vehicle",
                executable="rover_vehicle_node.py",
                name="rover_vehicle",
                output="screen",
                parameters=[
                    {
                        "use_sim_time": True,
                        "adapter": "gazebo",
                        "vehicle_model_file": os.path.join(
                            description_share, "config", "vehicle_model.yaml"
                        ),
                        "dimensions_file": os.path.join(
                            description_share, "config", "sandbox_dimensions.yaml"
                        ),
                    }
                ],
            ),
            Node(
                package="rover_simulation",
                executable="sim_imu_adapter.py",
                name="sim_imu_adapter",
                output="screen",
                parameters=[
                    {
                        "use_sim_time": True,
                        "sensor_models_file": os.path.join(
                            description_share, "config", "sensor_models.yaml"
                        ),
                    }
                ],
            ),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(localization_share, "launch", "local_ekf.launch.py")
                ),
                launch_arguments={"use_sim_time": "true"}.items(),
            ),
            # R6: core 3D LiDAR-inertial mapping (GLIM + lio_map_bridge owns map -> odom)
            # and the level /sensors/lidar/scan projection. Gazebo clouds share one
            # stamp, hence lidar_timing frame.
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(navigation_share, "launch", "lio_mapping.launch.py")
                ),
                launch_arguments={"use_sim_time": "true", "lidar_timing": "frame"}.items(),
            ),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(navigation_share, "launch", "scan_projection.launch.py")
                ),
                launch_arguments={"use_sim_time": "true"}.items(),
            ),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(navigation_share, "launch", "safe_navigation.launch.py")
                ),
                launch_arguments={
                    "use_sim_time": "true",
                    "params_file": os.path.join(navigation_share, "config", "nav2_simulation.yaml"),
                }.items(),
                condition=IfCondition(LaunchConfiguration("navigation")),
            ),
            # R13: SurveyArea orchestrator on top of the Nav2 chain.
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(get_package_share_directory("rover_survey"), "launch", "survey.launch.py")
                ),
                launch_arguments={"use_sim_time": "true", "anomaly_baseline": "true"}.items(),
                condition=IfCondition(LaunchConfiguration("navigation")),
            ),
            # R14: suspected-hazard zones -> Nav2 keep-out mask.
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(get_package_share_directory("rover_hazard"), "launch", "hazard.launch.py")
                ),
                launch_arguments={"use_sim_time": "true"}.items(),
                condition=IfCondition(LaunchConfiguration("navigation")),
            ),
            # R15: core minimum front-camera colorized 3D output (AI node, simulation TF/intrinsics,
            # not calibration). The rover_perception scripts put their own install directory on
            # sys.path, so they start under `colcon build --symlink-install` (AI-BRINGUP-001,
            # 2026-11-26; EXP_COLOR_001 r15c1 had needed a launch-side PYTHONPATH).
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(get_package_share_directory("rover_perception"), "launch",
                                 "colorized_points.launch.py")
                ),
                launch_arguments={"use_sim_time": "true"}.items(),
                condition=IfCondition(LaunchConfiguration("colorized_points")),
            ),
            OpaqueFunction(function=detections),
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
                output="log",
                condition=IfCondition(LaunchConfiguration("rviz")),
                arguments=["-d", os.path.join(get_package_share_directory("rover_bringup"), "rviz", "sim.rviz")],
                parameters=[{"use_sim_time": True}],
            ),
            Node(
                package="rover_simulation",
                executable="synthetic_ground_detector.py",
                name="synthetic_ground_detector",
                output="screen",
                parameters=[
                    {
                        "use_sim_time": True,
                        "targets_file": LaunchConfiguration("targets_file"),
                        "dimensions_file": os.path.join(
                            description_share, "config", "sandbox_dimensions.yaml"
                        ),
                    }
                ],
            ),
        ]
    )
