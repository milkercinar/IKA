"""R1 acceptance tests for the canonical simulation-only tracked rover description.

Run inside the Jammy/Humble container after building: colcon test --packages-select rover_description
"""

import math
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

from ament_index_python.packages import get_package_share_directory
import pytest
import xacro
import yaml

SHARE = Path(get_package_share_directory("rover_description"))
XACRO_FILE = SHARE / "urdf" / "ika_rover.urdf.xacro"
DIMS = yaml.safe_load((SHARE / "config" / "sandbox_dimensions.yaml").read_text())
VIS = yaml.safe_load((SHARE / "config" / "visual_assets.yaml").read_text())

SENSOR_FRAMES = ["lidar_link", "imu_link", "gnss_link", "camera_front_link", "ground_detector_link"]
EXPECTED_LINKS = {
    "base_link",
    "left_track",
    "right_track",
    *SENSOR_FRAMES,
    "camera_front_optical_frame",
}
FORBIDDEN_FRAMES = {"camera_left_link", "camera_right_link", "camera_rear_link", "camera_top_link"}
TOL = 1e-9


def build(mappings=None) -> ET.Element:
    doc = xacro.process_file(str(XACRO_FILE), mappings=mappings or {})
    return ET.fromstring(doc.toxml())


@pytest.fixture(scope="module")
def robot() -> ET.Element:
    return build()


def floats(text: str) -> list[float]:
    return [float(value) for value in text.split()]


def joint_by_child(robot: ET.Element) -> dict[str, ET.Element]:
    return {joint.find("child").get("link"): joint for joint in robot.findall("joint")}


def test_dimensions_are_simulation_only():
    assert DIMS["status"] == "simulation_only"
    # Only the owner-reported outer envelope is evidence; the rest stays placeholder.
    assert DIMS["evidence_source"] == "owner_reported_as_is_envelope_plus_simulation_placeholders"
    assert DIMS["as_is_measurements"]["method"].endswith("TBD")


