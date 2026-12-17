"""Event log: a short, timed list of what happened, for the operator.

Examples: the broker connection dropped / came back, a command was sent, a
mission changed state, the rover went silent. Not every telemetry message is
an event; only *changes* are, so the list stays readable during a long run.

- EventLog keeps the last `size` events in memory and (optionally) appends
  every event as one JSON line to a file. The file survives a backend restart,
  so it is the evidence after a field test. A write error never stops the backend.
  On start the last events in the file are read back, so after a backend
  restart the screen still shows what happened before it (ids keep counting).
  With a mission database (store.py) every event is also written there, so a
  mission report finds its events even when they are older than the last 500.
- RoverWatch turns accepted/rejected rover messages and the clock into events
  (state changes, silence, rejected messages). `tick()` is called once a second.

Texts are Turkish because the operator reads them; `kind` stays English for code.
Survey words follow DECISIONS.md: "suspected hazard", never "safe".
"""

from __future__ import annotations

import json
import logging
import threading
import time
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from .failures import failure_text, fault_text
from .store import MissionStore
from .gnss import gnss_guard

log = logging.getLogger("gs_backend.events")

# category -> what the panel filter calls it
CATEGORIES = ("link", "command", "mission", "data", "system")
LEVELS = ("info", "warn", "error")

EventListener = Callable[[dict], None]

# A suspected point's confidence must move at least this much to become an event
# (smaller wiggles would flood the log during a long survey).
CONFIDENCE_STEP = 0.10


def iso_time(seconds: float) -> str:
    when = datetime.fromtimestamp(seconds, timezone.utc)
    return when.isoformat(timespec="milliseconds").replace("+00:00", "Z")


# The rover's runtime_mode (telemetry/status) -> the source word used in events and exports.
RUNTIME_SOURCE = {"fake": "fake", "gazebo": "gazebo", "real": "physical"}
SOURCES = ("fake", "gazebo", "physical", "unknown")


def data_source(runtime_mode: str | None, gateway_kind: str = "") -> str:
    """fake / gazebo / physical / unknown. The rover's own runtime_mode wins; before the
    rover is heard the Gateway endpoint name is used (fake.env -> fake); otherwise unknown."""
    if runtime_mode in RUNTIME_SOURCE:
        return RUNTIME_SOURCE[runtime_mode]
    if gateway_kind in ("fake", "gazebo", "physical"):
        return gateway_kind
    return "unknown"


class EventLog:
    def __init__(
        self,
        size: int = 500,
        path: Path | None = None,
        clock: Callable[[], float] = time.time,
        store: MissionStore | None = None,
    ):
        self.path = path
        self.store = store
        self.clock = clock
        self._events: deque[dict] = deque(maxlen=size)
        self._next_id = 1
        self._lock = threading.Lock()
        self.listeners: list[EventListener] = []
        self._file_ok = True
        # W14: every event says where the data came from (fake / gazebo / physical /
        # unknown), so an exported log can never be mistaken for another source.
        # gateway_kind is set once by the app; runtime_mode by RoverWatch as soon as
        # the rover reports it (the rover's own word wins over the endpoint name).
        self.gateway_kind = ""
        self.runtime_mode: str | None = None
        self._load_previous()
        if store is not None:
            # The database may know more events than the file (e.g. the file was deleted).
            self._next_id = max(self._next_id, store.last_event_id() + 1)

    def _load_previous(self) -> None:
        """Read the tail of the file from earlier runs; a broken line is skipped."""
        if self.path is None or not self.path.is_file():
            return
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()[-(self._events.maxlen or 500):]
        except OSError:
            return
        for line in lines:
            try:
                event = json.loads(line)
                self._next_id = max(self._next_id, int(event["id"]) + 1)
            except (ValueError, KeyError, TypeError):
                continue
            self._events.append(event)

    def add(
        self,
        kind: str,
        text: str,
        *,
        category: str,
        level: str = "info",
        mission_id: str | None = None,
    ) -> dict:
        assert category in CATEGORIES and level in LEVELS
        with self._lock:
            event = {
                "id": str(self._next_id),
                "time": iso_time(self.clock()),
                "kind": kind,
                "category": category,
                "level": level,
                "text": text,
                "source": data_source(self.runtime_mode, self.gateway_kind),
            }
            if mission_id:
                event["mission_id"] = mission_id
            self._next_id += 1
            self._events.append(event)
            self._write(event)
            if self.store is not None:
                self.store.add_event(event)
        log.log(logging.WARNING if level != "info" else logging.INFO, "event %s: %s", kind, text)
        for listener in self.listeners:
            listener(event)
        return event

    def recent(self, limit: int = 200) -> list[dict]:
        """Oldest first, at most `limit` events."""
        with self._lock:
            items = list(self._events)
        return items[-limit:] if limit > 0 else []

    def _write(self, event: dict) -> None:
        if self.path is None or not self._file_ok:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(event, ensure_ascii=False) + "\n")
        except OSError as exc:
            # One warning, then memory only: the screen must keep working.
            self._file_ok = False
            log.warning("Event file %s not writable (%s); keeping events in memory only", self.path, exc)


