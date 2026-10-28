"""Static checks of the local EKF parameters against the frozen contract."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import yaml

SHARE = Path(get_package_share_directory("rover_localization"))
PARAMS = yaml.safe_load((SHARE / "config" / "local_ekf.yaml").read_text())["local_ekf"]["ros__parameters"]
TOPICS = yaml.safe_load((SHARE / "contract" / "topic_contract.yaml").read_text())["topics"]
FRAMES = yaml.safe_load((SHARE / "contract" / "frames.yaml").read_text())

# robot_localization state order.
STATE = ["x", "y", "z", "roll", "pitch", "yaw", "vx", "vy", "vz",
         "vroll", "vpitch", "vyaw", "ax", "ay", "az"]


def fused(config):
    assert len(config) == len(STATE)
    return {name for name, on in zip(STATE, config) if on}


def test_ekf_owns_odom_to_base_link_per_contract():
    assert FRAMES["ownership"]["odom_to_base_link"]["all_modes"] == "robot_localization_local_ekf"
    assert TOPICS["localization_odometry"]["tf_owner"] == "robot_localization_local_ekf"
    assert PARAMS["publish_tf"] is True
    assert (PARAMS["world_frame"], PARAMS["odom_frame"], PARAMS["base_link_frame"]) == (
        TOPICS["localization_odometry"]["frame"],
        "odom",
        TOPICS["localization_odometry"]["child_frame"],
    )


def test_inputs_are_contract_topics():
    assert PARAMS["odom0"] == TOPICS["wheel_odometry"]["name"]
    assert PARAMS["imu0"] == TOPICS["imu_data"]["name"]


def test_track_odometry_fuses_velocities_only():
    assert fused(PARAMS["odom0_config"]) == {"vx", "vy", "vz", "vyaw"}


def test_imu_never_supplies_absolute_yaw():
    imu = fused(PARAMS["imu0_config"])
    assert "yaw" not in imu
    assert {"roll", "pitch", "vyaw"} <= imu
