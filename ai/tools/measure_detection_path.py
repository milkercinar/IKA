#!/usr/bin/env python3
"""W08: measure the detection path ROS -> Gateway -> MQTT (deadlines.pdf AI W08). Read-only probe.

Listens at both ends on one machine and matches the messages by content (ai/tools/detection_path.py):
- ROS: /perception/detections (receive wall time; image age = /clock minus the image stamp);
- MQTT: rover/{rover_id}/perception/detections (receive wall time; each payload checked against
  interfaces/schemas/perception_detections.schema.json).

Reports message counts and rates, messages not forwarded, MQTT messages without a ROS source,
schema errors, Gateway transit (MQTT receive - ROS receive, wall clock), detector image age
(simulation clock), their sum, and a wall-clock end-to-end estimate (image age divided by the measured
real-time factor, plus transit). The Ground Station's own display delay is not included. Transit
resolution is limited by the probe's own receive delay (a few ms; see negative_transit).

    python3 ai/tools/measure_detection_path.py --duration-s 60 --out /data/ika/experiments/W08/run1.json
Env: ROVER_ID, MQTT_HOST (127.0.0.1), MQTT_PORT (1883), as for the Gateway.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detection_path import Observation, summarize  # noqa: E402

REPO = Path(__file__).resolve().parents[2]


def ros_detections(msg) -> tuple:
    out = []
    for det in msg.detections:
        if not det.results:
            continue
        best = max(det.results, key=lambda r: r.hypothesis.score)
        out.append((best.hypothesis.class_id, float(best.hypothesis.score), det.bbox.center.position.x,
                    det.bbox.center.position.y, det.bbox.size_x, det.bbox.size_y))
    return tuple(out)


def mqtt_detections(data: dict) -> tuple:
    return tuple((d["class_id"], float(d["confidence"]), d["bbox_px"]["center_x"], d["bbox_px"]["center_y"],
                  d["bbox_px"]["width"], d["bbox_px"]["height"]) for d in data.get("detections", []))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--duration-s", type=float, default=60.0)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-delay-ms", type=float, default=2000.0)
    parser.add_argument("--policy", choices=("fifo", "newest"), default="newest",
                        help="newest: the Gateway (newest list wins, rate limited); fifo: a forward-everything bridge")
    parser.add_argument("--raw", type=Path, help="also write every observation (for auditing the matching)")
    parser.add_argument("--rover-id", default=os.environ.get("ROVER_ID", ""))
    parser.add_argument("--mqtt-host", default=os.environ.get("MQTT_HOST", "127.0.0.1"))
    parser.add_argument("--mqtt-port", type=int, default=int(os.environ.get("MQTT_PORT", "1883")))
    args = parser.parse_args()
    if not args.rover_id:
        raise SystemExit("ROVER_ID missing (env or --rover-id)")

    import jsonschema
    import paho.mqtt.client as mqtt
    import rclpy
    from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
    from rclpy.executors import MultiThreadedExecutor
    from rclpy.parameter import Parameter
    from rclpy.qos import QoSProfile, ReliabilityPolicy
    from rosgraph_msgs.msg import Clock
    from vision_msgs.msg import Detection2DArray
    import yaml

    contract = yaml.safe_load((REPO / "compatibility" / "mqtt_contract.yaml").read_text(encoding="utf-8"))
    entry = contract["topics"]["perception_detections"]
    topic = entry["path"].replace("{rover_id}", args.rover_id)
    schema = json.loads((REPO / entry["schema"]).read_text(encoding="utf-8"))
    # Same fallback as the Gateway's loader (rover_gateway/contract.py): jsonschema 3.2 in the Jammy images
    # has no 2020-12 class; the schema keywords used here are identical in draft 7.
    validator = getattr(jsonschema, "Draft202012Validator", jsonschema.Draft7Validator)(
        schema, format_checker=jsonschema.FormatChecker())

    lock = threading.Lock()
    ros_obs, mqtt_obs, versions = [], [], set()
    schema_errors = [0]
    sim_clock = [None, None, None]   # latest sim ns, first (wall, sim), last (wall, sim)

    def on_mqtt(_client, _userdata, message):
        wall = time.time_ns()
        try:
            payload = json.loads(message.payload)
        except ValueError:
            with lock:
                schema_errors[0] += 1
            return
        errors = list(validator.iter_errors(payload))
        with lock:
            if errors or payload.get("rover_id") != args.rover_id:
                schema_errors[0] += 1
            data = payload.get("data", {})
            versions.add((data.get("source", {}).get("model_version"), data.get("source", {}).get("dataset_version")))
            mqtt_obs.append(Observation(wall, mqtt_detections(data)))

    client = mqtt.Client(client_id=f"ika-w08-probe-{os.getpid()}")
    if os.environ.get("MQTT_USERNAME"):
        client.username_pw_set(os.environ["MQTT_USERNAME"], os.environ.get("MQTT_PASSWORD"))
    client.on_message = on_mqtt
    client.on_connect = lambda c, *_: c.subscribe(topic, qos=entry["qos"])
    client.connect(args.mqtt_host, args.mqtt_port)
    client.loop_start()

    rclpy.init()
    node = rclpy.create_node("w08_detection_path_probe", parameter_overrides=[Parameter("use_sim_time", value=True)])

    def on_clock(msg):
        ns = msg.clock.sec * 10**9 + msg.clock.nanosec
        wall = time.time_ns()
        sim_clock[0] = ns
        if sim_clock[1] is None:
            sim_clock[1] = (wall, ns)
        sim_clock[2] = (wall, ns)

    def on_ros(msg):
        wall = time.time_ns()
        stamp = msg.header.stamp.sec * 10**9 + msg.header.stamp.nanosec
        age = (sim_clock[0] - stamp) / 1e6 if sim_clock[0] is not None else None
        with lock:
            ros_obs.append(Observation(wall, ros_detections(msg), age))

    # Own callback groups and threads: the high-rate /clock must never delay or overflow the detections
    # queue (a single-threaded first version missed ROS messages and counted them as not forwarded).
    node.create_subscription(Clock, "/clock", on_clock, 10, callback_group=MutuallyExclusiveCallbackGroup())
    node.create_subscription(Detection2DArray, "/perception/detections", on_ros,
                             QoSProfile(depth=100, reliability=ReliabilityPolicy.RELIABLE),
                             callback_group=MutuallyExclusiveCallbackGroup())
    executor = MultiThreadedExecutor(num_threads=3)
    executor.add_node(node)
    threading.Thread(target=executor.spin, daemon=True).start()
    start = time.time()
    time.sleep(args.duration_s)
    # Both ends keep listening while in-flight MQTT messages arrive, so that every late MQTT message has its
    # ROS source recorded; ROS messages younger than max_delay at the end are not counted as lost (summarize).
    time.sleep(args.max_delay_ms / 1000)
    end = time.time()
    executor.shutdown()
    client.loop_stop()
    client.disconnect()
    node.destroy_node()
    rclpy.try_shutdown()

    with lock:
        rtf = None
        if sim_clock[1] and sim_clock[2] and sim_clock[2][0] > sim_clock[1][0]:
            rtf = round((sim_clock[2][1] - sim_clock[1][1]) / (sim_clock[2][0] - sim_clock[1][0]), 3)
        result = summarize(sorted(ros_obs, key=lambda o: o.wall_ns), sorted(mqtt_obs, key=lambda o: o.wall_ns),
                           schema_errors[0], end - start, args.max_delay_ms, real_time_factor=rtf,
                           policy=args.policy)
        result.update({"rover_id": args.rover_id, "mqtt_topic": topic, "real_time_factor": rtf,
                       "versions_seen": sorted([list(v) for v in versions]),
                       "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.raw:
        args.raw.parent.mkdir(parents=True, exist_ok=True)
        args.raw.write_text(json.dumps({"ros": [[o.wall_ns, o.image_age_ms, o.detections] for o in ros_obs],
                                        "mqtt": [[o.wall_ns, None, o.detections] for o in mqtt_obs]}) + "\n", encoding="utf-8")
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
