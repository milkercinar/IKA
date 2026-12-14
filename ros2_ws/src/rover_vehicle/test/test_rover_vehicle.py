"""Unit tests for rover_vehicle (watchdog, LiDAR freshness interlock, front obstacle gate, limits, resume ramp, odometry relay, status); no Gazebo."""

import importlib.util
import math
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from diagnostic_msgs.msg import DiagnosticStatus
from geometry_msgs.msg import Twist
from nav_msgs.msg import OccupancyGrid, Odometry
import numpy as np
import pytest
import rclpy
from rclpy.duration import Duration
from rclpy.parameter import Parameter
from sensor_msgs.msg import Imu, LaserScan
import yaml

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "rover_vehicle_node.py"
spec = importlib.util.spec_from_file_location("rover_vehicle_node", SCRIPT)
vehicle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vehicle)

MODEL_FILE = Path(get_package_share_directory("rover_description")) / "config" / "vehicle_model.yaml"
MODEL = yaml.safe_load(MODEL_FILE.read_text())
DIMENSIONS_FILE = Path(get_package_share_directory("rover_description")) / "config" / "sandbox_dimensions.yaml"
ZONE = yaml.safe_load(DIMENSIONS_FILE.read_text())["base_envelope"]["front_stop_zone_xy_m"]
ZONE_FRONT = max(x for x, _ in ZONE)
ZONE_FOOTPRINT = yaml.safe_load(DIMENSIONS_FILE.read_text())["base_envelope"]["navigation_footprint_xy_m"]


@pytest.fixture
def node():
    rclpy.init()
    instance = vehicle.RoverVehicle(
        parameter_overrides=[
            Parameter("vehicle_model_file", value=str(MODEL_FILE)),
            Parameter("dimensions_file", value=str(DIMENSIONS_FILE)),
        ]
    )
    instance.sent = []
    instance.actuator_pub.publish = instance.sent.append
    set_map(instance)  # observed free ground everywhere unless a test changes it
    imu(instance)  # level and never stale unless a test changes it (R16 tilt guard)
    instance.imu_timeout = 1e9
    yield instance
    instance.destroy_node()
    rclpy.shutdown()


def fresh_scan(node, age_s=0.0, wall_x=None, frame="base_link"):
    """Scan in base_link; wall_x puts a flat wall straight ahead at that distance."""
    msg = LaserScan()
    msg.header.frame_id = frame
    msg.header.stamp = (node.get_clock().now() - Duration(seconds=age_s)).to_msg()
    if wall_x is not None:
        msg.angle_min, msg.angle_increment = -0.3, 0.01
        msg.angle_max = 0.3
        msg.range_min, msg.range_max = 0.1, 60.0
        msg.ranges = [wall_x / math.cos(-0.3 + i * 0.01) for i in range(61)]
    node.on_scan(msg)


RES = 0.2
SIZE = 50  # 10 m x 10 m grid centred on the rover


def grid(fill=0):
    msg = OccupancyGrid()
    msg.header.frame_id = "map"
    msg.info.resolution = RES
    msg.info.width = msg.info.height = SIZE
    msg.info.origin.position.x = msg.info.origin.position.y = -SIZE * RES / 2
    msg.info.origin.orientation.w = 1.0
    msg.data = [fill] * (SIZE * SIZE)
    return msg


def mark(msg, x0, x1, y0, y1, value):
    """Set cells whose centres lie in the map-frame box."""
    data = list(msg.data)
    for iy in range(SIZE):
        for ix in range(SIZE):
            cx, cy = -SIZE * RES / 2 + (ix + 0.5) * RES, -SIZE * RES / 2 + (iy + 0.5) * RES
            if x0 <= cx <= x1 and y0 <= cy <= y1:
                data[iy * SIZE + ix] = value
    msg.data = data
    return msg


def set_map(node, msg=None, pose=(0.0, 0.0, 0.0), age_s=0.0):
    node.on_grid(msg or grid())
    node.grid_time = node.get_clock().now() - Duration(seconds=age_s)
    node.map_pose = (lambda: pose) if pose is not None else (lambda: None)
    node.map_check = (None, None)


