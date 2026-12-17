"""Mission database: missions and their report data survive a backend restart (GS-MISSION-DB-001).

Until now missions lived only in memory (state.py), so after a backend restart the
mission list was empty and an old mission's report could not be downloaded (TESLIM.md H3).
This file keeps them in one SQLite file. SQLite comes with Python (`sqlite3`), so there is
no new dependency and no database server: the file is the database.

Two tables:

- `missions`: one row per mission. `record` is the mission as the screen sees it
  (`GET /api/missions`); `command_data`, `survey` and `anomalies` are what the report
  needs (state.mission_record). The values are JSON text, so a new field the rover or
  the screen adds later needs no table change. `seq` keeps the order missions appeared.
- `revisions` (version 2, GS-SURVEY-HISTORY-001): append-only history of each mission's
  candidate route revisions and suspected-point changes. A row is never changed or
  deleted (GROUND_SURVEY_UI.md "Persistence": append a revision, never overwrite).
- `events`: every event-log entry (events.py), with mission_id and time as columns,
  so a report can find an old mission's events even after thousands of newer ones.
  `events.jsonl` stays as it was (the plain-text evidence file).

`PRAGMA user_version` holds the table layout version (SCHEMA_VERSION). A file with a
newer version than this code knows is refused (StoreError) instead of being changed.

Safety rule: a database write error never stops the backend. One warning is logged
and the backend continues in memory only (the same rule as the event file).
"""

from __future__ import annotations

import json
import logging
import sqlite3
import threading
from pathlib import Path

log = logging.getLogger("gs_backend.store")

SCHEMA_VERSION = 2  # 2: revisions table (GS-SURVEY-HISTORY-001)

TABLES = """
CREATE TABLE IF NOT EXISTS missions (
    mission_id   TEXT PRIMARY KEY,
    seq          INTEGER NOT NULL,
    record       TEXT NOT NULL,
    command_data TEXT,
    survey       TEXT,
    anomalies    TEXT NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS events (
    id         INTEGER PRIMARY KEY,
    time       TEXT NOT NULL,
    mission_id TEXT,
    category   TEXT NOT NULL,
    body       TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS events_by_mission ON events (mission_id);
CREATE INDEX IF NOT EXISTS events_by_time ON events (time);
CREATE TABLE IF NOT EXISTS revisions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    mission_id  TEXT NOT NULL,
    kind        TEXT NOT NULL,
    received_at TEXT NOT NULL,
    body        TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS revisions_by_mission ON revisions (mission_id);
"""


class StoreError(SystemExit):
    """The database file cannot be used; the message says what to do (Turkish, for the operator)."""


def _text(value) -> str | None:
    return None if value is None else json.dumps(value, ensure_ascii=False)


def _value(text: str | None):
    return None if text is None else json.loads(text)


