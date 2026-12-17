"""In-memory rover state: the backend's single view of what the rover reported.

Every incoming MQTT message goes through `RoverState.ingest`, which applies the
consumer rules from compatibility/mqtt_contract.yaml in this order:

1. JSON must parse.
2. Payload must match the topic's canonical JSON Schema.
3. rover_id must be the configured rover.
4. The same message_id is never processed twice (dedupe).
5. A retained message older than stale_after_seconds is rejected.

Local-map and WGS84 poses are stored separately and never mixed.
The live 3D map (`mapping_cloud`, MQTT 1.2.0) is kept apart in `live_map` (live_map.py):
it is big, so it never goes into the snapshot.
Missions and their report data are also written to the mission database (store.py,
GS-MISSION-DB-001), so the list and old reports survive a backend restart. The memory
copy stays the one the backend works with; the database is written after each change.
"""

from __future__ import annotations

import json
import threading
import time
from collections import OrderedDict
from datetime import datetime, timezone
from enum import Enum
from typing import Callable

from .contract import Contract, Topic, parse_timestamp, utc_now
from .live_map import TOPIC_KEY as LIVE_MAP_KEY
from .live_map import LiveMapStore, points_problem
from .store import MissionStore


class Verdict(str, Enum):
    ACCEPTED = "accepted"
    INVALID_JSON = "invalid_json"
    SCHEMA_INVALID = "schema_invalid"
    ROVER_ID_MISMATCH = "rover_id_mismatch"
    DUPLICATE = "duplicate"
    STALE_RETAINED = "stale_retained"


# mission_status.state values (interfaces/schemas/mission_status.schema.json).
FINISHED_STATES = ("completed", "failed", "cancelled")
RUNNING_STATES = ("accepted", "running")


def anomaly_facts(a: dict) -> dict:
    """The parts of a suspected point that the history keeps."""
    p = a["position"]
    return {"anomaly_id": a["anomaly_id"], "x_m": p["x_m"], "y_m": p["y_m"],
            "uncertainty_m": a["position_uncertainty_m"], "confidence": a["confidence"],
            "observation_count": a["observation_count"]}


def anomaly_changed(old: dict, new: dict) -> bool:
    """A revision worth keeping: the point moved, its uncertainty or confidence changed.
    (observation_count alone grows with every pass and is not a revision.)"""
    return (old["position"]["x_m"] != new["position"]["x_m"] or old["position"]["y_m"] != new["position"]["y_m"]
            or old["position_uncertainty_m"] != new["position_uncertainty_m"]
            or old["confidence"] != new["confidence"])


