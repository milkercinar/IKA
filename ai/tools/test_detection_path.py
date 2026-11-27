"""Unit tests for ai/tools/detection_path.py (no ROS, no broker): python3 -m pytest ai/tools/test_detection_path.py"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detection_path import Observation, match, match_newest, same, summarize  # noqa: E402

P = (("person", 0.9123, 600.12, 300.5, 60.0, 240.0),)
B = (("backpack", 0.81, 200.0, 500.0, 40.0, 60.0),)


def obs(ms, dets, age=None):
    return Observation(int(ms * 1e6), dets, age)


def test_same_tolerates_gateway_rounding_but_not_other_content():
    rounded = (("person", 0.9123, 600.12, 300.5, 60.0, 240.0),)
    assert same(P, rounded)
    assert same(P, (("person", 0.91234, 600.124, 300.5, 60.0, 240.0),))
    assert not same(P, (("backpack", 0.9123, 600.12, 300.5, 60.0, 240.0),))
    assert not same(P, (("person", 0.95, 600.12, 300.5, 60.0, 240.0),))
    assert not same(P, P + B)
    assert same((), ())


def test_match_in_order_with_identical_empty_messages():
    ros = [obs(0, ()), obs(100, P), obs(200, ()), obs(300, B)]
    mqtt = [obs(5, ()), obs(108, P), obs(206, ()), obs(310, B)]
    assert match(ros, mqtt) == [(0, 0), (1, 1), (2, 2), (3, 3)]


def test_dropped_message_is_counted_and_order_kept():
    ros = [obs(0, P), obs(100, ()), obs(200, B), obs(3000, ())]
    mqtt = [obs(4, P), obs(205, B), obs(3004, ())]       # the empty message at 100 ms never arrived
    pairs = match(ros, mqtt)
    assert pairs == [(0, 0), (2, 1), (3, 2)]
    s = summarize(ros, mqtt, 0, 3.0)
    assert s["matched"] == 3 and s["not_forwarded"] == 1 and s["unmatched_mqtt"] == 0
    assert s["gateway_transit_ms"]["max"] == 5.0


def test_mqtt_message_without_ros_source_is_unmatched():
    ros = [obs(0, P)]
    mqtt = [obs(1, B), obs(2, P)]
    s = summarize(ros, mqtt, 1, 1.0)
    assert s["matched"] == 1 and s["unmatched_mqtt"] == 1 and s["schema_errors"] == 1


def test_messages_older_than_max_delay_do_not_match():
    assert match([obs(0, P)], [obs(5000, P)], max_delay_ms=2000) == []


def test_end_to_end_adds_detector_age_and_transit():
    s = summarize([obs(0, P, age=120.0), obs(2500, (), age=100.0), obs(5000, (), age=110.0)],
                  [obs(10, P), obs(2508, ()), obs(5009, ())], 0, 5.0)
    assert s["end_to_end_ms"]["max"] == 130.0
    assert s["detector_image_age_ms"]["n"] == 3
    assert s["non_empty_matched"] == 1


def test_mqtt_before_the_first_ros_message_is_reported_not_matched():
    ros = [obs(100, P), obs(3000, P)]
    mqtt = [obs(50, P), obs(104, P), obs(3003, P)]       # the first one came before the ROS side listened
    s = summarize(ros, mqtt, 0, 3.0)
    assert s["mqtt_before_ros_window"] == 1 and s["matched"] == 2 and s["unmatched_mqtt"] == 0
    assert s["gateway_transit_ms"]["max"] == 4.0


def test_small_negative_transit_is_matched_and_counted():
    ros = [obs(100, P), obs(300, B)]
    mqtt = [obs(102, P), obs(299, B)]                    # the Gateway got the second message before the probe
    s = summarize(ros, mqtt, 0, 1.0)
    assert s["matched"] == 2 and s["negative_transit"] == 1 and s["unmatched_mqtt"] == 0
    assert match([obs(1000, P)], [obs(500, P)]) == []    # beyond the skew: not its source


def test_wall_clock_estimate_scales_simulation_age():
    s = summarize([obs(0, P, age=100.0), obs(3000, (), age=100.0)], [obs(10, P), obs(3010, ())], 0, 3.0,
                  real_time_factor=0.5)
    assert s["end_to_end_ms"]["max"] == 110.0 and s["end_to_end_wall_ms_estimate"]["max"] == 210.0


def test_newest_wins_forwarder_is_matched_to_the_latest_identical_list():
    # ROS lists every 100 ms, all empty; the Gateway sends the newest one every 200 ms (others skipped).
    ros = [obs(t, ()) for t in range(0, 1000, 100)]
    mqtt = [obs(t + 5, ()) for t in range(0, 1000, 200)]
    assert [i for i, _ in match_newest(ros, mqtt)] == [0, 2, 4, 6, 8]
    fifo = summarize(ros, mqtt, 0, 1.0)
    newest = summarize(ros, mqtt, 0, 1.0, policy="newest")
    assert newest["gateway_transit_ms"]["max"] == 5.0
    assert fifo["gateway_transit_ms"]["max"] > newest["gateway_transit_ms"]["max"]   # earliest-match inflates
    assert newest["matching_policy"] == "newest"