def drive_until_steady(node, ticks=200):
    for _ in range(ticks):
        node.drive()
    return node.sent[-1]


def twist(linear=0.0, angular=0.0):
    msg = Twist()
    msg.linear.x, msg.angular.z = linear, angular
    return msg


def test_model_is_simulation_only():
    assert MODEL["status"] == "simulation_only"
    assert MODEL["watchdog"]["command_timeout_s"] > 0
    assert MODEL["interlocks"]["scan_timeout_s"] > 0


def test_no_command_yet_outputs_zero(node):
    node.drive()
    assert node.sent[-1] == Twist()
    assert node.stopped_by_watchdog


def test_fresh_command_is_clamped_to_limits(node):
    node.on_cmd(twist(linear=5.0, angular=-5.0))
    fresh_scan(node)
    out = drive_until_steady(node)
    assert out.linear.x == pytest.approx(MODEL["limits"]["max_linear_mps"])
    assert out.angular.z == pytest.approx(-MODEL["limits"]["max_angular_rps"])
    assert not node.stopped_by_watchdog
    assert not node.stopped_by_scan


def test_no_scan_yet_blocks_fresh_command(node):
    node.on_cmd(twist(linear=0.5))
    node.drive()
    assert node.sent[-1] == Twist()
    assert node.stopped_by_scan and not node.stopped_by_watchdog


def test_stale_scan_blocks_fresh_command(node):
    node.on_cmd(twist(linear=0.5, angular=0.2))
    fresh_scan(node)
    drive_until_steady(node)
    assert node.sent[-1].linear.x == pytest.approx(0.5)
    # The LiDAR stops: the newest scan ages past the timeout while /cmd_vel stays fresh.
    fresh_scan(node, age_s=MODEL["interlocks"]["scan_timeout_s"] + 0.05)
    node.drive()
    assert node.sent[-1] == Twist()
    assert node.stopped_by_scan and not node.stopped_by_watchdog


def test_old_stamped_scan_counts_as_stale(node):
    # Humble fail-open demo: a scan that keeps arriving but carries an old stamp.
    node.on_cmd(twist(linear=0.2))
    fresh_scan(node, age_s=10.0)
    node.drive()
    assert node.sent[-1] == Twist()
    assert node.stopped_by_scan


def test_resume_ramps_up_and_stop_is_immediate(node):
    period = 1.0 / MODEL["watchdog"]["output_rate_hz"]
    step = MODEL["limits"]["max_linear_accel_mps2"] * period
    node.on_cmd(twist(linear=0.8))
    fresh_scan(node)
    node.drive()
    assert node.sent[-1].linear.x == pytest.approx(step)  # no jump to 0.8 after a stop
    for _ in range(5):
        node.drive()
    assert node.sent[-1].linear.x == pytest.approx(6 * step)
    node.on_cmd(twist(linear=0.1))
    node.drive()
    assert node.sent[-1].linear.x == pytest.approx(0.1)  # slowing down is immediate
    fresh_scan(node, age_s=1.0)
    node.drive()
    assert node.sent[-1] == Twist()  # interlock stop is immediate


def test_repeated_scan_and_command_stops_keep_running(node):
    # Every stop transition is logged; alternating causes must not break the node
    # (rclpy rejects one log call site changing severity).
    timeout = MODEL["watchdog"]["command_timeout_s"]
    for _ in range(2):
        node.on_cmd(twist(linear=0.3))
        fresh_scan(node)
        node.drive()
        fresh_scan(node, age_s=1.0)
        node.drive()
        assert node.stopped_by_scan and node.sent[-1] == Twist()
        fresh_scan(node)
        node.drive()
        node.last_cmd_time = node.get_clock().now() - Duration(seconds=timeout + 0.1)
        node.drive()
        assert node.stopped_by_watchdog and node.sent[-1] == Twist()


def test_stale_command_is_zeroed(node):
    node.on_cmd(twist(linear=0.5))
    timeout = MODEL["watchdog"]["command_timeout_s"]
    node.last_cmd_time = node.get_clock().now() - Duration(seconds=timeout + 0.1)
    node.drive()
    assert node.sent[-1] == Twist()
    assert node.stopped_by_watchdog


