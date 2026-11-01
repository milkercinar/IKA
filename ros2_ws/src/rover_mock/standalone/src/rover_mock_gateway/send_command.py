"""Send one schema-valid command to the rover named in .env (test helper).

Stands in for the Ground Station backend until it exists. Examples, from ros2_ws/src/rover_mock/standalone:
    uv run --python 3.10 rover-mock-send navigate 5 3
    uv run --python 3.10 rover-mock-send survey 0,0 12,0 12,8 0,8
    uv run --python 3.10 rover-mock-send stop
    uv run --python 3.10 rover-mock-send return_home
"""

from __future__ import annotations

import argparse
import json
import sys
import uuid

import paho.mqtt.client as mqtt

from .contract import Contract, envelope, find_repo_root, load_env


def main() -> None:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--mission-id", help="default: new mission-xxxxxx id")
    common.add_argument("--message-id", help="reuse a message_id to test dedupe")
    common.add_argument("--host", help="override MQTT_HOST from .env")
    parser = argparse.ArgumentParser(description="Send an IKA command over MQTT")
    sub = parser.add_subparsers(dest="command", required=True)
    nav = sub.add_parser("navigate", parents=[common], help="local_map target in metres")
    nav.add_argument("x", type=float)
    nav.add_argument("y", type=float)
    nav.add_argument("yaw", type=float, nargs="?", default=0.0, help="radians")
    survey = sub.add_parser("survey", parents=[common], help="local_map polygon corners X,Y")
    survey.add_argument("corners", nargs="+", help="at least 3 corners, e.g. 0,0 12,0 12,8")
    survey.add_argument("--policy", default="survey-policy-v0.1", help="policy_version")
    stop = sub.add_parser("stop", parents=[common])
    stop.add_argument("--reason", default="operator_request",
                      choices=["operator_request", "safety_request", "mission_cancel"])
    home = sub.add_parser("return_home", parents=[common])
    home.add_argument("--reason", default="operator_request",
                      choices=["operator_request", "mission_complete", "low_battery",
                               "safety_request"])
    args = parser.parse_args()

    repo_root = find_repo_root()
    env = load_env(repo_root)
    rover_id = env["ROVER_ID"]
    contract = Contract(repo_root, rover_id)
    mission_id = args.mission_id or f"mission-{uuid.uuid4().hex[:6]}"

    if args.command == "navigate":
        key = "command_navigate"
        data = {"mission_id": mission_id, "coordinate_system": "local_map", "frame_id": "map",
                "target": {"x_m": args.x, "y_m": args.y, "yaw_rad": args.yaw}}
    elif args.command == "stop":
        key = "command_stop"
        data = {"mission_id": mission_id, "reason": args.reason}
    elif args.command == "survey":
        key = "command_survey_area"
        boundary = []
        for corner in args.corners:
            x, y = (float(v) for v in corner.split(","))
            boundary.append({"x_m": x, "y_m": y})
        data = {"mission_id": mission_id, "coordinate_system": "local_map", "frame_id": "map",
                "boundary": boundary, "policy_version": args.policy}
    else:
        key = "command_return_home"
        data = {"mission_id": mission_id, "home_reference": "configured_home",
                "reason": args.reason}

    topic = contract[key]
    message = envelope(rover_id, data)
    if args.message_id:
        message["message_id"] = args.message_id
    errors = contract.errors(topic, message)
    if errors:
        sys.exit(f"Refusing to send invalid command: {errors}")

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if env.get("MQTT_USERNAME"):
        client.username_pw_set(env["MQTT_USERNAME"], env.get("MQTT_PASSWORD") or None)
    client.connect(args.host or env.get("MQTT_HOST") or "127.0.0.1",
                   int(env.get("MQTT_PORT") or 1883))
    client.loop_start()
    info = client.publish(topic.path, json.dumps(message), qos=topic.qos, retain=topic.retain)
    info.wait_for_publish(timeout=5)
    client.loop_stop()
    client.disconnect()
    print(f"sent {args.command} -> {topic.path}")
    print(f"  mission_id={mission_id} message_id={message['message_id']}")


if __name__ == "__main__":
    main()
