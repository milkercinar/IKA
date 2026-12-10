#!/usr/bin/env python3
"""rover_vehicle: final velocity consumer, watchdog and driver adapter boundary.

Consumes the final software-safe /cmd_vel (only Collision Monitor publishes it
in the integrated stack), clamps it to the configured limits, zeroes the
actuator output when the command is stale and forwards it to the selected
driver adapter. MVP R4 implements the Gazebo adapter: actuator output goes to
the simulation-private /sim/vehicle/cmd_vel, and Gazebo track odometry from
/sim/vehicle/odometry is republished as the contract /sensors/odometry/wheel
with configured covariance. Wheel odometry never publishes TF.

MVP R7 adds the /sensors/lidar/scan freshness interlock: actuation is also
zeroed when the newest scan's header stamp is older than scan_timeout_s or no
scan has arrived, because Humble Collision Monitor ignores a stale source and
can pass a nonzero /cmd_vel (ADR 2026-10-09). Stopping is immediate; output
speeds only grow at the configured acceleration limits, so resuming after a
stop never jumps. Every number comes from config/simulation/vehicle_model.yaml
(simulation-only).

MVP R8 adds the direction-aware front obstacle gate (ADR 2026-11-11 R8 ek):
when at least front_stop_min_points scan returns lie in the front stop zone
(sandbox_dimensions.yaml base_envelope.front_stop_zone_xy_m, base_link), forward
motion is zeroed while reversing and turning in place stay allowed, so the rover
can always back away. Humble Collision Monitor zones are not direction-aware: a
stop zone also blocks backing away (the rover locked up in front of a box) and
its approach zone never triggered in Humble 1.1.20, so the hard stop lives
here and Collision Monitor only slows down.

Map gate (ADR 2026-11-11 R8 harita kapısı): the dome-forward LiDAR is blind
behind its mount plane, so reversing and turning are checked against the
remembered map instead: the area the footprint would newly cover while backing
up (|v| x horizon, at least a minimum) or while turning in place (|w| x
horizon, at least a minimum) is looked up in /mapping/traversability at the
rover's map pose (TF map -> base_link). A lethal cell (100: obstacle or too
steep) blocks that motion; an unobserved cell (-1) blocks reversing but not
turning (a rover that never saw behind itself must still be able to turn and
look). Without a fresh grid or pose, reversing is blocked.

Forward map gate (MVP R16, ADR 2026-11-24 "R16 Zorlu Arazi Kapsamı"): driving
forward is checked the same way over |v| x horizon (at least min_forward_check_m).
A lethal cell (obstacle, too steep, ground step/drop-off, near-view shadow of a
drop or hole) or an unobserved cell in that stopping zone zeroes forward motion;
backing away and turning stay allowed. The front scan gate above only sees
things that stick up; a cliff or a pit has nothing to return. Without any grid
yet (start-up, before the first map) forward is left to the front scan gate;
a grid that went stale blocks forward like reverse.

Arc turns (ADR 2026-12-10 "Kapı yay süpürmesi", map_gate.arc_turns): a turn commanded while driving forward is
first checked along the arc it drives (max(horizon, min_forward_check_m / v)); when the padded footprint newly
covers no lethal cell and the bare one no lethal or unobserved cell there, both stay. Otherwise the straight
forward check and the in-place turning sweep apply as above. Every in-place turn still sweeps in place.

Tilt guard (MVP R16, RT-5): roll and pitch from the /sensors/imu/data orientation. At
tilt_guard.warn_deg the speeds are capped to slow_factor of the limits; at stop_deg only
reversing stays allowed (no forward, no turning). A stale or missing IMU caps speeds like warn.
"""

import math

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from geometry_msgs.msg import Twist
from rcl_interfaces.msg import SetParametersResult
from nav_msgs.msg import OccupancyGrid, Odometry
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from sensor_msgs.msg import BatteryState, Imu, LaserScan
from tf2_ros import Buffer, TransformListener
import yaml