class RoverState:
    def __init__(
        self,
        contract: Contract,
        clock: Callable[[], float] = time.time,
        dedupe_size: int = 1000,
        store: MissionStore | None = None,
    ):
        self.contract = contract
        self.clock = clock
        self.dedupe_size = dedupe_size
        self.broker_connected = False
        self.latest: dict[str, dict] = {}
        self.pose: dict[str, dict | None] = {"local_map": None, "wgs84": None}
        self.missions: OrderedDict[str, dict] = OrderedDict()
        self.rejected: dict[str, int] = {v.value: 0 for v in Verdict if v != Verdict.ACCEPTED}
        self._seen_ids: OrderedDict[str, None] = OrderedDict()
        self._sent_clock: dict[str, float] = {}  # mission_id -> when its first command left (GS clock)
        # H1 (W14): when the rover last said anything about each mission, and since when
        # it reports operating_state "idle" (None = not idle). GS clock.
        self._status_clock: dict[str, float] = {}
        self._idle_since: float | None = None
        self.live_map = LiveMapStore(clock)
        # Mission report (GS-REPORT-EXPORT-001), GS memory only, never in the snapshot:
        # the data of the command the screen sent, the last survey status and every
        # suspected point the rover listed for each mission (dropped points are kept).
        self._command_data: dict[str, dict] = {}
        self._survey: dict[str, dict] = {}
        self._anomalies: dict[str, OrderedDict[str, dict]] = {}
        # GS-SURVEY-HISTORY-001: append-only history per mission, also in the database.
        # kind "route": one entry per new route_revision; kind "anomaly": one entry each
        # time a suspected point appears, moves, changes confidence or leaves/returns to the list.
        self._history: dict[str, list[dict]] = {}
        self._lock = threading.Lock()
        # GS-MISSION-DB-001: None = memory only (tests); otherwise missions are read back now.
        self.store = store
        if store is not None:
            self._load(store)

    # ---- mission database (store.py) ---------------------------------------

    def _load(self, store: MissionStore) -> None:
        """Missions from earlier backend runs come back, oldest first. Nothing about the
        rover is assumed: a mission saved as running stays running until the rover speaks
        (or H1's idle rule notices the rover does not know it). A mission that never got an
        answer starts its 10 s "no answer" clock again (flag_unanswered)."""
        for row in store.load_missions():
            mission = row["mission"]
            mid = mission["mission_id"]
            self.missions[mid] = mission
            if row["command_data"] is not None:
                self._command_data[mid] = row["command_data"]
            if row["survey"] is not None:
                self._survey[mid] = row["survey"]
            if row["anomalies"]:
                self._anomalies[mid] = OrderedDict((a["anomaly_id"], a) for a in row["anomalies"])
            if mission.get("state") is None and "no_answer_after_s" not in mission:
                self._sent_clock[mid] = self.clock()
        for rev in store.load_revisions():
            self._history.setdefault(rev["mission_id"], []).append(
                {"kind": rev["kind"], "received_at": rev["received_at"], **rev["body"]})

    def _append_history(self, mission_id: str, kind: str, timestamp: str, body: dict) -> None:
        """Called with self._lock held. Never changes an earlier entry."""
        entry = {"kind": kind, "received_at": utc_now(), "rover_time": timestamp, **body}
        self._history.setdefault(mission_id, []).append(entry)
        if self.store is not None:
            self.store.add_revision(mission_id, kind, entry["received_at"],
                                    {k: v for k, v in entry.items() if k not in ("kind", "received_at")})

    def _save(self, mission_id: str) -> None:
        """Write one mission's current row (called with self._lock held)."""
        if self.store is None or mission_id not in self.missions:
            return
        self.store.save_mission(
            self.missions[mission_id],
            self._command_data.get(mission_id),
            self._survey.get(mission_id),
            list(self._anomalies.get(mission_id, {}).values()),
        )

    # ---- incoming messages -------------------------------------------------

    def ingest(self, topic: Topic, raw: bytes, retained: bool) -> tuple[Verdict, dict | None]:
        with self._lock:
            verdict, message = self._check(topic, raw, retained)
            if verdict != Verdict.ACCEPTED:
                self.rejected[verdict.value] += 1
                return verdict, None
            self._remember_id(message["message_id"])
            self._store(topic, message)
        return verdict, message

    def _check(self, topic: Topic, raw: bytes, retained: bool) -> tuple[Verdict, dict | None]:
        try:
            message = json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            return Verdict.INVALID_JSON, None
        if self.contract.errors(topic, message):
            return Verdict.SCHEMA_INVALID, None
        if topic.key == LIVE_MAP_KEY and points_problem(message["data"]):
            return Verdict.SCHEMA_INVALID, None  # packed points do not match point_count
        if message["rover_id"] != self.contract.rover_id:
            return Verdict.ROVER_ID_MISMATCH, None
        if message["message_id"] in self._seen_ids:
            return Verdict.DUPLICATE, None
        if retained and self._age_seconds(message) > (topic.stale_after_seconds or float("inf")):
            return Verdict.STALE_RETAINED, None
        return Verdict.ACCEPTED, message

    def _remember_id(self, message_id: str) -> None:
        self._seen_ids[message_id] = None
        while len(self._seen_ids) > self.dedupe_size:
            self._seen_ids.popitem(last=False)

    def _store(self, topic: Topic, message: dict) -> None:
        if topic.key == LIVE_MAP_KEY:
            self.live_map.put(message)  # big: kept apart, never in the snapshot
            return
        entry = {"message": message, "received_at": utc_now()}
        if topic.key == "telemetry_pose":
            self.pose[message["data"]["coordinate_system"]] = entry
        else:
            self.latest[topic.key] = entry
        if topic.key == "telemetry_status":
            if message["data"]["operating_state"] == "idle":
                if self._idle_since is None:
                    self._idle_since = self.clock()
            else:
                self._idle_since = None
        if topic.key == "mission_survey_status":
            self._survey[message["data"]["mission_id"]] = {"data": message["data"], "timestamp": message["timestamp"]}
            self._save(message["data"]["mission_id"])
        if topic.key == "navigation_survey_route":
            data = message["data"]
            seen = {h["route_revision"] for h in self._history.get(data["mission_id"], []) if h["kind"] == "route"}
            if data["route_revision"] not in seen:
                self._append_history(data["mission_id"], "route", message["timestamp"], {
                    "route_revision": data["route_revision"],
                    "points": [{"x_m": p["x_m"], "y_m": p["y_m"]} for p in data["points"]],
                })
        if topic.key == "perception_ground_anomalies":
            mid = message["data"]["mission_id"]
            known = self._anomalies.setdefault(mid, OrderedDict())
            listed = {a["anomaly_id"] for a in message["data"]["anomalies"]}
            for a in message["data"]["anomalies"]:
                old = known.get(a["anomaly_id"])
                if old is None or anomaly_changed(old, a) or not old.get("listed", True):
                    self._append_history(mid, "anomaly", message["timestamp"],
                                         {**anomaly_facts(a), "listed": True,
                                          "change": "new" if old is None else "back" if not old.get("listed", True) else "revised"})
                known[a["anomaly_id"]] = {**a, "listed": True}
            for aid, a in known.items():
                if aid not in listed:
                    if a.get("listed", True):
                        self._append_history(mid, "anomaly", message["timestamp"],
                                             {**anomaly_facts(a), "listed": False, "change": "dropped"})
                    a["listed"] = False
            self._save(message["data"]["mission_id"])
        if topic.key == "mission_status":
            data = message["data"]
            self._status_clock[data["mission_id"]] = self.clock()
            mission = self.missions.setdefault(data["mission_id"], {"mission_id": data["mission_id"]})
            mission.update(
                state=data["state"],
                progress_percent=data["progress_percent"],
                detail=data["detail"],
                error_code=data.get("error_code"),
                updated_at=message["timestamp"],
            )
            mission.pop("superseded_by", None)  # the rover spoke about it again
            mission.pop("no_answer_after_s", None)  # a late answer clears the warning
            mission.pop("orphaned_after_s", None)  # the rover still knows this mission
            if data["state"] in RUNNING_STATES:
                self._supersede_others(data["mission_id"])
            self._save(data["mission_id"])

    def _supersede_others(self, current_id: str) -> None:
        """The rover runs one mission at a time. When it reports another mission as
        running, an older mission that never got a final state (e.g. the sim was
        restarted) is no longer active. Its rover state is kept as it was; only the
        GS-side note superseded_by is added, so the screen can show "no result"."""
        for mission_id, mission in self.missions.items():
            if mission_id != current_id and mission.get("state") not in FINISHED_STATES:
                if mission.get("superseded_by") != current_id:
                    mission["superseded_by"] = current_id
                    self._save(mission_id)

    def _age_seconds(self, message: dict) -> float:
        sent = parse_timestamp(message["timestamp"])
        return self.clock() - sent.timestamp()

    # ---- outgoing commands -------------------------------------------------

    def record_command(self, command: str, message: dict) -> None:
        data = message["data"]
        with self._lock:
            mission = self.missions.setdefault(data["mission_id"], {"mission_id": data["mission_id"]})
            mission.setdefault("command", command)
            mission.setdefault("created_at", message["timestamp"])
            mission.setdefault("state", None)
            self._sent_clock.setdefault(data["mission_id"], self.clock())
            if command != "command_stop":
                self._command_data.setdefault(data["mission_id"], dict(data))
            mission.setdefault("commands", []).append(
                {"command": command, "message_id": message["message_id"], "sent_at": message["timestamp"]}
            )
            self._save(data["mission_id"])

    def flag_unanswered(self, after_seconds: float) -> list[dict]:
        """W09: a mission command (navigate, survey, return home) that got no
        mission_status at all within after_seconds, e.g. the rover is off or has
        another rover_id. Each such mission gets the GS-side note no_answer_after_s
        once and is returned, so the caller can log one warning. The mission stays
        active (a late answer may still come, and Stop stays available)."""
        now = self.clock()
        found = []
        with self._lock:
            for mission_id, sent in self._sent_clock.items():
                mission = self.missions.get(mission_id)
                if mission is None or mission.get("state") is not None:
                    continue
                if "no_answer_after_s" in mission or mission.get("superseded_by"):
                    continue
                if now - sent > after_seconds:
                    mission["no_answer_after_s"] = round(after_seconds)
                    self._save(mission_id)
                    found.append(dict(mission))
        return found

    def flag_orphaned(self, after_seconds: float) -> list[dict]:
        """H1 (W14, found in EXP_GCS_008): the rover was restarted and forgot its mission.
        It reports operating_state "idle" for longer than after_seconds, and has said
        nothing about a mission it last reported as accepted/running since before it
        went idle. Such a mission gets the GS-side note orphaned_after_s once and is
        returned, so the caller can log one warning; the screen then stops showing it
        as active ("sonuç gelmedi"). Its rover state is kept as it was. A later
        mission_status about it clears the note."""
        now = self.clock()
        found = []
        with self._lock:
            idle = self._idle_since
            if idle is None or now - idle <= after_seconds:
                return found
            for mission_id, mission in self.missions.items():
                if mission.get("state") not in RUNNING_STATES:
                    continue
                if "orphaned_after_s" in mission or mission.get("superseded_by"):
                    continue
                if self._status_clock.get(mission_id, 0.0) > idle:
                    continue  # the rover spoke about it while idle: not forgotten
                mission["orphaned_after_s"] = round(after_seconds)
                self._save(mission_id)
                found.append(dict(mission))
        return found

    # ---- read model for HTTP / WebSocket -----------------------------------

    def is_stale(self, topic: Topic, entry: dict | None) -> bool:
        if entry is None or topic.stale_after_seconds is None:
            return False
        return self._age_seconds(entry["message"]) > topic.stale_after_seconds

    def snapshot(self) -> dict:
        with self._lock:
            topics = {
                key: {**entry, "stale": self.is_stale(self.contract[key], entry)}
                for key, entry in self.latest.items()
            }
            return {
                "rover_id": self.contract.rover_id,
                "contract_version": self.contract.contract_version,
                "broker_connected": self.broker_connected,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "pose": dict(self.pose),
                "topics": topics,
                "rejected": dict(self.rejected),
            }

    def mission_record(self, mission_id: str) -> dict | None:
        """Everything the mission report needs about one mission (report.py); None = unknown id."""
        with self._lock:
            mission = self.missions.get(mission_id)
            if mission is None:
                return None
            return {
                "mission": json.loads(json.dumps(mission)),
                "command_data": self._command_data.get(mission_id),
                "survey": self._survey.get(mission_id),
                "anomalies": [dict(a) for a in self._anomalies.get(mission_id, {}).values()],
                "history": [dict(h) for h in self._history.get(mission_id, [])],
            }

    def restored_records(self) -> list[dict]:
        """mission_record() of every known mission (at start: the ones read from the database)."""
        return [self.mission_record(mid) for mid in list(self.missions)]

    def mission_list(self) -> list[dict]:
        with self._lock:
            return [dict(m) for m in reversed(self.missions.values())]
