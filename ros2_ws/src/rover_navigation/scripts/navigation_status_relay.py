#!/usr/bin/env python3
"""Contract /navigation/status from Nav2's NavigateToPose action status (MVP R8).

bt_navigator publishes the goal states of navigate_to_pose on the action's
internal status topic; the ROS contract (1.4.0) names /navigation/status
(action_msgs/GoalStatusArray, state_reliable) as the navigation state output.
This node only forwards: it never sends goals or velocity commands.
"""

import rclpy
from action_msgs.msg import GoalStatusArray
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy

# rcl_action_qos_profile_status_default
ACTION_STATUS = QoSProfile(
    depth=1, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
)
# compatibility/qos_profiles.yaml state_reliable
STATE_RELIABLE = QoSProfile(
    depth=10, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.VOLATILE,
)


class NavigationStatusRelay(Node):
    def __init__(self):
        super().__init__("navigation_status_relay")
        source = self.declare_parameter("source_topic", "/navigate_to_pose/_action/status").value
        self.publisher = self.create_publisher(GoalStatusArray, "/navigation/status", STATE_RELIABLE)
        self.create_subscription(GoalStatusArray, source, self.publisher.publish, ACTION_STATUS)


def main():
    rclpy.init()
    node = NavigationStatusRelay()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