class MissionStore:
    """One SQLite file. path=None keeps everything in memory (tests, GS_DB=off)."""

    def __init__(self, path: Path | None):
        self.path = path
        self.ok = True
        self._lock = threading.Lock()
        target = ":memory:"
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            target = str(path)
        try:
            # check_same_thread=False: paho's thread and FastAPI's threads share it; _lock
            # makes sure only one of them uses it at a time.
            self._db = sqlite3.connect(target, check_same_thread=False)
            version = self._db.execute("PRAGMA user_version").fetchone()[0]
        except sqlite3.DatabaseError as exc:
            raise StoreError(f"Veritabanı dosyası açılamadı: {path} ({exc}). "
                             "Dosyayı yedekleyip silersen backend yenisini kurar.") from None
        if version > SCHEMA_VERSION:
            raise StoreError(f"{path} daha yeni bir Ground Station sürümüyle yazılmış (tablo sürümü {version}, "
                             f"bu kod {SCHEMA_VERSION}). Kodu güncelle ya da GS_DB ile başka dosya seç.")
        # WAL: the screen can read while the backend writes; NORMAL: no disk flush per
        # message (a power cut may lose the last second, never break the file).
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute("PRAGMA synchronous=NORMAL")
        self._db.executescript(TABLES)
        self._db.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
        self._db.commit()

    # ---- writing ---------------------------------------------------------------

    def _run(self, sql: str, params: tuple) -> None:
        if not self.ok:
            return
        with self._lock:
            try:
                self._db.execute(sql, params)
                self._db.commit()
            except sqlite3.Error as exc:
                # One warning, then memory only: the screen must keep working.
                self.ok = False
                log.warning("Database %s not writable (%s); keeping missions in memory only", self.path, exc)

    def save_mission(self, mission: dict, command_data: dict | None, survey: dict | None,
                     anomalies: list[dict]) -> None:
        """Insert or replace one mission's row; a new mission goes to the end of the order."""
        self._run(
            "INSERT INTO missions (mission_id, seq, record, command_data, survey, anomalies) "
            "VALUES (?, (SELECT COALESCE(MAX(seq), 0) + 1 FROM missions), ?, ?, ?, ?) "
            "ON CONFLICT(mission_id) DO UPDATE SET record=excluded.record, "
            "command_data=excluded.command_data, survey=excluded.survey, anomalies=excluded.anomalies",
            (mission["mission_id"], _text(mission), _text(command_data), _text(survey), _text(anomalies)),
        )

    def add_revision(self, mission_id: str, kind: str, received_at: str, body: dict) -> None:
        self._run(
            "INSERT INTO revisions (mission_id, kind, received_at, body) VALUES (?, ?, ?, ?)",
            (mission_id, kind, received_at, _text(body)),
        )

    def load_revisions(self) -> list[dict]:
        """Every saved revision, oldest first: {mission_id, kind, received_at, body}."""
        with self._lock:
            rows = self._db.execute(
                "SELECT mission_id, kind, received_at, body FROM revisions ORDER BY id"
            ).fetchall()
        return [{"mission_id": r[0], "kind": r[1], "received_at": r[2], "body": json.loads(r[3])} for r in rows]

    def add_event(self, event: dict) -> None:
        self._run(
            "INSERT OR REPLACE INTO events (id, time, mission_id, category, body) VALUES (?, ?, ?, ?, ?)",
            (int(event["id"]), event["time"], event.get("mission_id"), event["category"], _text(event)),
        )

    # ---- reading ---------------------------------------------------------------

    def load_missions(self) -> list[dict]:
        """Every saved mission, oldest first: {mission, command_data, survey, anomalies}."""
        with self._lock:
            rows = self._db.execute(
                "SELECT record, command_data, survey, anomalies FROM missions ORDER BY seq"
            ).fetchall()
        return [
            {"mission": _value(r[0]), "command_data": _value(r[1]), "survey": _value(r[2]),
             "anomalies": _value(r[3]) or []}
            for r in rows
        ]

    def last_event_id(self) -> int:
        with self._lock:
            return self._db.execute("SELECT COALESCE(MAX(id), 0) FROM events").fetchone()[0]

    def mission_events(self, mission_id: str, start: str | None, end: str | None,
                       context_categories: tuple[str, ...], limit: int = 5000) -> list[dict]:
        """Candidates for one mission's report, from the whole history, oldest first:
        the mission's own events, plus events of context_categories without a mission
        while it ran. The window follows report.mission_events: with no start the first
        own event starts it; the last own event stretches the end. That function makes
        the final choice; this only fetches the candidates."""
        with self._lock:
            own = [json.loads(r[0]) for r in self._db.execute(
                "SELECT body FROM events WHERE mission_id = ? ORDER BY id LIMIT ?", (mission_id, limit)
            ).fetchall()]
            if not start and own:
                start = own[0]["time"]
            if own:
                end = max(end or own[-1]["time"], own[-1]["time"])
            context = []
            if start and context_categories:
                marks = ",".join("?" for _ in context_categories)
                context = [json.loads(r[0]) for r in self._db.execute(
                    f"SELECT body FROM events WHERE mission_id IS NULL AND category IN ({marks}) "
                    "AND time >= ? AND (? IS NULL OR time <= ?) ORDER BY id LIMIT ?",
                    (*context_categories, start, end, end, limit),
                ).fetchall()]
        return sorted(own + context, key=lambda e: int(e["id"]))

    def close(self) -> None:
        with self._lock:
            self._db.close()
