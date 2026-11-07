#!/usr/bin/env python3
"""rover_vehicle: final velocity consumer, watchdog and driver adapter boundary.

Consumes the final software-safe /cmd_vel (only Collision Monitor publishes it
in the integrated stack), clamps it to the configured limits, zeroes the
actuator output when the command is stale and forwards it to the selected
driver adapter. MVP R4 implements the Gazebo adapter: actuator output goes to
the simulation-private /sim/vehicle/cmd_vel, and Gazebo track odometry from
/sim/vehicle/odometry is republished as the contract /sensors/odometry/wheel
with configured covariance. Wheel odometry never publishes TF.

R7 adds the /sensors/lidar/scan freshness interlock here. Every number comes
from config/simulation/vehicle_model.yaml (simulation-only).
"""

from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from sensor_msgs.msg import BatteryState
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


def diagonal_covariance(diagonal):
    matrix = [0.0] * 36
    for index, value in enumerate(diagonal):
        matrix[index * 7] = float(value)
    return matrix


class RoverVehicle(Node):
    def __init__(self, **kwargs):
        super().__init__("rover_vehicle", **kwargs)
        model_file = self.declare_parameter("vehicle_model_file", "").value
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
        self.pose_cov = diagonal_covariance(model["odometry"]["pose_covariance_diagonal"])
        self.twist_cov = diagonal_covariance(model["odometry"]["twist_covariance_diagonal"])
        self.battery_cfg = model["battery"]
        self.revision = model["revision"]

        self.last_cmd = Twist()
        self.last_cmd_time = None
        self.stopped_by_watchdog = True
        self.odometry_seen = False

        self.actuator_pub = self.create_publisher(Twist, "/sim/vehicle/cmd_vel", 10)
        self.odom_pub = self.create_publisher(Odometry, "/sensors/odometry/wheel", SENSOR_STREAM)
        self.status_pub = self.create_publisher(DiagnosticArray, "/vehicle/status", STATE_RELIABLE)
        self.battery_pub = self.create_publisher(BatteryState, "/vehicle/battery", STATE_RELIABLE)
        self.create_subscription(Twist, "/cmd_vel", self.on_cmd, STATE_RELIABLE)
        self.create_subscription(Odometry, "/sim/vehicle/odometry", self.on_odometry, 10)
        self.create_timer(1.0 / float(model["watchdog"]["output_rate_hz"]), self.drive)
        self.create_timer(1.0, self.publish_status)

    def on_cmd(self, msg: Twist):
        self.last_cmd = msg
        self.last_cmd_time = self.get_clock().now()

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
        self.stopped_by_watchdog = not self.command_is_fresh(now)
        if not self.stopped_by_watchdog:
            out.linear.x = clamp(self.last_cmd.linear.x, self.limits["max_linear_mps"])
            out.angular.z = clamp(self.last_cmd.angular.z, self.limits["max_angular_rps"])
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
        if self.stopped_by_watchdog:
            level, message = DiagnosticStatus.WARN, "no fresh /cmd_vel: actuator command zeroed"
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
