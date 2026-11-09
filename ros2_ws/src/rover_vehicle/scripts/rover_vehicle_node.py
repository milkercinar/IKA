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
"""

import math

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from sensor_msgs.msg import BatteryState, LaserScan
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
        self.pose_cov = diagonal_covariance(model["odometry"]["pose_covariance_diagonal"])
        self.twist_cov = diagonal_covariance(model["odometry"]["twist_covariance_diagonal"])
        self.battery_cfg = model["battery"]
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
        self.create_subscription(Odometry, "/sim/vehicle/odometry", self.on_odometry, 10)
        self.create_timer(period, self.drive)
        self.create_timer(1.0, self.publish_status)

    def on_cmd(self, msg: Twist):
        self.last_cmd = msg
        self.last_cmd_time = self.get_clock().now()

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
        count = 0
        for index, distance in enumerate(msg.ranges):
            if not (msg.range_min <= distance <= msg.range_max) or not math.isfinite(distance):
                continue
            angle = msg.angle_min + index * msg.angle_increment
            x, y = distance * math.cos(angle), distance * math.sin(angle)
            if x_min <= x <= x_max and y_min <= y <= y_max:
                count += 1
        blocked = count >= self.front_min_points
        if blocked != self.front_blocked:
            if blocked:
                self.get_logger().warn(f"obstacle in front stop zone ({count} scan points): forward motion zeroed")
            else:
                self.get_logger().info("front stop zone clear: forward motion allowed")
        self.front_points, self.front_blocked = count, blocked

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
            if self.front_blocked:
                linear = min(linear, 0.0)  # back away and turn in place stay allowed
            out.linear.x = ramp(self.output.linear.x, linear, self.max_linear_step)
            out.angular.z = ramp(
                self.output.angular.z, clamp(self.last_cmd.angular.z, self.limits["max_angular_rps"]), self.max_angular_step
            )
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
            ],
        )
        array = DiagnosticArray(status=[status])
        array.header.stamp = now.to_msg()
        self.status_pub.publish(array)

        battery = BatteryState()
        battery.header.stamp = now.to_msg()
        battery.percentage = float(self.battery_cfg["percentage"]) / 100.0
        battery.present = bool(self.battery_cfg["present"])
        battery.power_supply_status = BatteryState.POWER_SUPPLY_STATUS_DISCHARGING
        battery.power_supply_technology = BatteryState.POWER_SUPPLY_TECHNOLOGY_UNKNOWN
        nan = float("nan")
        battery.voltage = battery.current = battery.charge = battery.capacity = nan
        battery.design_capacity = nan
        self.battery_pub.publish(battery)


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
