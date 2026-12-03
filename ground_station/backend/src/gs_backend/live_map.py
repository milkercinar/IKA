"""Live 3D map (MQTT contract 1.2.0 `mapping_cloud`, ADR 2026-12-03 "Canlı 3B Harita Yer İstasyonunda").

The rover sends its thinned 3D map every 5 s (qos 0, not retained): at most 40 000
points, about 320 kB of base64. That is far bigger than every other message, so:

- it is NOT put into the rover snapshot (`GET /api/rover`, `/ws` snapshot);
- it is NOT pushed on the WebSocket (`rover_message`) and NOT written to the event log;
- only the newest map is kept here, in memory;
- the 3D panel asks `GET /api/map/live?known=<message_id>` every few seconds and gets
  the points only when the map changed (else just the small facts: age, counts).

The points stay exactly as the rover packed them (`points_b64`, uint16 little-endian
x y z centimetres from `origin`); the browser unpacks them (frontend/src/liveMap.ts).
A sparse navigation map: never a survey, clearance or safety product. An empty-looking
place means "not mapped", not "free" or "safe".
"""

from __future__ import annotations

import base64
import binascii
import threading
import time
from typing import Callable

from .contract import parse_timestamp, utc_now

TOPIC_KEY = "mapping_cloud"
BYTES_PER_POINT = 6  # uint16le x, y, z
# HANDOFF 2026-12-03 suggestion: a map older than 15 s is shown as "stale".
STALE_AFTER_S = 15.0


def points_problem(data: dict) -> str | None:
    """What the schema cannot check: the packed points must match point_count."""
    try:
        raw = base64.b64decode(data["points_b64"], validate=True)
    except (binascii.Error, ValueError):
        return "points_b64 is not base64"
    if len(raw) != BYTES_PER_POINT * data["point_count"]:
        return f"points_b64 has {len(raw)} bytes, point_count {data['point_count']} needs {BYTES_PER_POINT * data['point_count']}"
    return None


class LiveMapStore:
    """Only the newest live map. Thread safe (paho thread writes, HTTP threads read)."""

    def __init__(self, clock: Callable[[], float] = time.time):
        self.clock = clock
        self._lock = threading.Lock()
        self._message: dict | None = None
        self._received_at: str | None = None
        self._received_clock: float | None = None
        self.count = 0  # maps received since the backend started

    def put(self, message: dict) -> bool:
        """Keep this map. True when it is the first map of this backend run."""
        with self._lock:
            first = self._message is None
            self._message = message
            self._received_at = utc_now()
            self._received_clock = self.clock()
            self.count += 1
        return first

    def info(self, in_contract: bool, known: str | None = None) -> dict:
        """What the 3D panel needs. `points_b64` only when `known` is not the newest map."""
        with self._lock:
            message = self._message
            received_at, received_clock, count = self._received_at, self._received_clock, self.count
        base = {
            "in_contract": in_contract,  # False: the loaded MQTT contract has no mapping_cloud (< 1.2.0)
            "available": message is not None,
            "stale_after_s": STALE_AFTER_S,
            "received_count": count,
        }
        if message is None:
            return base
        data = message["data"]
        now = self.clock()
        age = now - parse_timestamp(data["map_stamp"]).timestamp()
        since = now - received_clock if received_clock is not None else None
        return {
            **base,
            "message_id": message["message_id"],
            "received_at": received_at,
            "received_age_s": round(since, 1) if since is not None else None,
            "map_stamp": data["map_stamp"],
            "age_s": round(age, 1),
            "stale": age > STALE_AFTER_S,
            "frame_id": data["frame_id"],
            "voxel_size_m": data["voxel_size_m"],
            "point_count": data["point_count"],
            "source_point_count": data["source_point_count"],
            "truncated": data["truncated"],
            "encoding": data["encoding"],
            "scale_m": data["scale_m"],
            "origin": data["origin"],
            "points_b64": None if known == message["message_id"] else data["points_b64"],
        }