def test_odometry_relay_sets_contract_frames_and_covariance(node):
    relayed = []
    node.odom_pub.publish = relayed.append
    raw = Odometry()
    raw.header.frame_id = "ika-dev/odom"
    raw.child_frame_id = "ika-dev/base_link"
    node.on_odometry(raw)
    msg = relayed[0]
    assert (msg.header.frame_id, msg.child_frame_id) == ("odom", "base_link")
    diagonal = [msg.pose.covariance[i * 7] for i in range(6)]
    assert diagonal == pytest.approx(MODEL["odometry"]["pose_covariance_diagonal"])


def test_status_reports_missing_odometry_then_watchdog(node):
    statuses = []
    node.status_pub.publish = statuses.append
    node.battery_pub.publish = lambda msg: None
    node.publish_status()
    assert statuses[-1].status[0].level == DiagnosticStatus.ERROR
    node.odometry_seen = True
    node.drive()
    node.publish_status()
    assert statuses[-1].status[0].level == DiagnosticStatus.WARN
    assert "lidar/scan" in statuses[-1].status[0].message
    values = {kv.key: kv.value for kv in statuses[-1].status[0].values}
    assert values["lidar_interlock_stopped"] == "True" and values["scan_age_s"] == "none"
    node.on_cmd(twist(linear=0.2))
    fresh_scan(node)
    node.drive()
    node.publish_status()
    assert statuses[-1].status[0].level == DiagnosticStatus.OK


def test_front_obstacle_blocks_forward_but_allows_reverse_and_turning(node):
    fresh_scan(node, wall_x=ZONE_FRONT - 0.05)
    assert node.front_blocked
    node.on_cmd(twist(linear=0.5))
    assert drive_until_steady(node).linear.x == 0.0
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == pytest.approx(-0.2)
    node.on_cmd(twist(angular=0.5))
    assert drive_until_steady(node).angular.z == pytest.approx(0.5)
    node.on_cmd(twist(linear=0.3, angular=0.4))  # forward arc: the turn stays, forward is cut
    out = drive_until_steady(node)
    assert (out.linear.x, out.angular.z) == (0.0, pytest.approx(0.4))


def test_in_place_turn_below_the_deadband_is_raised(node):
    fresh_scan(node)
    node.on_cmd(twist(angular=0.05))
    assert drive_until_steady(node).angular.z == pytest.approx(node.min_turn_rps)
    node.on_cmd(twist(angular=-0.05))
    assert drive_until_steady(node).angular.z == pytest.approx(-node.min_turn_rps)
    node.on_cmd(twist(angular=0.01))  # below the intent threshold: noise, left as it is
    assert drive_until_steady(node).angular.z == pytest.approx(0.01)
    node.on_cmd(twist(linear=0.3, angular=0.05))  # driving arc: unchanged
    out = drive_until_steady(node)
    assert (out.linear.x, out.angular.z) == (pytest.approx(0.3), pytest.approx(0.05))


def test_front_gate_leaves_an_effective_turn(node):
    """EXP_SURVEY_003: forward zeroed by the gate, the remaining 0.086 rad/s turn did not move the tracks."""
    fresh_scan(node, wall_x=ZONE_FRONT - 0.05)
    node.on_cmd(twist(linear=0.2, angular=0.086))
    out = drive_until_steady(node)
    assert (out.linear.x, out.angular.z) == (0.0, pytest.approx(node.min_turn_rps))


def test_obstacle_beyond_zone_or_cleared_allows_forward(node):
    fresh_scan(node, wall_x=ZONE_FRONT + 0.2)
    assert not node.front_blocked
    node.on_cmd(twist(linear=0.3))
    assert drive_until_steady(node).linear.x == pytest.approx(0.3)
    fresh_scan(node, wall_x=ZONE_FRONT - 0.05)
    node.drive()
    assert node.sent[-1].linear.x == 0.0  # immediate, not ramped
    fresh_scan(node, wall_x=ZONE_FRONT + 0.2)
    assert drive_until_steady(node).linear.x == pytest.approx(0.3)


def test_scan_in_wrong_frame_blocks_forward(node):
    fresh_scan(node, frame="lidar_link")
    assert node.front_blocked
    node.on_cmd(twist(linear=0.3))
    assert drive_until_steady(node).linear.x == 0.0