# ---- Turkish words for the operator ------------------------------------------------

COMMAND_LABELS = {
    "command_navigate": "Hedefe git",
    "command_survey_area": "Alanı tara",
    "command_stop": "Dur",
    "command_return_home": "Eve dön",
}

MISSION_STATES = {
    "created": "oluşturuldu",
    "accepted": "kabul edildi",
    "running": "sürüyor",
    "completed": "tamamlandı",
    "failed": "başarısız",
    "cancelled": "iptal edildi",
}

SURVEY_PHASES = {
    "created": "oluşturuldu",
    "mapping_boundary": "sınır çiziliyor",
    "surveying": "taranıyor",
    "replanning": "rota yeniden planlanıyor",
    "completed": "bitti",
    "partial": "kısmen bitti",
    "failed": "başarısız",
    "cancelled": "iptal",
}

OPERATING_STATES = {
    "idle": "beklemede",
    "manual": "elle sürüş",
    "autonomous": "otonom",
    "stopped": "durduruldu",
    "fault": "ARIZA",
}

HEALTH = {"ok": "iyi", "warning": "uyarı", "error": "hata"}

VERDICTS = {
    "invalid_json": "JSON bozuk",
    "schema_invalid": "şemaya uymuyor",
    "rover_id_mismatch": "rover_id bizim rover değil",
    "duplicate": "aynı mesaj ikinci kez",
    "stale_retained": "eski (retained) mesaj",
}


def short_id(mission_id: str | None) -> str:
    return (mission_id or "-")[:8]


def command_text(key: str, data: dict) -> str:
    label = COMMAND_LABELS.get(key, key)
    mid = short_id(data.get("mission_id"))
    if key == "command_navigate":
        t = data.get("target", {})
        return f"Komut gönderildi: {label} ({t.get('x_m')}, {t.get('y_m')}) · görev {mid}"
    if key == "command_survey_area":
        return f"Komut gönderildi: {label}, {len(data.get('boundary', []))} köşe · görev {mid}"
    return f"Komut gönderildi: {label} · görev {mid}"


def duration_text(seconds: float) -> str:
    seconds = max(0, round(seconds))
    return f"{seconds} sn" if seconds < 120 else f"{seconds // 60} dk {seconds % 60} sn"