# compatibility/qos_profiles.yaml
SENSOR_STREAM = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=5,
)
STATE_RELIABLE = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=10,
)
MAP_LATCHED = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
    history=HistoryPolicy.KEEP_LAST,
    depth=1,
)
LETHAL = 100
UNKNOWN = -1
SAMPLE_M = 0.05  # footprint sampling and sweep step
ARC_MAX_TURN_RAD = math.pi / 2.0  # EXP_NAV_055: a sharper "arc" is nearly an in-place turn; the old checks decide
ARC_MAX_STEPS = 400  # EXP_NAV_055: hard bound on the arc sweep poses (EXP_NAV_046: unbounded -> 12.8 GB, OOM)


def footprint_samples(polygon, spacing=SAMPLE_M):
    """Points covering a convex footprint polygon (interior grid + perimeter), base_link."""
    poly = np.asarray(polygon, dtype=float)
    xs = np.arange(poly[:, 0].min(), poly[:, 0].max() + 1e-9, spacing)
    ys = np.arange(poly[:, 1].min(), poly[:, 1].max() + 1e-9, spacing)
    grid = np.array([(x, y) for x in xs for y in ys])
    inside = grid[inside_convex(poly, grid, margin=1e-9)]
    edges = []
    for a, b in zip(poly, np.roll(poly, -1, axis=0)):
        n = max(int(np.ceil(np.linalg.norm(b - a) / spacing)), 1)
        edges.extend(a + (b - a) * k / n for k in range(n))
    return np.vstack([inside, np.array(edges)])


def pad_footprint(polygon, padding_m):
    """Nav2's footprint padding (nav2_costmap_2d padFootprint): every vertex moved padding_m outward per axis."""
    poly = np.asarray(polygon, dtype=float)
    return poly + np.sign(poly) * padding_m


def inside_convex(poly, points, margin=0.0):
    """True for points inside (or within margin of) a convex polygon given counter-/clockwise."""
    sign = 1.0 if np.cross(poly[1] - poly[0], poly[2] - poly[1]) > 0 else -1.0
    ok = np.ones(len(points), dtype=bool)
    for a, b in zip(poly, np.roll(poly, -1, axis=0)):
        edge = b - a
        cross = edge[0] * (points[:, 1] - a[1]) - edge[1] * (points[:, 0] - a[0])
        ok &= sign * cross >= -margin * np.linalg.norm(edge)
    return ok


def swept_points(polygon, samples, linear_m=0.0, angle_rad=0.0, step=SAMPLE_M):
    """base_link points the footprint newly covers while moving linear_m (straight) or
    turning angle_rad in place; the current footprint itself is excluded."""
    poly = np.asarray(polygon, dtype=float)
    poses = []
    if linear_m:
        n = max(int(np.ceil(abs(linear_m) / step)), 1)
        poses = [(linear_m * k / n, 0.0) for k in range(1, n + 1)]
    elif angle_rad:
        n = max(int(np.ceil(abs(angle_rad) / step)), 1)
        poses = [(0.0, angle_rad * k / n) for k in range(1, n + 1)]
    moved = []
    for dx, theta in poses:
        c, s = np.cos(theta), np.sin(theta)
        moved.append(np.column_stack((c * samples[:, 0] - s * samples[:, 1] + dx, s * samples[:, 0] + c * samples[:, 1])))
    if not moved:
        return np.empty((0, 2))
    points = np.vstack(moved)
    return points[~inside_convex(poly, points, margin=0.02)]  # keep only what lies clearly outside today's footprint


def arc_points(polygon, samples, linear_mps, angular_rps, duration_s, step=SAMPLE_M):
    """base_link points the footprint newly covers while driving the arc (linear_mps, angular_rps) for duration_s
    (ADR 2026-12-10 "Kapı yay süpürmesi"); the current footprint itself is excluded."""
    poly = np.asarray(polygon, dtype=float)
    radius = float(np.max(np.hypot(poly[:, 0], poly[:, 1])))
    travel = max(abs(linear_mps) * duration_s, abs(angular_rps) * duration_s * radius)
    n = min(max(int(np.ceil(travel / step)), 1), ARC_MAX_STEPS)
    moved = []
    for k in range(1, n + 1):
        t = duration_s * k / n
        theta = angular_rps * t
        if abs(angular_rps) > 1e-9:
            dx, dy = linear_mps / angular_rps * np.sin(theta), linear_mps / angular_rps * (1.0 - np.cos(theta))
        else:
            dx, dy = linear_mps * t, 0.0
        c, s = np.cos(theta), np.sin(theta)
        moved.append(np.column_stack((c * samples[:, 0] - s * samples[:, 1] + dx,
                                      s * samples[:, 0] + c * samples[:, 1] + dy)))
    points = np.vstack(moved)
    return points[~inside_convex(poly, points, margin=0.02)]