def test_status_reports_front_obstacle(node):
    node.status_pub.publish = lambda msg: setattr(node, "status_msg", msg)
    node.odometry_seen = True
    fresh_scan(node, wall_x=ZONE_FRONT - 0.05)
    node.on_cmd(twist(linear=0.3))
    node.drive()
    node.publish_status()
    status = node.status_msg.status[0]
    values = {kv.key: kv.value for kv in status.values}
    assert status.message == "obstacle in front stop zone: forward motion zeroed"
    assert values["front_obstacle_blocked"] == "True"
    assert int(values["front_zone_points"]) >= MODEL["interlocks"]["front_stop_min_points"]


def test_mapped_obstacle_behind_blocks_reverse_only(node):
    fresh_scan(node)
    set_map(node, mark(grid(), -1.2, -0.8, -0.3, 0.3, 100))  # 0.15-0.55 m behind the hull
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == 0.0
    assert node.reverse_blocked and "obstacle behind" in node.map_reason
    node.on_cmd(twist(linear=0.3))
    assert drive_until_steady(node).linear.x == pytest.approx(0.3)
    # EXP_NAV_025: 0.15 m behind the hull is inside the padded (Nav2) turning circle, so the turn is refused too;
    # Nav2's own spin check sees the same.
    node.on_cmd(twist(angular=0.5))
    assert drive_until_steady(node).angular.z == 0.0
    assert node.turn_blocked


def test_obstacle_far_behind_allows_reverse(node):
    fresh_scan(node)
    set_map(node, mark(grid(), -2.6, -2.2, -0.3, 0.3, 100))  # beyond the checked distance
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == pytest.approx(-0.2)


def test_unobserved_ground_blocks_reverse_but_not_turning(node):
    fresh_scan(node)
    set_map(node, mark(grid(), -5.0, -0.66, -5.0, 5.0, -1))  # never seen behind the hull
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == 0.0
    assert "unobserved" in node.map_reason
    node.on_cmd(twist(angular=0.5))
    assert drive_until_steady(node).angular.z == pytest.approx(0.5)


def test_obstacle_in_turning_sweep_blocks_that_turn(node):
    fresh_scan(node)
    # Beside the front-left corner: a left (positive) turn swings the rear-left
    # corner away but the front-right corner... both corners sweep; put the
    # obstacle where a left turn's rear corner goes: behind-left of the hull.
    # EXP_NAV_025: one cell (centre (-0.7, 0.7)) clear of the padded footprint at rest; only the right turn's
    # rear-left corner passes through it.
    set_map(node, mark(grid(), -0.8, -0.6, 0.65, 0.75, 100))
    node.on_cmd(twist(angular=-0.5))  # right turn: rear-left corner moves to +y
    assert drive_until_steady(node).angular.z == 0.0
    assert node.turn_blocked
    node.on_cmd(twist(angular=0.5))  # left turn moves that corner away from the obstacle
    assert drive_until_steady(node).angular.z == pytest.approx(0.5)


def test_turning_sweep_keeps_nav2_padding(node):
    """EXP_NAV_025: a lethal cell outside the bare hull's turning circle but inside the padded one blocks that turn."""
    assert MODEL["interlocks"]["map_gate"]["turn_check_padding_m"] > 0.0
    radius = max(math.hypot(x, y) for x, y in ZONE_FOOTPRINT)
    # cell [0.8, 1.0] x [-0.8, -0.6]; its nearest corner (0.8, -0.6) lies 0.92 m from the rover at -35 deg, where the
    # front-right corner passes during a right turn: the bare corner (0.873 m) stays short of it, the padded one does not
    near = 0.92
    assert radius < near
    pose = (0.8 - near * math.cos(math.radians(35)), -0.6 + near * math.sin(math.radians(35)), 0.0)
    fresh_scan(node)
    set_map(node, mark(grid(), 0.85, 0.95, -0.75, -0.65, 100), pose=pose)
    node.on_cmd(twist(angular=-0.5))
    assert drive_until_steady(node).angular.z == 0.0
    assert node.turn_blocked and "turning sweep" in node.map_reason
    node.on_cmd(twist(angular=0.5))  # a left turn swings that corner away
    assert drive_until_steady(node).angular.z == pytest.approx(0.5)