class RoverWatch:
    """Watches accepted/rejected messages and the clock; adds only changes to the log."""

    def __init__(
        self,
        events: EventLog,
        silent_after_seconds: float = 10.0,
        rejected_every_seconds: float = 30.0,
        clock: Callable[[], float] = time.time,
    ):
        self.events = events
        self.silent_after = silent_after_seconds
        self.rejected_every = rejected_every_seconds
        self.clock = clock
        self._lock = threading.Lock()
        self._last_heard: float | None = None
        self._silent_since: float | None = None
        self._mission_state: dict[str, str] = {}
        self._survey: dict[str, tuple[str, int]] = {}
        self._status: tuple[str, str] | None = None
        self._rejected_at: dict[str, float] = {}
        self._gnss_warned = False  # one "absolute position blocked" warning per data streak
        # mission_id -> {anomaly_id: (confidence, listed)}; points are never forgotten (W07)
        self._anomalies: dict[str, dict[str, tuple[float, bool]]] = {}

    def remember(self, records: list[dict]) -> None:
        """GS-MISSION-DB-001: after a restart, start from what the database already knows
        (state.restored_records), so the rover's retained messages about an old mission
        (same state, same survey phase, same points) do not log the same changes twice."""
        with self._lock:
            for r in records:
                mid = r["mission"]["mission_id"]
                if r["mission"].get("state"):
                    self._mission_state[mid] = r["mission"]["state"]
                if r.get("survey"):
                    d = r["survey"]["data"]
                    self._survey[mid] = (d["phase"], int(d.get("suspected_hazard_count", 0)))
                if r.get("anomalies"):
                    self._anomalies[mid] = {
                        a["anomaly_id"]: (float(a["confidence"]), a.get("listed", True)) for a in r["anomalies"]
                    }

    # ---- messages ------------------------------------------------------------

    def on_accepted(self, topic_key: str, message: dict) -> None:
        now = self.clock()
        if topic_key == "telemetry_status":
            # Before any event of this message, so they carry the right source (W14).
            self.events.runtime_mode = message["data"].get("runtime_mode")
        with self._lock:
            back_after = None
            if self._silent_since is not None:
                back_after = now - self._silent_since
                self._silent_since = None
            first = self._last_heard is None
            self._last_heard = now
        if first:
            self.events.add("rover_heard", f"Rover'dan ilk veri geldi ({message['rover_id']})", category="link")
        elif back_after is not None:
            self.events.add(
                "rover_back",
                f"Rover'dan veri yeniden geliyor ({duration_text(back_after)} kesinti)",
                category="link",
            )
        data = message["data"]
        if topic_key == "mission_status":
            self._mission_status(data)
        elif topic_key == "mission_survey_status":
            self._survey_status(data)
        elif topic_key == "telemetry_status":
            self._telemetry_status(data)
        elif topic_key == "perception_ground_anomalies":
            self._ground_anomalies(data)
        elif topic_key == "telemetry_pose" and data["coordinate_system"] == "wgs84":
            self._wgs84_pose(data)

    def _wgs84_pose(self, data: dict) -> None:
        guard = gnss_guard(data)
        with self._lock:
            if guard["absolute_allowed"] or self._gnss_warned:
                return
            self._gnss_warned = True
        self.events.add(
            "gnss_fix_low",
            f"WGS84 konum geldi ama kullanılmıyor: {guard['reason']}",
            category="data",
            level="warn",
        )

    def _mission_status(self, data: dict) -> None:
        mid, state = data["mission_id"], data["state"]
        with self._lock:
            old = self._mission_state.get(mid)
            if old == state:
                return
            self._mission_state[mid] = state
        word = MISSION_STATES.get(state, state)
        text = f"Görev {short_id(mid)}: {word}"
        if old:
            text = f"Görev {short_id(mid)}: {MISSION_STATES.get(old, old)} → {word}"
        if state in ("failed", "cancelled") and (data.get("error_code") or data.get("detail")):
            text += f" ({failure_text(data.get('error_code'), data.get('detail'))})"
        level = "error" if state == "failed" else "warn" if state == "cancelled" else "info"
        self.events.add("mission_state", text, category="mission", level=level, mission_id=mid)

    def _survey_status(self, data: dict) -> None:
        mid, phase = data["mission_id"], data["phase"]
        hazards = int(data.get("suspected_hazard_count", 0))
        with self._lock:
            old_phase, old_hazards = self._survey.get(mid, (None, 0))
            self._survey[mid] = (phase, hazards)
        if phase != old_phase:
            text = f"Tarama {short_id(mid)}: {SURVEY_PHASES.get(phase, phase)}"
            if phase in ("completed", "partial"):
                text += f", %{round(data.get('progress_percent', 0))}"
            level = "error" if phase == "failed" else "warn" if phase == "partial" else "info"
            self.events.add("survey_phase", text, category="mission", level=level, mission_id=mid)
        if hazards > old_hazards:
            self.events.add(
                "survey_hazard",
                f"Tarama {short_id(mid)}: şüpheli bölge sayısı {hazards} (güvenli demek değil, aday)",
                category="mission",
                level="warn",
                mission_id=mid,
            )

    def _ground_anomalies(self, data: dict) -> None:
        """Audit trail for suspected points (W07). The rover sends its whole list each
        time; only changes become events: a new point, a confidence change of at least
        CONFIDENCE_STEP, a point the rover dropped from its list, a dropped point back.
        Nothing is deleted: the screen keeps dropped points too (frontend hazards.ts)."""
        mid = data["mission_id"]
        changes: list[tuple[str, str, str]] = []  # (kind, level, text)
        with self._lock:
            known = self._anomalies.setdefault(mid, {})
            listed_now = set()
            for a in data["anomalies"]:
                aid, conf = a["anomaly_id"], float(a["confidence"])
                listed_now.add(aid)
                pos = a["position"]
                where = f"x {pos['x_m']:.1f}, y {pos['y_m']:.1f} m, ±{a['position_uncertainty_m']:.1f} m"
                old = known.get(aid)
                if old is None:
                    known[aid] = (conf, True)
                    changes.append(("hazard_new", "warn",
                                    f"yeni şüpheli nokta {aid} ({where}, güven %{conf * 100:.0f})"))
                    continue
                old_conf, was_listed = old
                if not was_listed:
                    known[aid] = (conf, True)
                    changes.append(("hazard_back", "warn", f"{aid} yeniden listede (güven %{conf * 100:.0f})"))
                elif abs(conf - old_conf) >= CONFIDENCE_STEP:
                    known[aid] = (conf, True)
                    changes.append(("hazard_revised", "info",
                                    f"{aid} güven %{old_conf * 100:.0f} → %{conf * 100:.0f}"))
            for aid, (conf, was_listed) in known.items():
                if was_listed and aid not in listed_now:
                    known[aid] = (conf, False)
                    changes.append(("hazard_dropped", "info", f"{aid} rover listesinden çıktı (kayıt silinmedi)"))
        for kind, level, text in changes:
            self.events.add(
                kind,
                f"Tarama {short_id(mid)}: {text}; aday, doğrulanmış mayın değil",
                category="mission",
                level=level,
                mission_id=mid,
            )

    def _telemetry_status(self, data: dict) -> None:
        now = (data["operating_state"], data["health"])
        with self._lock:
            old = self._status
            self._status = now
        if old == now:
            return
        state, health = now
        text = f"Rover durumu: {OPERATING_STATES.get(state, state)}, sağlık {HEALTH.get(health, health)}"
        if data.get("fault_codes"):
            text += f": {'; '.join(fault_text(c) for c in data['fault_codes'])}"
        level = "error" if state == "fault" or health == "error" else "warn" if health == "warning" else "info"
        self.events.add("rover_status", text, category="data", level=level)

    def on_rejected(self, topic_key: str, verdict: str) -> None:
        """At most one event per reason every `rejected_every` seconds (no flooding)."""
        now = self.clock()
        with self._lock:
            last = self._rejected_at.get(verdict)
            if last is not None and now - last < self.rejected_every:
                return
            self._rejected_at[verdict] = now
        # An old retained message after a restart is normal (the broker keeps the last one);
        # it is skipped on purpose, so it is only information, not a warning.
        level = "info" if verdict == "stale_retained" else "warn"
        word = "atlandı" if verdict == "stale_retained" else "reddedildi"
        self.events.add(
            "message_rejected",
            f"Mesaj {word}: {topic_key}, {VERDICTS.get(verdict, verdict)}",
            category="data",
            level=level,
        )

    # ---- clock ---------------------------------------------------------------

    def tick(self) -> None:
        """Called every second: notices when the rover has gone quiet."""
        now = self.clock()
        with self._lock:
            if self._last_heard is None or self._silent_since is not None:
                return
            if now - self._last_heard <= self.silent_after:
                return
            self._silent_since = self._last_heard
            self._gnss_warned = False  # warn again when data comes back
        self.events.add(
            "rover_silent",
            f"Rover'dan {round(self.silent_after)} sn'dir veri gelmiyor",
            category="link",
            level="warn",
        )