def grid_values(grid: OccupancyGrid, pose, points):
    """Cell values of /mapping/traversability under base_link points at map pose (x, y, yaw); outside = unknown."""
    x, y, yaw = pose
    c, s = np.cos(yaw), np.sin(yaw)
    mx = x + c * points[:, 0] - s * points[:, 1]
    my = y + s * points[:, 0] + c * points[:, 1]
    info = grid.info
    q = info.origin.orientation
    oyaw = np.arctan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
    dx, dy = mx - info.origin.position.x, my - info.origin.position.y
    gx = (np.cos(-oyaw) * dx - np.sin(-oyaw) * dy) / info.resolution
    gy = (np.sin(-oyaw) * dx + np.cos(-oyaw) * dy) / info.resolution
    ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
    valid = (ix >= 0) & (iy >= 0) & (ix < info.width) & (iy < info.height)
    data = np.asarray(grid.data, dtype=np.int16).reshape(info.height, info.width)
    values = np.full(len(points), UNKNOWN, dtype=np.int16)
    values[valid] = data[iy[valid], ix[valid]]
    return values


def where_blocked(pose, points, mask) -> str:
    """' at (x, y)': map position of the first blocking sample, for the gate's log and diagnostics."""
    i = int(np.argmax(mask))
    x, y, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)
    px, py = points[i]
    return f" at ({x + c * px - s * py:.1f}, {y + s * px + c * py:.1f})"


def clamp(value, limit):
    return max(-limit, min(limit, value))


def ramp(previous, target, max_step):
    """Approach target; growth in speed is limited to max_step, slowing down is not."""
    if previous * target >= 0 and abs(target) <= abs(previous):
        return target
    return previous + clamp(target - previous, max_step)


def diagonal_covariance(diagonal):
    matrix = [0.0] * 36
    for index, value in enumerate(diagonal):
        matrix[index * 7] = float(value)
    return matrix


