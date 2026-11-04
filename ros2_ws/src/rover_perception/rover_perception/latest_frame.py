"""Single-slot frame buffer: inference always takes the newest frame (MVP I5 stale-frame policy).

A camera at 15 Hz is faster than CPU inference (~8.6 Hz on the laptop, I4). Queuing
frames would make detections progressively older; instead a newer frame replaces an
unprocessed one and the replaced frame is counted as dropped.
"""

from __future__ import annotations

import threading


class LatestFrameSlot:
    def __init__(self):
        self._condition = threading.Condition()
        self._item = None
        self._closed = False
        self.received = 0
        self.dropped = 0

    def put(self, item) -> None:
        with self._condition:
            if self._item is not None:
                self.dropped += 1
            self._item = item
            self.received += 1
            self._condition.notify()

    def take(self, timeout: float | None = None):
        """Newest unprocessed item, or None on timeout/close."""
        with self._condition:
            self._condition.wait_for(lambda: self._item is not None or self._closed, timeout)
            item, self._item = self._item, None
            return item

    def close(self) -> None:
        with self._condition:
            self._closed = True
            self._condition.notify_all()