def test_check_urdf_accepts_model(robot, tmp_path):
    urdf = tmp_path / "ika_rover.urdf"
    urdf.write_text(ET.tostring(robot, encoding="unicode"))
    result = subprocess.run(["check_urdf", str(urdf)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


def test_exact_canonical_links(robot):
    links = {link.get("name") for link in robot.findall("link")}
    assert links == EXPECTED_LINKS
    assert not links & FORBIDDEN_FRAMES


def test_single_tree_rooted_at_base_link(robot):
    children = joint_by_child(robot)
    for link in EXPECTED_LINKS - {"base_link"}:
        node, hops = link, 0
        while node != "base_link":
            node = children[node].find("parent").get("link")
            hops += 1
            assert hops < 10, f"{link} does not reach base_link"
    assert "base_link" not in children


def test_tracked_base_has_no_moving_joints(robot):
    assert {joint.get("type") for joint in robot.findall("joint")} == {"fixed"}


def test_optical_frame_follows_ros_convention(robot):
    joint = joint_by_child(robot)["camera_front_optical_frame"]
    assert joint.find("parent").get("link") == "camera_front_link"
    roll, pitch, yaw = floats(joint.find("origin").get("rpy"))
    assert math.isclose(roll, -math.pi / 2) and pitch == 0 and math.isclose(yaw, -math.pi / 2)


def test_sensor_mounts_come_from_single_source(robot):
    children = joint_by_child(robot)
    for frame in SENSOR_FRAMES:
        origin = children[frame].find("origin")
        assert floats(origin.get("xyz")) == pytest.approx(DIMS["sensor_mounts"][frame]["xyz"])
        assert floats(origin.get("rpy")) == pytest.approx(DIMS["sensor_mounts"][frame]["rpy"])


def test_track_geometry_matches_envelope(robot):
    envelope = DIMS["base_envelope"]
    tb = DIMS["tracked_base"]
    track = tb["track"]
    radius = track["height_m"] / 2
    children = joint_by_child(robot)

    for side, sign in (("left_track", 1), ("right_track", -1)):
        _, y, z = floats(children[side].find("origin").get("xyz"))
        assert y == pytest.approx(sign * track["separation_m"] / 2)
        assert z == pytest.approx(0.0)
        link = robot.find(f"link[@name='{side}']")
        belt = link.find(f"collision[@name='{side}_belt_collision']/geometry/box")
        length, width, height = floats(belt.get("size"))
        assert length + 2 * radius == pytest.approx(track["length_m"])
        assert (width, height) == pytest.approx((track["width_m"], track["height_m"]))
        rollers = link.findall("collision/geometry/cylinder")
        assert len(rollers) == 2
        assert [float(r.get("radius")) for r in rollers] == pytest.approx([radius, radius])

    assert track["length_m"] == pytest.approx(envelope["length_m"])
    outer_half_width = track["separation_m"] / 2 + track["width_m"] / 2
    assert outer_half_width == pytest.approx(envelope["width_m"] / 2)
    assert tb["base_link_height_above_ground_m"] == pytest.approx(radius)
    # Nav2 footprint: the measured hull, plus the front module ahead of it.
    footprint = envelope["navigation_footprint_xy_m"]
    assert min(x for x, _ in footprint) == pytest.approx(-envelope["length_m"] / 2)
    assert max(abs(y) for _, y in footprint) == pytest.approx(envelope["width_m"] / 2)
    assert max(x for x, _ in footprint) == pytest.approx(DIMS["sensor_mounts"]["ground_detector_link"]["xyz"][0] + 0.1)


def test_zones_reach_past_the_scan_self_filter_box():
    """lidar_self_filter drops every return inside the own-body box, so a zone
    inside it could never see a point (R8 finding). The front stop zone must
    also start beyond the footprint's turning circle, so turning in place
    (always allowed by rover_vehicle) cannot sweep into a point it holds."""
    envelope = DIMS["base_envelope"]
    # Same box as rover_navigation scan_projection.launch.py.
    front = max(envelope["length_m"] / 2, DIMS["sensor_mounts"]["ground_detector_link"]["xyz"][0] + 0.1) + 0.05
    rear = -envelope["length_m"] / 2 - 0.05
    side = envelope["width_m"] / 2 + 0.05
    footprint = envelope["navigation_footprint_xy_m"]
    turning_radius = max(math.hypot(x, y) for x, y in footprint)
    stop = envelope["front_stop_zone_xy_m"]
    assert max(x for x, _ in stop) > front > turning_radius
    assert min(y for _, y in stop) < -side and max(y for _, y in stop) > side
    slow = envelope["collision_monitor_slowdown_polygon_xy_m"]
    assert max(x for x, _ in slow) > max(x for x, _ in stop)
    assert min(x for x, _ in slow) < rear
    assert min(y for _, y in slow) < -side and max(y for _, y in slow) > side
    assert all(min(x for x, _ in slow) < x < max(x for x, _ in slow) for x, _ in footprint)

def test_chassis_fits_between_tracks(robot):
    tb = DIMS["tracked_base"]
    inner_gap = tb["track"]["separation_m"] - tb["track"]["width_m"]
    assert tb["chassis"]["width_m"] <= inner_gap + TOL
    assert tb["chassis"]["length_m"] <= tb["track"]["length_m"] + TOL
    box = robot.find("link[@name='base_link']/collision/geometry/box")
    assert floats(box.get("size")) == pytest.approx(
        [tb["chassis"]["length_m"], tb["chassis"]["width_m"], tb["chassis"]["height_m"]]
    )


def test_model_stays_inside_envelope_height(robot):
    tb = DIMS["tracked_base"]
    marker = VIS["sensor_markers"]["lidar"]
    pitch = DIMS["sensor_mounts"]["lidar_link"]["rpy"][1]
    lidar_extent_up = abs(math.cos(pitch)) * marker["height"] / 2 + abs(math.sin(pitch)) * marker["radius"]
    lidar_top = tb["base_link_height_above_ground_m"] + DIMS["sensor_mounts"]["lidar_link"]["xyz"][2] + lidar_extent_up
    assert lidar_top <= DIMS["base_envelope"]["height_m"] + TOL


def test_envelope_copies_as_is_measurements():
    measured = DIMS["as_is_measurements"]
    envelope = DIMS["base_envelope"]
    chassis = DIMS["tracked_base"]["chassis"]
    assert envelope["length_m"] == pytest.approx(measured["overall_length_m"])
    assert envelope["width_m"] == pytest.approx(measured["overall_width_m"])
    assert envelope["hull_height_m"] == pytest.approx(measured["hull_top_above_track_bottom_m"])
    assert chassis["ground_clearance_m"] + chassis["height_m"] == pytest.approx(envelope["hull_height_m"])


def test_body_links_have_positive_inertia(robot):
    for name in ("base_link", "left_track", "right_track"):
        inertial = robot.find(f"link[@name='{name}']/inertial")
        assert float(inertial.find("mass").get("value")) > 0
        inertia = inertial.find("inertia")
        assert all(float(inertia.get(axis)) > 0 for axis in ("ixx", "iyy", "izz"))


def test_track_links_survive_sdf_conversion(robot):
    preserved = {
        gazebo.get("reference")
        for gazebo in robot.findall("gazebo")
        if gazebo.findtext("preserveFixedJoint") == "true"
    }
    assert preserved == {"left_track_joint", "right_track_joint"}


def test_primitive_mode_uses_no_meshes(robot):
    assert VIS["mode"] == "primitive"
    assert robot.findall(".//mesh") == []


def test_cad_mesh_mode_swaps_visual_only(tmp_path):
    cad = dict(VIS)
    cad["mode"] = "cad_mesh"
    cad["meshes"] = dict(VIS["meshes"])
    cad["meshes"]["base_link"] = {
        "uri": "package://rover_description/meshes/example_chassis.dae",
        "xyz": [0.1, 0.0, 0.0],
        "rpy": [0.0, 0.0, 0.0],
        "scale": [0.001, 0.001, 0.001],
    }
    visual_file = tmp_path / "visual_cad.yaml"
    visual_file.write_text(yaml.safe_dump(cad))
    robot = build({"visual_file": str(visual_file)})

    base = robot.find("link[@name='base_link']")
    meshes = base.findall("visual/geometry/mesh")
    assert [mesh.get("filename") for mesh in meshes] == [cad["meshes"]["base_link"]["uri"]]
    assert base.find("collision/geometry/box") is not None
    assert robot.find("link[@name='left_track']/visual/geometry/mesh") is None
    assert {link.get("name") for link in robot.findall("link")} == EXPECTED_LINKS