def test_pad_footprint_matches_nav2():
    padded = vehicle.pad_footprint([[0.85, 0.2], [-0.65, -0.386]], 0.1)
    assert padded.ravel().tolist() == pytest.approx([0.95, 0.3, -0.75, -0.486])


def test_no_map_or_pose_blocks_reverse_only(node):
    fresh_scan(node)
    set_map(node, pose=None)
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == 0.0
    node.on_cmd(twist(angular=0.5))
    assert drive_until_steady(node).angular.z == pytest.approx(0.5)
    set_map(node, age_s=10.0)  # stale grid
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == 0.0
    assert "no fresh" in node.map_reason


def test_map_pose_is_used(node):
    fresh_scan(node)
    # Rover at (2, 1) facing +y: "behind" is -y in the map.
    set_map(node, mark(grid(), 1.7, 2.3, -0.2, 0.2, 100), pose=(2.0, 1.0, math.pi / 2))
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == 0.0
    set_map(node, mark(grid(), 1.7, 2.3, 1.8, 2.2, 100), pose=(2.0, 1.0, math.pi / 2))  # ahead, not behind
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == pytest.approx(-0.2)


def test_mapped_hazard_ahead_blocks_forward_only(node):
    """R16: a cliff/pit/step marked lethal in the stopping zone ahead; backing away and turning stay."""
    fresh_scan(node)
    set_map(node, mark(grid(), 1.0, 1.3, -0.3, 0.3, 100))  # 0.15-0.45 m ahead of the hull
    node.on_cmd(twist(linear=0.2))
    assert drive_until_steady(node).linear.x == 0.0
    assert node.forward_blocked and "hazard ahead" in node.map_reason
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == pytest.approx(-0.2)
    node.on_cmd(twist(angular=0.5))
    assert drive_until_steady(node).angular.z == pytest.approx(0.5)


def test_unobserved_ground_ahead_blocks_forward(node):
    """R16: nothing returned ahead (beyond a drop edge) is not driven into."""
    fresh_scan(node)
    set_map(node, mark(grid(), 0.95, 5.0, -5.0, 5.0, -1))
    node.on_cmd(twist(linear=0.3))
    assert drive_until_steady(node).linear.x == 0.0
    assert "unobserved ground ahead" in node.map_reason


def test_hazard_beyond_the_stopping_zone_allows_forward(node):
    fresh_scan(node)
    set_map(node, mark(grid(), 2.4, 2.8, -0.3, 0.3, 100))  # beyond max(0.5, 0.3 m/s x 1.5 s) ahead
    node.on_cmd(twist(linear=0.3))
    assert drive_until_steady(node).linear.x == pytest.approx(0.3)


def test_stale_grid_blocks_forward_but_no_grid_yet_does_not(node):
    fresh_scan(node)
    node.grid, node.map_check = None, (None, None)  # before the first map
    node.on_cmd(twist(linear=0.3))
    assert drive_until_steady(node).linear.x == pytest.approx(0.3)  # start-up: front scan gate only
    set_map(node, age_s=10.0)
    node.on_cmd(twist(linear=0.3))
    assert drive_until_steady(node).linear.x == 0.0
    assert "no fresh" in node.map_reason


def imu(node, roll_deg=0.0, pitch_deg=0.0):
    r, p = math.radians(roll_deg) / 2, math.radians(pitch_deg) / 2
    msg = Imu()
    msg.orientation.w = math.cos(r) * math.cos(p)
    msg.orientation.x = math.sin(r) * math.cos(p)
    msg.orientation.y = math.cos(r) * math.sin(p)
    msg.orientation.z = -math.sin(r) * math.sin(p)
    node.on_imu(msg)


TILT = MODEL["interlocks"]["tilt_guard"]
MAX_V = MODEL["limits"]["max_linear_mps"]
MAX_W = MODEL["limits"]["max_angular_rps"]


def test_tilt_guard_level_ground_leaves_commands_alone(node):
    fresh_scan(node)
    imu(node)
    node.on_cmd(twist(linear=0.8 * MAX_V))
    assert drive_until_steady(node).linear.x == pytest.approx(0.8 * MAX_V)
    assert node.tilt_state == "ok"


