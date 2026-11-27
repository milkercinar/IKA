"""Matching and statistics for the W08 detection-path measurement (pure Python, no ROS/MQTT imports).

A ROS /perception/detections message and the MQTT perception/detections message the Gateway makes
from it share no id. (In a static scene many consecutive messages are identical, so order matters.) They are matched by content and order: same detections (class, confidence and
box within small tolerances, because the Gateway rounds) and the MQTT message arrives after the ROS
message and within max_delay. MQTT QoS 0 keeps per-publisher order, so matching is greedy in order;
a ROS message passed over by a later match was not forwarded (dropped, rate-limited or lost).

Used by measure_detection_path.py; tested by test_detection_path.py.
"""

from __future__ import annotations

from dataclasses import dataclass
import math

Detection = tuple[str, float, float, float, float, float]   # class, confidence, cx, cy, w, h


@dataclass
class Observation:
    wall_ns: int                       # receive time, host wall clock
    detections: tuple[Detection, ...]
    image_age_ms: float | None = None  # ROS side only: simulation clock minus the image stamp


def same(a: tuple[Detection, ...], b: tuple[Detection, ...], conf_tol: float = 1e-3, px_tol: float = 0.02) -> bool:
    if len(a) != len(b):
        return False
    for (ca, sa, *ba), (cb, sb, *bb) in zip(a, b):
        if ca != cb or abs(sa - sb) > conf_tol or any(abs(x - y) > px_tol for x, y in zip(ba, bb)):
            return False
    return True


def match(ros: list[Observation], mqtt: list[Observation], max_delay_ms: float = 2000.0,
          skew_ms: float = 200.0) -> list[tuple[int, int]]:
    """Pairs (ros index, mqtt index) in arrival order; both lists sorted by wall_ns.

    skew_ms: the Gateway can receive a ROS message before the probe does, and with millisecond transit
    the MQTT copy can then reach the probe first; such a pair has a small negative transit and is
    still matched (the probe's resolution limit, reported as negative_transit)."""
    pairs, start = [], 0
    for j, m in enumerate(mqtt):
        for i in range(start, len(ros)):
            r = ros[i]
            delay_ms = (m.wall_ns - r.wall_ns) / 1e6
            if delay_ms < -skew_ms:
                break                   # ROS messages this much after the MQTT message cannot be its source
            if delay_ms <= max_delay_ms and same(r.detections, m.detections):
                pairs.append((i, j))
                start = i + 1
                break
    return pairs


def match_newest(ros: list[Observation], mqtt: list[Observation], max_delay_ms: float = 2000.0,
                 skew_ms: float = 20.0) -> list[tuple[int, int]]:
    """Pairs for a newest-wins forwarder (the Gateway keeps only the newest list and sends it at most every
    0.19 s, EXP_AI_010): each MQTT message's source is the LATEST ROS message with the same content received
    no later than skew_ms after it, and after the previous pair. Matching to the earliest identical message
    (match()) is right for a forward-everything bridge but inflates the transit when lists are skipped and
    many consecutive lists are identical (empty lists while turning), as found in EXP_AI_010."""
    pairs, floor = [], 0
    for j, m in enumerate(mqtt):
        best = None
        for i in range(floor, len(ros)):
            delay_ms = (m.wall_ns - ros[i].wall_ns) / 1e6
            if delay_ms < -skew_ms:
                break
            if delay_ms <= max_delay_ms and same(ros[i].detections, m.detections):
                best = i                # keep the latest one
        if best is not None:
            pairs.append((best, j))
            floor = best + 1
    return pairs


def stats(values) -> dict:
    v = sorted(float(x) for x in values if x is not None and math.isfinite(x))
    if not v:
        return {"n": 0}

    def pct(p):
        k = (len(v) - 1) * p / 100
        lo, hi = math.floor(k), math.ceil(k)
        return v[lo] + (v[hi] - v[lo]) * (k - lo)
    return {"n": len(v), "mean": round(sum(v) / len(v), 2), "p50": round(pct(50), 2), "p95": round(pct(95), 2),
            "max": round(v[-1], 2)}


def summarize(ros: list[Observation], mqtt: list[Observation], schema_errors: int, duration_s: float,
              max_delay_ms: float = 2000.0, skew_ms: float = 200.0, real_time_factor: float | None = None,
              policy: str = "fifo") -> dict:
    """policy: "fifo" for a bridge that forwards every list (match), "newest" for the Gateway (match_newest)."""
    # MQTT messages that arrived before the first ROS message (the ROS subscription is still being discovered
    # when the broker connection is already up) cannot have their source recorded: reported, not matched.
    before = [m for m in mqtt if ros and m.wall_ns < ros[0].wall_ns]
    mqtt = [m for m in mqtt if not ros or m.wall_ns >= ros[0].wall_ns]
    pairs = match(ros, mqtt, max_delay_ms, skew_ms) if policy == "fifo" else match_newest(ros, mqtt, max_delay_ms)
    matched_ros = {i for i, _ in pairs}
    matched_mqtt = {j for _, j in pairs}
    transit = [(mqtt[j].wall_ns - ros[i].wall_ns) / 1e6 for i, j in pairs]
    age = [ros[i].image_age_ms for i, _ in pairs]
    end_to_end = [a + t for a, t in zip(age, transit) if a is not None]
    # The image age is in simulation time. When the simulation runs slower than real time (factor < 1),
    # the same age takes age / factor of wall time; this is the delay an operator would see.
    end_to_end_wall = ([a / real_time_factor + t for a, t in zip(age, transit) if a is not None]
                       if real_time_factor else [])
    # ROS messages at the very end may still be in flight when recording stops: not counted as lost.
    cutoff = (ros[-1].wall_ns - max_delay_ms * 1e6) if ros else 0
    settled = [i for i, r in enumerate(ros) if r.wall_ns <= cutoff]
    lost = [i for i in settled if i not in matched_ros]
    return {
        "matching_policy": policy,
        "duration_s": round(duration_s, 1),
        "ros_messages": len(ros), "mqtt_messages": len(mqtt), "matched": len(pairs),
        "ros_rate_hz": round(len(ros) / duration_s, 2) if duration_s else None,
        "mqtt_rate_hz": round(len(mqtt) / duration_s, 2) if duration_s else None,
        "not_forwarded": len(lost), "not_forwarded_share": round(len(lost) / len(settled), 4) if settled else None,
        "unmatched_mqtt": len(mqtt) - len(matched_mqtt), "mqtt_before_ros_window": len(before),
        "schema_errors": schema_errors,
        "gateway_transit_ms": stats(transit),
        "negative_transit": sum(1 for t in transit if t < 0),
        "detector_image_age_ms": stats(age),
        "end_to_end_ms": stats(end_to_end),
        "end_to_end_wall_ms_estimate": stats(end_to_end_wall),
        "non_empty_matched": sum(1 for i, _ in pairs if ros[i].detections),
    }
