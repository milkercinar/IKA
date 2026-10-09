#!/usr/bin/env python3
"""Runtime acceptance check for canonical velocity topic publishers."""

import argparse
import sys
import time

import rclpy


EXPECTED_FINAL = {"/cmd_vel": {"collision_monitor"}}
EXPECTED_FULL_CHAIN = {
    "/cmd_vel_nav": {"controller_server", "behavior_server"},
    "/cmd_vel_selected": {"twist_mux"},
    "/cmd_vel_smoothed": {"velocity_smoother"},
    **EXPECTED_FINAL,
}
EXPECTED_TYPE = "geometry_msgs/msg/Twist"


def publisher_names(node, topic):
    endpoints = node.get_publishers_info_by_topic(topic)
    names = {endpoint.node_name.lstrip("/") for endpoint in endpoints}
    non_global_namespaces = sorted(
        {endpoint.node_namespace for endpoint in endpoints if endpoint.node_namespace != "/"}
    )
    wrong_types = sorted(
        {endpoint.topic_type for endpoint in endpoints if endpoint.topic_type != EXPECTED_TYPE}
    )
    return names, non_global_namespaces, wrong_types


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--full-chain",
        action="store_true",
        help="also verify Nav2 candidate, mux and smoother publisher ownership",
    )
    parser.add_argument("--timeout", type=float, default=10.0)
    args = parser.parse_args()

    expected = EXPECTED_FULL_CHAIN if args.full_chain else EXPECTED_FINAL
    rclpy.init()
    node = rclpy.create_node("ika_velocity_authority_check")
    deadline = time.monotonic() + args.timeout
    last_observed = {}

    try:
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.2)
            all_match = True
            for topic, expected_names in expected.items():
                names, non_global_namespaces, wrong_types = publisher_names(node, topic)
                last_observed[topic] = (names, non_global_namespaces, wrong_types)
                if names != expected_names or non_global_namespaces or wrong_types:
                    all_match = False
            if all_match:
                for topic, expected_names in expected.items():
                    print(f"PASS {topic}: {sorted(expected_names)} ({EXPECTED_TYPE})")
                return 0

        for topic, expected_names in expected.items():
            names, non_global_namespaces, wrong_types = last_observed.get(
                topic, (set(), [], [])
            )
            print(
                f"FAIL {topic}: expected={sorted(expected_names)} "
                f"observed={sorted(names)} "
                f"non_global_namespaces={non_global_namespaces} "
                f"wrong_types={wrong_types}",
                file=sys.stderr,
            )
        return 1
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