@pytest.mark.parametrize("axis", ["roll", "pitch"])
def test_tilt_guard_warn_caps_speeds(node, axis):
    """R16 RT-5: at warn_deg the rover slows down (both axes, either sign)."""
    fresh_scan(node)
    angle = -(TILT["warn_deg"] + 2.0)
    imu(node, **{f"{axis}_deg": angle})
    node.on_cmd(twist(linear=MAX_V))
    out = drive_until_steady(node)
    assert out.linear.x == pytest.approx(TILT["slow_factor"] * MAX_V)
    node.on_cmd(twist(angular=MAX_W))
    assert drive_until_steady(node).angular.z == pytest.approx(TILT["slow_factor"] * MAX_W)
    assert node.tilt_state == "warn"


@pytest.mark.parametrize("axis", ["roll", "pitch"])
def test_tilt_guard_stop_allows_only_reversing(node, axis):
    fresh_scan(node)
    imu(node, **{f"{axis}_deg": TILT["stop_deg"] + 1.0})
    node.on_cmd(twist(linear=0.3, angular=0.4))
    out = drive_until_steady(node)
    assert (out.linear.x, out.angular.z) == (0.0, 0.0)
    node.on_cmd(twist(linear=-0.2))
    assert drive_until_steady(node).linear.x == pytest.approx(-0.2)
    node.status_pub.publish = lambda msg: setattr(node, "status_msg", msg)
    node.odometry_seen = True
    node.publish_status()
    assert "tilt guard" in node.status_msg.status[0].message


def test_tilt_guard_stale_imu_caps_like_warn(node):
    fresh_scan(node)
    imu(node)
    node.imu_timeout = TILT["imu_timeout_s"]
    node.imu_time = node.get_clock().now() - Duration(seconds=TILT["imu_timeout_s"] + 1.0)
    node.on_cmd(twist(linear=MAX_V))
    assert drive_until_steady(node).linear.x == pytest.approx(TILT["slow_factor"] * MAX_V)
    assert node.tilt_state == "stale"


def test_swept_points_exclude_current_footprint():
    poly = vehicle.np.asarray(ZONE_FOOTPRINT, dtype=float)
    samples = vehicle.footprint_samples(poly)
    back = vehicle.swept_points(poly, samples, linear_m=-0.3)
    assert len(back) and back[:, 0].min() == pytest.approx(min(x for x, _ in ZONE_FOOTPRINT) - 0.3, abs=0.06)
    assert back[:, 0].max() < min(x for x, _ in ZONE_FOOTPRINT) + 0.06
    assert len(vehicle.swept_points(poly, samples)) == 0


def test_missing_dimensions_file_is_rejected():
    rclpy.init()
    try:
        with pytest.raises(RuntimeError, match="dimensions_file"):
            vehicle.RoverVehicle(parameter_overrides=[Parameter("vehicle_model_file", value=str(MODEL_FILE))])
    finally:
        rclpy.shutdown()


def test_unimplemented_physical_adapter_is_rejected():
    rclpy.init()
    try:
        with pytest.raises(RuntimeError):
            vehicle.RoverVehicle(
                parameter_overrides=[
                    Parameter("vehicle_model_file", value=str(MODEL_FILE)),
                    Parameter("adapter", value="physical"),
                ]
            )
    finally:
        rclpy.shutdown()


def test_battery_percentage_is_a_validated_runtime_test_hook(node):
    """R12 low-battery tests set the simulated pack level at run time (0..100 only)."""
    published = []
    node.status_pub.publish = lambda msg: None
    node.battery_pub.publish = published.append
    node.publish_status()
    assert published[-1].percentage == pytest.approx(MODEL["battery"]["percentage"] / 100.0)
    assert node.set_parameters([Parameter("battery_percentage", value=8.0)])[0].successful
    node.publish_status()
    assert published[-1].percentage == pytest.approx(0.08)
    for bad in (-1.0, 100.5):
        assert not node.set_parameters([Parameter("battery_percentage", value=bad)])[0].successful
    node.publish_status()
    assert published[-1].percentage == pytest.approx(0.08)


