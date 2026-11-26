"""Replay the AI team's recorded detections over MQTT, without Gazebo (test helper).

Reads ai/samples/ground_station_v0.1/detections.jsonl (one perception/detections
message per line, recorded in Gazebo = SIMULATED data) and publishes each line
to rover/<ROVER_ID from .env>/perception/detections, so the Ground Station shows
them as if the rover were sending them live.

For every line only the envelope is renewed, the detections stay exactly as recorded:
- rover_id  -> ROVER_ID from .env (the backend drops messages of other rovers)
- message_id -> a new uuid (the backend drops a message_id it has already seen)
- timestamp -> now (the recording time is a few hours/days old)
The waits between messages follow the recorded simulation clock
(detections_index.csv), so the replay runs at the original speed.

Example, from ros2_ws/src/rover_mock/standalone with a broker running:
    uv run --locked --python 3.10 rover-mock-detections --loop
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import time
import uuid
from pathlib import Path

import paho.mqtt.client as mqtt

from .contract import Contract, find_repo_root, load_env, utc_now

log = logging.getLogger("rover_mock.detections")

DEFAULT_SAMPLE = Path("ai/samples/ground_station_v0.1")
DEFAULT_PERIOD_S = 0.2  # used when there is no index file
MAX_GAP_S = 2.0  # a long pause in the recording is shortened to this


def load_messages(sample_dir: Path) -> list[dict]:
    """All recorded messages, in file order."""
    lines = (sample_dir / "detections.jsonl").read_text().splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def load_gaps(sample_dir: Path, messages: list[dict]) -> list[float]:
    """Seconds to wait before each message, from the recorded simulation clock."""
    index = sample_dir / "detections_index.csv"
    if not index.is_file():
        return [0.0] + [DEFAULT_PERIOD_S] * (len(messages) - 1)
    with index.open() as f:
        stamps = {row["message_id"]: int(row["ros_stamp_ns_simulation"]) for row in csv.DictReader(f)}
    gaps = [0.0]
    for before, after in zip(messages, messages[1:]):
        a, b = stamps.get(before["message_id"]), stamps.get(after["message_id"])
        gap = (b - a) / 1e9 if a is not None and b is not None else DEFAULT_PERIOD_S
        gaps.append(min(max(gap, 0.0), MAX_GAP_S))
    return gaps


def renew(message: dict, rover_id: str) -> dict:
    """Same detections, new envelope (rover_id, message_id, timestamp)."""
    return {**message, "rover_id": rover_id, "message_id": str(uuid.uuid4()), "timestamp": utc_now()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Replay recorded perception/detections over MQTT")
    parser.add_argument("--sample", help=f"sample folder (default: <repo>/{DEFAULT_SAMPLE})")
    parser.add_argument("--loop", action="store_true", help="start again at the end, until Ctrl+C")
    parser.add_argument("--speed", type=float, default=1.0, help="2 = twice as fast")
    parser.add_argument("--host", help="override MQTT_HOST from .env")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")

    repo_root = find_repo_root()
    env = load_env(repo_root)
    rover_id = env.get("ROVER_ID")
    if not rover_id:
        raise SystemExit("ROVER_ID is missing in .env")
    contract = Contract(repo_root, rover_id)
    topic = contract["perception_detections"]

    sample_dir = Path(args.sample) if args.sample else repo_root / DEFAULT_SAMPLE
    messages = load_messages(sample_dir)
    gaps = load_gaps(sample_dir, messages)
    log.info("%d recorded messages from %s (SIMULATED data)", len(messages), sample_dir)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"detections-replay-{rover_id}")
    if env.get("MQTT_USERNAME"):
        client.username_pw_set(env["MQTT_USERNAME"], env.get("MQTT_PASSWORD") or None)
    client.connect(args.host or env.get("MQTT_HOST") or "127.0.0.1", int(env.get("MQTT_PORT") or 1883))
    client.loop_start()
    try:
        while True:
            for message, gap in zip(messages, gaps):
                time.sleep(gap / args.speed)
                out = renew(message, rover_id)
                errors = contract.errors(topic, out)
                if errors:  # never publish something the backend would reject anyway
                    log.warning("skipping invalid line: %s", errors)
                    continue
                client.publish(topic.path, json.dumps(out), qos=topic.qos, retain=topic.retain)
                found = ", ".join(d["class_id"] for d in out["data"]["detections"]) or "-"
                log.info("sent %s", found)
            if not args.loop:
                break
    except KeyboardInterrupt:
        pass
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