class RoverVehicle(Node):
    def __init__(self, **kwargs):
        super().__init__("rover_vehicle", **kwargs)
        model_file = self.declare_parameter("vehicle_model_file", "").value
        dimensions_file = self.declare_parameter("dimensions_file", "").value
        self.adapter = self.declare_parameter("adapter", "gazebo").value
        if self.adapter != "gazebo":
            # Physical driver adapter is gated on exact hardware and Nisa's acceptance.
            raise RuntimeError(f"rover_vehicle adapter '{self.adapter}' is not implemented")
        with open(model_file, encoding="utf-8") as stream:
            model = yaml.safe_load(stream)
        if model.get("status") != "simulation_only":
            raise RuntimeError("vehicle_model.yaml must be simulation_only for the Gazebo adapter")

        self.limits = model["limits"]
        self.timeout = float(model["watchdog"]["command_timeout_s"])
        self.scan_timeout = float(model["interlocks"]["scan_timeout_s"])
        period = 1.0 / float(model["watchdog"]["output_rate_hz"])
        self.max_linear_step = float(self.limits["max_linear_accel_mps2"]) * period
        self.max_angular_step = float(self.limits["max_angular_accel_rps2"]) * period
        drive_cfg = model["drive"]
        self.min_turn_rps = float(drive_cfg["min_turn_rps"])
        self.turn_intent = float(drive_cfg["turn_intent_threshold_rps"])
        self.pose_cov = diagonal_covariance(model["odometry"]["pose_covariance_diagonal"])
        self.twist_cov = diagonal_covariance(model["odometry"]["twist_covariance_diagonal"])
        self.battery_cfg = model["battery"]
        # R12 test hook (simulation; the only adapter is gazebo): the published pack level can be
        # set at run time (`ros2 param set /rover_vehicle battery_percentage 8.0`). No discharge
        # model: real pack/BMS values are TBD (ADR 2026-11-24 "R12 Düşük Batarya Politikası").
        self.battery_pct = float(self.declare_parameter("battery_percentage",
                                                        float(self.battery_cfg["percentage"])).value)
        if not 0.0 <= self.battery_pct <= 100.0:
            raise RuntimeError("battery_percentage must be within 0..100")
        self.add_on_set_parameters_callback(self.on_parameters)
        self.revision = model["revision"]
        if not dimensions_file:
            raise RuntimeError("dimensions_file (sandbox_dimensions.yaml) is required for the front obstacle gate")
        with open(dimensions_file, encoding="utf-8") as stream:
            zone = yaml.safe_load(stream)["base_envelope"]["front_stop_zone_xy_m"]
        xs, ys = [float(x) for x, _ in zone], [float(y) for _, y in zone]
        self.front_zone = (min(xs), max(xs), min(ys), max(ys))  # axis-aligned box in base_link
        self.front_min_points = int(model["interlocks"]["front_stop_min_points"])
        self.front_blocked = False
        self.front_points = 0
        with open(dimensions_file, encoding="utf-8") as stream:
            self.footprint = np.asarray(yaml.safe_load(stream)["base_envelope"]["navigation_footprint_xy_m"], dtype=float)
        self.footprint_samples = footprint_samples(self.footprint)
        gate = model["interlocks"]["map_gate"]
        self.map_timeout = float(gate["map_timeout_s"])
        self.horizon = float(gate["horizon_s"])
        self.min_reverse_m = float(gate["min_reverse_check_m"])
        self.min_turn_rad = float(gate["min_turn_check_rad"])
        # EXP_NAV_025: the turning sweep uses the footprint padded like Nav2's costmaps. With the bare hull the gate let
        # the rover turn its nose to within Nav2's padding of a lethal cell; Nav2 then counted the standing pose as a
        # collision and spin/backup aborted at once ("Collision Ahead"), c_below_cliff gave up (EXP_NAV_022 run 3).
        self.turn_footprint = pad_footprint(self.footprint, float(gate.get("turn_check_padding_m", 0.0)))
        self.turn_samples = footprint_samples(self.turn_footprint)
        self.min_forward_m = float(gate["min_forward_check_m"])
        # ADR 2026-12-10 "Kapı yay süpürmesi" (ramp option b): forward motion with a turn is checked along the arc it
        # drives; when that arc is clear (padded footprint: no lethal cell; bare footprint: no lethal or unobserved
        # cell) both stay. Otherwise the straight forward and in-place turn checks below apply as before.
        self.arc_turns = bool(gate.get("arc_turns", False))
        tilt = model["interlocks"]["tilt_guard"]
        self.tilt_warn = math.radians(float(tilt["warn_deg"]))
        self.tilt_stop = math.radians(float(tilt["stop_deg"]))
        self.tilt_slow = float(tilt["slow_factor"])
        self.imu_timeout = float(tilt["imu_timeout_s"])
        if not 0.0 < self.tilt_warn < self.tilt_stop or not 0.0 < self.tilt_slow <= 1.0:
            raise RuntimeError("tilt_guard needs 0 < warn_deg < stop_deg and 0 < slow_factor <= 1")
        self.roll = self.pitch = 0.0
        self.imu_time = None
        self.tilt_state = "no imu"
        self.forward_blocked = False
        self.check_period = float(gate["check_period_s"])
        self.grid = None
        self.grid_time = None
        self.reverse_blocked = False
        self.turn_blocked = False
        self.map_reason = "no command"
        self.map_check = (None, None)  # (time, (reverse_blocked, turn_blocked, reason)) cache
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        self.last_cmd = Twist()
        self.last_cmd_time = None
        self.stopped_by_watchdog = True
        self.last_scan_stamp = None
        self.stopped_by_scan = True
        self.output = Twist()
        self.odometry_seen = False

        self.actuator_pub = self.create_publisher(Twist, "/sim/vehicle/cmd_vel", 10)
        self.odom_pub = self.create_publisher(Odometry, "/sensors/odometry/wheel", SENSOR_STREAM)
        self.status_pub = self.create_publisher(DiagnosticArray, "/vehicle/status", STATE_RELIABLE)
        self.battery_pub = self.create_publisher(BatteryState, "/vehicle/battery", STATE_RELIABLE)
        self.create_subscription(Twist, "/cmd_vel", self.on_cmd, STATE_RELIABLE)
        self.create_subscription(LaserScan, "/sensors/lidar/scan", self.on_scan, SENSOR_STREAM)
        self.create_subscription(Imu, "/sensors/imu/data", self.on_imu, SENSOR_STREAM)
        self.create_subscription(OccupancyGrid, "/mapping/traversability", self.on_grid, MAP_LATCHED)
        self.create_subscription(Odometry, "/sim/vehicle/odometry", self.on_odometry, 10)
        self.create_timer(period, self.drive)
        self.create_timer(1.0, self.publish_status)

    def on_parameters(self, params):
        def apply(value):
            self.battery_pct = value
            self.get_logger().warning(f"simulated battery set to {value:.1f}% (R12 test hook)")
        return battery_parameter_result(params, apply)

    def on_cmd(self, msg: Twist):
        self.last_cmd = msg
        self.last_cmd_time = self.get_clock().now()

    def on_imu(self, msg: Imu):
        q = msg.orientation
        if q.w == 0.0 and q.x == 0.0 and q.y == 0.0 and q.z == 0.0:
            return  # no orientation in this message
        self.roll = math.atan2(2.0 * (q.w * q.x + q.y * q.z), 1.0 - 2.0 * (q.x * q.x + q.y * q.y))
        self.pitch = math.asin(max(-1.0, min(1.0, 2.0 * (q.w * q.y - q.z * q.x))))
        self.imu_time = self.get_clock().now()

    def tilt(self, now: Time) -> str:
        """'ok' | 'warn' | 'stop' | 'stale' from the newest IMU attitude."""
        if self.imu_time is None or (now - self.imu_time).nanoseconds * 1e-9 > self.imu_timeout:
            return "stale"
        worst = max(abs(self.roll), abs(self.pitch))
        return "stop" if worst >= self.tilt_stop else "warn" if worst >= self.tilt_warn else "ok"

    def on_scan(self, msg: LaserScan):
        self.last_scan_stamp = Time.from_msg(msg.header.stamp, clock_type=self.get_clock().clock_type)
        if msg.header.frame_id != "base_link":
            # The zone is in base_link (contract scan frame); anything else cannot be checked.
            self.get_logger().error(
                f"/sensors/lidar/scan frame '{msg.header.frame_id}' is not base_link: forward motion blocked",
                throttle_duration_sec=5.0,
            )
            self.front_points, self.front_blocked = -1, True
            return
        x_min, x_max, y_min, y_max = self.front_zone
        ranges = np.asarray(msg.ranges, dtype=float)
        angles = msg.angle_min + np.arange(len(ranges)) * msg.angle_increment
        valid = np.isfinite(ranges) & (ranges >= msg.range_min) & (ranges <= msg.range_max)
        x, y = ranges[valid] * np.cos(angles[valid]), ranges[valid] * np.sin(angles[valid])
        count = int(np.count_nonzero((x >= x_min) & (x <= x_max) & (y >= y_min) & (y <= y_max)))
        blocked = count >= self.front_min_points
        if blocked != self.front_blocked:
            if blocked:
                self.get_logger().warn(f"obstacle in front stop zone ({count} scan points): forward motion zeroed")
            else:
                self.get_logger().info("front stop zone clear: forward motion allowed")
        self.front_points, self.front_blocked = count, blocked

    def on_grid(self, msg: OccupancyGrid):
        if msg.header.frame_id != "map":
            self.get_logger().error(f"/mapping/traversability frame '{msg.header.frame_id}' is not map; ignored",
                                    throttle_duration_sec=5.0)
            return
        self.grid, self.grid_time = msg, self.get_clock().now()

    def map_pose(self):
        """(x, y, yaw) of base_link in map, or None."""
        try:
            tf = self.tf_buffer.lookup_transform("map", "base_link", Time())
        except Exception:  # noqa: BLE001 - any TF failure means no pose
            return None
        q = tf.transform.rotation
        yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        return tf.transform.translation.x, tf.transform.translation.y, yaw

    def check_map(self, now: Time, linear: float, angular: float):
        """(reverse_blocked, turn_blocked, forward_blocked, reason) for the commanded motion; cached for
        check_period_s."""
        reversing, turning, forward = linear < 0.0, angular != 0.0, linear > 0.0
        if not (reversing or turning or forward):
            return False, False, False, "no motion"
        stamp, cached = self.map_check
        key = (math.copysign(1.0, linear) if linear else 0.0, math.copysign(1.0, angular) if turning else 0.0)
        if stamp is not None and cached[4] == key and (now - stamp).nanoseconds * 1e-9 < self.check_period:
            return cached[:4]
        grid_fresh = self.grid is not None and (now - self.grid_time).nanoseconds * 1e-9 <= self.map_timeout
        pose = self.map_pose() if grid_fresh else None
        reverse_blocked = turn_blocked = forward_blocked = False
        reasons = []
        if pose is None:
            # No remembered map or pose: backing up would be blind. Turning stays allowed. Forward is
            # left to the front scan gate before the first grid, blocked once a grid went stale.
            reverse_blocked = reversing
            forward_blocked = forward and self.grid is not None
            reason = "no fresh /mapping/traversability" if not grid_fresh else "no map -> base_link pose"
            if reversing or forward_blocked:
                reasons.append(reason)
        elif forward and turning and self.arc_turns and self.arc_clear(pose, linear, angular):
            reasons.append("arc clear")
        else:
            if forward:
                distance = max(self.min_forward_m, linear * self.horizon)
                points = swept_points(self.footprint, self.footprint_samples, linear_m=distance)
                values = grid_values(self.grid, pose, points)
                if np.any(values >= LETHAL):
                    forward_blocked = True
                    reasons.append("mapped hazard ahead" + where_blocked(pose, points, values >= LETHAL))
                elif np.any(values == UNKNOWN):
                    forward_blocked = True
                    reasons.append("unobserved ground ahead" + where_blocked(pose, points, values == UNKNOWN))
            if reversing:
                distance = max(self.min_reverse_m, abs(linear) * self.horizon)
                values = grid_values(self.grid, pose, swept_points(self.footprint, self.footprint_samples, linear_m=-distance))
                if np.any(values >= LETHAL):
                    reverse_blocked = True
                    reasons.append("mapped obstacle behind")
                elif np.any(values == UNKNOWN):
                    reverse_blocked = True
                    reasons.append("unobserved ground behind")
            if turning:
                angle = math.copysign(max(self.min_turn_rad, abs(angular) * self.horizon), angular)
                points = swept_points(self.turn_footprint, self.turn_samples, angle_rad=angle)
                values = grid_values(self.grid, pose, points)
                if np.any(values >= LETHAL):
                    turn_blocked = True
                    reasons.append("mapped obstacle in the turning sweep" + where_blocked(pose, points, values >= LETHAL))
        result = (reverse_blocked, turn_blocked, forward_blocked, ", ".join(reasons) or "clear", key)
        self.map_check = (now, result)
        return result[:4]

    def arc_clear(self, pose, linear: float, angular: float) -> bool:
        """The arc (linear, angular) newly covers no lethal cell with the padded footprint and no lethal or
        unobserved cell with the bare one, over the forward check distance max(min_forward_check_m, linear * horizon);
        False (old checks) when the arc turns by more than ARC_MAX_TURN_RAD over it."""
        # Same distance as the straight forward check. EXP_NAV_046: the duration min_forward_check_m / linear grew without
        # bound as linear -> 0 and the sweep filled 12.8 GB; a turn of more than ARC_MAX_TURN_RAD over that distance is
        # left to the old straight and in-place checks.
        duration = max(self.min_forward_m, linear * self.horizon) / linear
        if abs(angular) * duration > ARC_MAX_TURN_RAD:
            return False
        padded = grid_values(self.grid, pose,
                             arc_points(self.turn_footprint, self.turn_samples, linear, angular, duration))
        bare = grid_values(self.grid, pose,
                           arc_points(self.footprint, self.footprint_samples, linear, angular, duration))
        return not (np.any(padded >= LETHAL) or np.any(bare >= LETHAL) or np.any(bare == UNKNOWN))

    def scan_age(self, now: Time):
        if self.last_scan_stamp is None:
            return None
        return (now - self.last_scan_stamp).nanoseconds * 1e-9

    def scan_is_fresh(self, now: Time) -> bool:
        age = self.scan_age(now)
        return age is not None and -self.scan_timeout <= age <= self.scan_timeout

    def command_is_fresh(self, now: Time) -> bool:
        return (
            self.last_cmd_time is not None
            and (now - self.last_cmd_time).nanoseconds * 1e-9 <= self.timeout
        )

    def drive(self):
        now = self.get_clock().now()
        if now.nanoseconds == 0:
            return  # sim clock not started
        out = Twist()
        was_driving = not (self.stopped_by_watchdog or self.stopped_by_scan)
        self.stopped_by_watchdog = not self.command_is_fresh(now)
        self.stopped_by_scan = not self.scan_is_fresh(now)
        if was_driving and (self.stopped_by_watchdog or self.stopped_by_scan):
            age = self.scan_age(now)
            command_age = (now - self.last_cmd_time).nanoseconds * 1e-9
            detail = f"(scan age {'none' if age is None else f'{age:.3f}'} s, command age {command_age:.3f} s)"
            # rclpy forbids changing the severity of one log call site, hence two calls.
            if self.stopped_by_scan:
                self.get_logger().warn(f"actuator zeroed: scan not fresh {detail}")
            else:
                self.get_logger().info(f"actuator zeroed: command not fresh {detail}")
        if not (self.stopped_by_watchdog or self.stopped_by_scan):
            linear = clamp(self.last_cmd.linear.x, self.limits["max_linear_mps"])
            angular = clamp(self.last_cmd.angular.z, self.limits["max_angular_rps"])
            tilt = self.tilt(now)
            if tilt != self.tilt_state and tilt in ("warn", "stop", "stale"):
                self.get_logger().warn(f"tilt guard: {tilt} (roll {math.degrees(self.roll):.1f}, pitch "
                                       f"{math.degrees(self.pitch):.1f} deg)")
            self.tilt_state = tilt
            if tilt == "stop":
                linear, angular = min(linear, 0.0), 0.0  # back off the way it came, no turning
            elif tilt in ("warn", "stale"):
                linear = clamp(linear, self.tilt_slow * self.limits["max_linear_mps"])
                angular = clamp(angular, self.tilt_slow * self.limits["max_angular_rps"])
            if self.front_blocked:
                linear = min(linear, 0.0)  # back away and turn in place stay allowed
            if linear == 0.0 and self.turn_intent <= abs(angular) < self.min_turn_rps:
                # In-place turn below the track deadband would not move the rover at all.
                angular = math.copysign(self.min_turn_rps, angular)
            reverse_blocked, turn_blocked, forward_blocked, reason = self.check_map(now, linear, angular)
            state = (reverse_blocked, turn_blocked, forward_blocked)
            if state != (self.reverse_blocked, self.turn_blocked, self.forward_blocked) and any(state):
                blocked = [name for name, on in zip(("reverse", "turn", "forward"), state) if on]
                self.get_logger().warn(f"map gate: {' and '.join(blocked)} zeroed ({reason})")
            self.reverse_blocked, self.turn_blocked, self.forward_blocked = state
            self.map_reason = reason
            if reverse_blocked:
                linear = max(linear, 0.0)
            if forward_blocked:
                linear = min(linear, 0.0)
            if turn_blocked:
                angular = 0.0
            out.linear.x = ramp(self.output.linear.x, linear, self.max_linear_step)
            out.angular.z = ramp(self.output.angular.z, angular, self.max_angular_step)
        self.output = out
        self.actuator_pub.publish(out)

    def on_odometry(self, msg: Odometry):
        self.odometry_seen = True
        msg.header.frame_id = "odom"
        msg.child_frame_id = "base_link"
        msg.pose.covariance = self.pose_cov
        msg.twist.covariance = self.twist_cov
        self.odom_pub.publish(msg)

    def publish_status(self):
        now = self.get_clock().now()
        if self.stopped_by_scan:
            level, message = DiagnosticStatus.WARN, "no fresh /sensors/lidar/scan: actuator command zeroed"
        elif self.stopped_by_watchdog:
            level, message = DiagnosticStatus.WARN, "no fresh /cmd_vel: actuator command zeroed"
        elif self.front_blocked:
            level, message = DiagnosticStatus.WARN, "obstacle in front stop zone: forward motion zeroed"
        elif self.tilt_state == "stop":
            level, message = DiagnosticStatus.WARN, "tilt guard: roll/pitch at the stop limit, only reversing"
        elif self.reverse_blocked or self.turn_blocked or self.forward_blocked:
            level, message = DiagnosticStatus.WARN, f"map gate: {self.map_reason}: motion zeroed"
        else:
            level, message = DiagnosticStatus.OK, "driving"
        if not self.odometry_seen:
            level, message = DiagnosticStatus.ERROR, "no track odometry from adapter"
        status = DiagnosticStatus(
            level=level,
            name="rover_vehicle",
            message=message,
            hardware_id=f"{self.adapter}_adapter",
            values=[
                KeyValue(key="adapter", value=self.adapter),
                KeyValue(key="vehicle_model_revision", value=self.revision),
                KeyValue(key="command_timeout_s", value=str(self.timeout)),
                KeyValue(key="watchdog_stopped", value=str(self.stopped_by_watchdog)),
                KeyValue(key="scan_timeout_s", value=str(self.scan_timeout)),
                KeyValue(key="scan_age_s", value="none" if self.scan_age(now) is None else f"{self.scan_age(now):.3f}"),
                KeyValue(key="lidar_interlock_stopped", value=str(self.stopped_by_scan)),
                KeyValue(key="front_obstacle_blocked", value=str(self.front_blocked)),
                KeyValue(key="front_zone_points", value=str(self.front_points)),
                KeyValue(key="reverse_map_blocked", value=str(self.reverse_blocked)),
                KeyValue(key="turn_map_blocked", value=str(self.turn_blocked)),
                KeyValue(key="forward_map_blocked", value=str(self.forward_blocked)),
                KeyValue(key="tilt_state", value=self.tilt_state),
                KeyValue(key="roll_deg", value=f"{math.degrees(self.roll):.1f}"),
                KeyValue(key="pitch_deg", value=f"{math.degrees(self.pitch):.1f}"),
                KeyValue(key="map_gate", value=self.map_reason),
            ],
        )
        array = DiagnosticArray(status=[status])
        array.header.stamp = now.to_msg()
        self.status_pub.publish(array)

        battery = BatteryState()
        battery.header.stamp = now.to_msg()
        battery.percentage = self.battery_pct / 100.0
        battery.present = bool(self.battery_cfg["present"])
        battery.power_supply_status = BatteryState.POWER_SUPPLY_STATUS_DISCHARGING
        battery.power_supply_technology = BatteryState.POWER_SUPPLY_TECHNOLOGY_UNKNOWN
        nan = float("nan")
        battery.voltage = battery.current = battery.charge = battery.capacity = nan
        battery.design_capacity = nan
        self.battery_pub.publish(battery)


def battery_parameter_result(params, apply) -> SetParametersResult:
    """Validate battery_percentage (0..100) and apply it; other parameters pass unchanged."""
    for param in params:
        if param.name == "battery_percentage":
            value = float(param.value)
            if not 0.0 <= value <= 100.0:
                return SetParametersResult(successful=False, reason="battery_percentage must be within 0..100")
            apply(value)
    return SetParametersResult(successful=True)


def main():
    rclpy.init()
    node = RoverVehicle()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except RuntimeError:
        # Humble rclpy can fail to take a message while the SIGINT handler tears
        # the context down; only that shutdown race is ignored.
        if rclpy.ok():
            raise
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
