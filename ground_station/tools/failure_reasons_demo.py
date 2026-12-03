"""Show the Turkish mission failure reasons on the screen (GS-FAILURE-REASONS-001).

The Fake Rover never fails a navigate goal the way Gazebo does, so this tool plays the
rover for a moment: on the broker it publishes mission/status for a few short made-up
missions, each "running" then "failed" with one of the codes of ADR 2026-12-03, in the
exact form rover_gateway sends them (English detail ending "Stopped X.X m from the goal.").
Every message is checked against the contract first. Published with retain false, so
nothing stays on the broker. Nothing is sent to the rover; the Fake Rover keeps running.

    uv run --project ground_station/backend python ground_station/tools/failure_reasons_demo.py

Then look at "Görev durumu" (Operasyon), the history in "Görev Planlama" and the event log.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import uuid

import paho.mqtt.client as mqtt

from gs_backend.config import load_settings
from gs_backend.contract import Contract, utc_now

# (code, detail) exactly as rover_gateway/commands.py nav_abort_reason writes them.
CASES = [
    ("GOAL_OUTSIDE_MAP", "The goal lies outside the mapped area, Nav2 cannot plan there. Stopped 12.0 m from the goal."),
    ("GOAL_NOT_REACHED", "No drivable route to the goal after the retries (blocked or cut off). Stopped 5.2 m from the goal."),
    ("DEMO_NEW_CODE", "A code the screen does not know yet: it is shown as it is."),
    ("GOAL_NOT_TRAVERSABLE", "The goal cell is impassable on the traversability map (obstacle, slope above the limit, "
                             "step or drop); the rover drove as close as it could. Stopped 3.4 m from the goal."),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pause", type=float, default=3.0, help="seconds between two failures")
    args = parser.parse_args()

    settings = load_settings()
    contract = Contract(settings.repo_root, settings.rover_id)
    topic = contract["mission_status"]

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"gs-failure-demo-{int(time.time())}")
    if settings.mqtt_username:
        client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
    try:
        client.connect(settings.mqtt_host, settings.mqtt_port, keepalive=30)
    except OSError as exc:
        print(f"Broker {settings.mqtt_host}:{settings.mqtt_port} not reachable: {exc}", file=sys.stderr)
        return 2
    client.loop_start()

    def send(mission_id: str, state: str, detail: str, code: str | None) -> None:
        message = {
            "schema_version": contract.payload_schema_version,
            "message_id": str(uuid.uuid4()),
            "rover_id": settings.rover_id,
            "timestamp": utc_now(),
            "data": {"mission_id": mission_id, "state": state, "progress_percent": 0 if state == "running" else 40.0,
                     "detail": detail, "error_code": code},
        }
        errors = Contract.errors(topic, message)
        if errors:
            raise SystemExit(f"contract error: {errors}")
        client.publish(topic.path, json.dumps(message), qos=1, retain=False).wait_for_publish(5)

    for i, (code, detail) in enumerate(CASES):
        mission_id = f"demo{i + 1}-{uuid.uuid4().hex[:6]}"
        send(mission_id, "running", "Navigating to local-map target", None)
        time.sleep(0.5)
        send(mission_id, "failed", detail, code)
        print(f"OK  {mission_id}: failed {code}")
        time.sleep(args.pause)

    client.loop_stop()
    client.disconnect()
    print(f"Bitti: {len(CASES)} başarısız görev gönderildi (rover {settings.rover_id}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
