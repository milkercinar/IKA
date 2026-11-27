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

---

*Results, added after the confirmation runs. The sections above are unchanged since `d75fb16`.*

## Ortam

- Experiment ID `EXP_AI_010`, 2026-11-27. Owner Mustafa İlker Çınar; executed by ekip.
- Branch `feature/ai-exp-ai-010-w08`. It is based on `origin/develop` with R11 wired (`c920a0e`) and contains the stand-in-free tooling of PR #38.
- Images: `ika-dev-sim` `3364dccd86d3` (onnxruntime 1.23.2); broker `eclipse-mosquitto:2.0.18`.
- Hardware: laptop (i7-11800H CPU onnxruntime).
- Raw recordings: `$IKA_DATA_ROOT/experiments/W08_detection_path/EXP_AI_010_*` (not in Git).
- Metrics: `metrics_{S,T,S2,T2}.json` and `metrics_{S,T}_posthoc_newest.json`.

## Prosedür

```bash
BRIDGE=gateway bash ai/tools/run_detection_path_check.sh EXP_AI_010_S2
BRIDGE=gateway bash ai/tools/run_detection_path_check.sh EXP_AI_010_T2 "{linear: {x: 0.15}, angular: {z: 0.4}}"
```

S and T were run the same way before the matcher change, with `fifo` matching.

## Sonuç

| Run | Matching | ROS lists / MQTT msgs | Matched | MQTT without source | Schema errors | MQTT rate (ROS rate) | Transit p50 / p95 / max | Wall-clock end-to-end p50 / p95 | Sim speed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S static | fifo (pre-registered) | 372 / 305 | 305 | 0 | 0 | 4.91 Hz (5.99) | 112 / 286 / 562 ms | 0.37 / 0.53 s | 0.63× |
| T turning | fifo (pre-registered) | 373 / 305 | 305 | 0 | 0 | 4.91 Hz (6.01) | 692 / 1972 / 2000 ms | 0.97 / 2.25 s | 0.60× |
| **S2 static** | newest (confirmation) | 364 / 300 | 296 | **4 (1.33 %)** | 0 | 4.83 Hz (5.87) | 72 / **147** / 175 ms | 0.33 / **0.46** s | 0.61× |
| **T2 turning** | newest (confirmation) | 363 / 308 | 306 | 2 (0.65 %) | 0 | 4.96 Hz (5.85) | 79 / **159** / 204 ms | 0.34 / **0.48** s | 0.60× |

**Pre-registered verdicts**

| Run | G1 schema / source | G2 rate | G3 transit p95 ≤ 350 ms | G4 end-to-end p95 ≤ 1.0 s |
| --- | --- | --- | --- | --- |
| S | pass | pass | pass (286) | pass (0.53 s) |
| T | pass | pass | **fail** (1972, matcher artefact) | **fail** (2.25 s, matcher artefact) |
| S2 | **fail** (1.33 % > 1 %) | pass | pass (147) | pass (0.46 s) |
| T2 | pass (0.65 %) | pass | pass (159) | pass (0.48 s) |

**Post-hoc re-analysis of S and T with `newest` matching** (not a verdict): transit p95 157 / 150 ms; end-to-end p95 0.44 / 0.47 s; 2 MQTT messages without a source in each.

**Diagnosis of the MQTT messages without a source** (post-hoc). Six cases were inspected in S2/T2: S2 indices 33, 184, 206, 259 and T2 indices 167, 307.
- Each has a ROS list of **identical content** 0.19–0.53 s earlier. That list had been taken by the neighbouring pair: in a static scene consecutive lists are identical, and the 20 ms skew window can pair a message with a newer identical list.
- T2's message 307 is the last one, at the very end of the window.

No message with genuinely different content was found. G1 in S2 is nevertheless reported as failed: the matcher was not tuned again after seeing these results.

**What W08 shows** (simulation, one laptop, local broker):
- **Schema.** Every MQTT detection message was schema-valid (0 errors in 1 218 messages over four runs).
- **Rate.** The Gateway sends at its designed rate: 4.8–5.0 Hz from a detector producing about 5.9–6.0 Hz. About 15–18 % of ROS lists are skipped by design (newest list wins).
- **Delay.** Detection → MQTT adds about 70–80 ms median and about 150–160 ms p95: the 0.1 s flush timer plus the 0.19 s minimum period. From camera image to MQTT, the wall-clock estimate is about 0.33–0.34 s median and 0.46–0.48 s p95. Most of it is detector inference on the laptop CPU.
- **Turning versus static.** There is no difference (S2 against T2).

## Limitations / Threats to Validity

- **Matching is inferred.** The ROS list and the MQTT message share no identifier, so matching relies on content and order. Identical consecutive lists make it ambiguous; this gave both the pre-registered tool's artefact (T) and the borderline G1 (S2).
  - Exact matching would need the payload to carry the image stamp. That is a schema change (ADR), proposed here only as an option.
- **Laptop simulation.** The simulation ran at about 0.6× real time. Image age is converted with the measured factor.
- **Local broker.** No radio or Wi-Fi link was measured, and the Ground Station display delay is not included.
- **One run per condition** after the confirmation.

## Sonraki adım

- Carry the S2/T2 numbers into the W09 report (`docs/06_ai_perception/AI_METRICS_REPORT_W09.md` §4b).
- Repeat on the `sim-v0.1` candidate once Rover Core confirms it.
- Zeynep: the Ground Station display delay can be added on her side.
