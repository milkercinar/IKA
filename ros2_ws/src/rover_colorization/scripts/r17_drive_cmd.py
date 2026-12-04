#!/usr/bin/env python3
"""Test-only drive pattern for the R17 drive recording (simulation only): straight runs and turns in place on the
final /cmd_vel, like test_sim_drive.py (in the integrated stack only Collision Monitor publishes /cmd_vel).
Phases are measured in simulation time (/clock): the simulation runs slower than real time.
Usage: r17_drive_cmd.py   (about 40 s of simulation time; ends with zero commands)
"""

import time

import rclpy
from geometry_msgs.msg import Twist
from rclpy.parameter import Parameter

# (seconds, linear m/s, angular rad/s): out 4 m, turn around, back, quarter turn, out again
PATTERN = [(10.0, 0.4, 0.0), (6.3, 0.0, 0.5), (10.0, 0.4, 0.0), (3.2, 0.0, 0.5), (8.0, 0.4, 0.0), (2.0, 0.0, 0.0)]


def main():
    rclpy.init()
    node = rclpy.create_node("r17_drive_cmd", parameter_overrides=[Parameter("use_sim_time", value=True)])
    pub = node.create_publisher(Twist, "/cmd_vel", 10)
    now = lambda: node.get_clock().now().nanoseconds * 1e-9
    while rclpy.ok() and now() <= 0.0:
        rclpy.spin_once(node, timeout_sec=0.1)
    for secs, v, w in PATTERN:
        end = now() + secs
        while rclpy.ok() and now() < end:
            m = Twist()
            m.linear.x, m.angular.z = v, w
            pub.publish(m)
            rclpy.spin_once(node, timeout_sec=0.05)
            time.sleep(0.05)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