# ADR 2026-12-10 "Kapı yay süpürmesi" (ramp option b): a turn while driving forward is checked along its arc.
def ramp_edge(y0=0.65, y1=0.75):
    """A lethal strip beside the hull on the left (ramp edge): cells centred at y 0.7 span 0.6-0.8."""
    return mark(grid(), -4.0, 4.0, y0, y1, 100)


def test_in_place_turn_into_a_side_strip_is_still_blocked(node):
    fresh_scan(node)
    set_map(node, ramp_edge())
    node.on_cmd(twist(angular=-0.5))  # right turn in place: the padded rear-left corner swings into the strip
    assert drive_until_steady(node).angular.z == 0.0
    assert node.turn_blocked


def test_steering_away_from_a_side_strip_while_driving_is_allowed(node):
    fresh_scan(node)
    set_map(node, ramp_edge())
    node.on_cmd(twist(linear=0.3, angular=-0.1))  # gentle right arc along the edge
    out = drive_until_steady(node)
    assert out.linear.x == pytest.approx(0.3) and out.angular.z == pytest.approx(-0.1)
    assert not node.turn_blocked and node.map_reason == "arc clear"


def test_an_arc_into_the_strip_falls_back_to_the_old_checks(node):
    fresh_scan(node)
    set_map(node, ramp_edge())
    node.on_cmd(twist(linear=0.3, angular=0.6))  # left arc into the edge: not clear
    out = drive_until_steady(node)
    assert out.angular.z == 0.0 and node.turn_blocked  # in-place sweep blocks the turn as before
    assert out.linear.x == pytest.approx(0.3)  # straight ahead along the edge stays free


def test_an_arc_ending_at_unobserved_ground_is_not_clear(node):
    fresh_scan(node)
    set_map(node, mark(ramp_edge(), 0.95, 5.0, -5.0, 0.55, -1))
    node.on_cmd(twist(linear=0.3, angular=-0.1))
    out = drive_until_steady(node)
    assert out.linear.x == 0.0 and node.forward_blocked


def test_arc_turns_off_keeps_the_in_place_check(node):
    node.arc_turns = False
    fresh_scan(node)
    set_map(node, ramp_edge())
    node.on_cmd(twist(linear=0.3, angular=-0.1))
    out = drive_until_steady(node)
    assert out.angular.z == 0.0 and node.turn_blocked


def test_arc_points_exclude_current_footprint_and_follow_the_arc():
    poly = np.asarray(vehicle.pad_footprint(np.asarray(ZONE_FOOTPRINT, dtype=float), 0.0))
    samples = vehicle.footprint_samples(poly)
    pts = vehicle.arc_points(poly, samples, 0.3, 0.0, 1.0)
    assert len(pts) and pts[:, 0].max() == pytest.approx(poly[:, 0].max() + 0.3, abs=0.03)
    left = vehicle.arc_points(poly, samples, 0.3, 0.5, 2.0)
    assert left[:, 1].max() > pts[:, 1].max() + 0.1  # a left arc reaches further to +y
    assert not vehicle.inside_convex(poly, left, margin=0.02).any()


def test_arc_sweep_is_bounded_for_a_creeping_forward_turn(node):
    # EXP_NAV_046: linear -> 0 with a turn made min_forward_check_m / linear unbounded; the node filled 12.8 GB (OOM).
    poly = np.asarray(vehicle.pad_footprint(np.asarray(ZONE_FOOTPRINT, dtype=float), 0.0))
    samples = vehicle.footprint_samples(poly)
    pts = vehicle.arc_points(poly, samples, 1e-6, 0.5, 5e5)
    assert len(pts) <= vehicle.ARC_MAX_STEPS * len(samples)
    fresh_scan(node)
    set_map(node, grid())
    node.on_cmd(twist(linear=1e-6, angular=0.5))  # nearly an in-place turn: the old checks decide, no arc sweep
    drive_until_steady(node)
    assert node.map_reason != "arc clear"
    assert not node.arc_clear((0.0, 0.0, 0.0), 1e-6, 0.5)
    assert node.arc_clear((0.0, 0.0, 0.0), 0.3, 0.2)  # a real arc on free ground stays clear
