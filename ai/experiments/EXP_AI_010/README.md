# EXP_AI_010 — Detection path ROS → Gateway → MQTT (W08)

Status: PRE-REGISTERED (2026-11-27). The method and targets below are committed and pushed before any recording, and are not edited afterwards. Results are added below them.

## Question

`deadlines.pdf` AI W08: "measure the ROS / Gateway / GCS conversion of the AI outputs end to end". Since `c920a0e` (Rover Core, R11) the Gateway forwards `/perception/detections` to MQTT `rover/{rover_id}/perception/detections` with the AI translation `rover_gateway/detections.py`.

Do the detections reach MQTT:
- complete;
- schema-valid;
- at the designed rate;
- quickly enough for an operator?

The Ground Station's own display delay is Zeynep's side and is not measured here.

## Pre-registered method

**Setup.**
- Simulation: `rover_bringup sim.launch.py headless:=true detections:=true` (finetuned model, threshold 0.40).
- Gateway: started separately with `rover_gateway telemetry.launch.py detections:=true`, `ROVER_MODE=gazebo`.
- Broker: `eclipse-mosquitto:2.0.18` in the simulation container's network.
- Test objects: `ai/tools/spawn_test_objects.sh` (person, backpack, red box).
- Tool: `ai/tools/run_detection_path_check.sh` with `BRIDGE=gateway`. No stand-in bridge runs.

**Probe.** `ai/tools/measure_detection_path.py`, 60 s per run. It listens to `/perception/detections` and to the MQTT topic on the same machine and matches the messages by content and order (`ai/tools/detection_path.py`).

**Runs.**
- S: rover static.
- T: rover turning, `/cmd_vel` 0.15 m/s + 0.4 rad/s.

There is one run each, with a fresh simulation per run.

**Gateway design** (`telemetry_node.py`): the newest list wins and is sent at most every 0.19 s, flushed by a 0.1 s timer. A detector running faster than 5 Hz therefore has lists skipped by design, and the transit includes up to about 0.3 s of waiting.

## Pre-registered targets (per run)

| # | Target |
| --- | --- |
| G1 | 0 schema errors, and ≤ 1 % of MQTT messages (inside the ROS window) without a ROS source |
| G2 | MQTT message rate ≥ 0.9 × min(ROS detection rate, 5 Hz) |
| G3 | Gateway transit (MQTT receive − ROS receive, wall clock) p95 ≤ 350 ms |
| G4 | Wall-clock end-to-end estimate p95 ≤ 1.0 s. This is the detector's image age divided by the measured simulation speed, plus the transit. |

ROS lists not forwarded are reported and attributed to the rate limit when G2 holds; they are not a target.

## Known limits (declared before running)

- Laptop CPU, simulation slower than real time; image age is converted with the measured real-time factor.
- One machine, local broker: there are no network hops between the rover and the Ground Station. The Wi-Fi or radio link is TBD and not measured.
- The probe's transit resolution is a few milliseconds.

---

*Added 2026-11-27 after runs S and T, before any confirmation run. The sections above are unchanged since `b7d296d`.*

## Tool deviation found in runs S and T, and pre-registered confirmation runs

**What happened.** In run T the transit came out at median 0.69 s and maximum 1.9997 s, pinned at the matcher's 2 s window. The raw recordings explain it:
- The pre-registered matcher pairs each MQTT message with the **earliest** unmatched ROS list of the same content. That is right for a bridge that forwards every list.
- The Gateway is a **newest-wins** forwarder. It skips lists, and during the turn 266 of 373 lists were identical (empty). Pairing with the earliest identical list therefore drifts back in time and inflates the transit.

**Change.** `ai/tools/detection_path.py` adds `match_newest()`: the source is the **latest** ROS list of the same content received no more than 20 ms after the MQTT message. It is covered by a new unit test (10/10). `measure_detection_path.py --policy newest` is now the default; the stand-in bridge keeps `fifo`.

**How S and T are reported.** Runs S and T keep their pre-registered (fifo) verdicts in the results. The newest-policy re-analysis of their recordings is reported as post-hoc only.

**Pre-registered confirmation.** Two new runs, S2 (static) and T2 (turning), with the same setup, duration and targets G1–G4, analysed with `--policy newest`. Their verdict is the W08 result for the newest-wins Gateway.
