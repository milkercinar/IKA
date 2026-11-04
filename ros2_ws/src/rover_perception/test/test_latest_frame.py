"""Unit tests for the newest-frame slot used by the detection node's stale-frame policy."""

from pathlib import Path
import sys
import threading

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rover_perception.latest_frame import LatestFrameSlot  # noqa: E402


def test_newer_frame_replaces_unprocessed_one_and_counts_drop():
    slot = LatestFrameSlot()
    for frame in (1, 2, 3):
        slot.put(frame)
    assert slot.take(timeout=0.1) == 3
    assert (slot.received, slot.dropped) == (3, 2)
    assert slot.take(timeout=0.05) is None  # nothing left: an old frame is never handed out


def test_taken_frame_is_not_counted_as_dropped():
    slot = LatestFrameSlot()
    slot.put("a")
    assert slot.take(timeout=0.1) == "a"
    slot.put("b")
    assert slot.take(timeout=0.1) == "b"
    assert slot.dropped == 0


def test_close_wakes_a_waiting_consumer():
    slot = LatestFrameSlot()
    result = []
    consumer = threading.Thread(target=lambda: result.append(slot.take(timeout=5.0)))
    consumer.start()
    slot.close()
    consumer.join(timeout=1.0)
    assert not consumer.is_alive() and result == [None]
