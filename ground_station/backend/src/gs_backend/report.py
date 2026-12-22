"""Mission report: one mission's evidence as CSV or PDF (GS-REPORT-EXPORT-001).

"Veri & Raporlar" -> "Görev raporu" downloads these. Everything comes from what the
backend already has in memory (no new MQTT topic, contract 1.2.0 unchanged):
the mission (state.py), the command the screen sent, the last survey status and the
suspected points of that mission, and the event log.

docs/07_ground_station/GROUND_SURVEY_UI.md: every export/report includes mode, timestamps,
map frame/georeference state, software/config revision and the statement that rover
evidence is not land-clearance certification. DECISIONS.md: a scanned area is never
called safe; suspected points are candidates, not confirmed mines.

`build_report` makes a plain structure (sections of fields or tables); `report_csv`
and `report_pdf` only draw it, so both files always say the same thing.
"""

from __future__ import annotations

import csv
import io
import math
import subprocess
from datetime import datetime
from importlib import metadata
from pathlib import Path

from .contract import parse_timestamp
from .events import COMMAND_LABELS, MISSION_STATES, SURVEY_PHASES, duration_text
from .failures import failure_text
from .pdf import PAGE_H, PAGE_W, Page, build_pdf, text_width, wrap

REPORT_FORMAT = "gs-report-v1"
STATEMENT = "Rover kanıtı arazi temizleme sertifikası değildir."
STATEMENT_DETAIL = (
    "Şüpheli noktalar adaydır, doğrulanmış mayın değildir. İşaret bulunmayan bir bölge için "
    "yalnızca \"işaret bulunmadı\" denebilir; bu rapor bir bölgenin tehlikesiz olduğunu göstermez."
)

SOURCE_TEXT = {
    "fake": "Fake (simülasyon)",
    "gazebo": "Gazebo (simülasyon)",
    "physical": "Fiziksel araç",
    "unknown": "bilinmiyor",
}
CHANGE_TEXT = {"new": "ilk bildirim", "revised": "güncellendi", "dropped": "listeden çıktı",
               "back": "yeniden listede"}
LEVEL_TEXT = {"info": "bilgi", "warn": "uyarı", "error": "hata"}
AREA_LABELS = (
    ("requested", "İstenen alan"),
    ("reachable", "Ulaşılabilir alan"),
    ("valid_scanned", "Geçerli taranan alan"),
    ("degraded", "Düşük kaliteli taranan alan"),
    ("unknown", "Bilinmeyen alan"),
    ("unreachable", "Ulaşılamayan alan"),
)
# Events without a mission_id that still matter for a mission (link drops, rover status).
CONTEXT_CATEGORIES = ("link", "system", "data")


# ---- small helpers -------------------------------------------------------------------

def git_revision(repo_root: Path | None) -> str:
    """Short commit of the running code; 'bilinmiyor' outside a git checkout."""
    if repo_root is None:
        return "bilinmiyor"
    try:
        out = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=2, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return "bilinmiyor"
    return out.stdout.strip() or "bilinmiyor"


def backend_version() -> str:
    try:
        return metadata.version("ika-ground-station-backend")
    except metadata.PackageNotFoundError:
        return "bilinmiyor"


def utc_text(value: str | None) -> str:
    """'2026-12-04T10:20:01.123Z' -> '2026-12-04 10:20:01 UTC'."""
    if not value:
        return "-"
    try:
        return parse_timestamp(value).strftime("%Y-%m-%d %H:%M:%S UTC")
    except ValueError:
        return value


def seconds_between(start: str | None, end: str | None) -> float | None:
    if not start or not end:
        return None
    try:
        return (parse_timestamp(end) - parse_timestamp(start)).total_seconds()
    except ValueError:
        return None


def num(value: float, digits: int = 1) -> str:
    """Turkish decimal comma: 12.5 -> '12,5'."""
    return f"{value:.{digits}f}".replace(".", ",")


def polygon_area(points: list[dict]) -> float:
    """Shoelace area (m²) of the survey corners."""
    total = 0.0
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        total += p["x_m"] * q["y_m"] - q["x_m"] * p["y_m"]
    return abs(total) / 2


def history_summary(changes: list[dict], step: float = 0.10) -> list[dict]:
    """The report shows each point's first report, every leave/return, every confidence move
    of at least `step` and its last state; small position wiggles stay in the database only."""
    last_shown: dict[str, float] = {}
    last_index = {h["anomaly_id"]: i for i, h in enumerate(changes)}
    shown = []
    for i, h in enumerate(changes):
        aid = h["anomaly_id"]
        keep = (h["change"] != "revised" or aid not in last_shown
                or abs(h["confidence"] - last_shown[aid]) >= step - 1e-9 or last_index[aid] == i)
        if keep:
            shown.append(h)
            last_shown[aid] = h["confidence"]
    return shown


def path_length(points: list[dict]) -> float:
    return sum(math.dist((a["x_m"], a["y_m"]), (b["x_m"], b["y_m"])) for a, b in zip(points, points[1:]))


def polygon_perimeter(points: list[dict]) -> float:
    return sum(
        math.dist((p["x_m"], p["y_m"]), (q["x_m"], q["y_m"]))
        for p, q in zip(points, points[1:] + points[:1])
    )


def state_text(mission: dict) -> str:
    word = MISSION_STATES.get(mission.get("state") or "", mission.get("state") or "gönderildi, yanıt yok")
    if mission.get("orphaned_after_s") is not None:
        return f"{word} (sonuç gelmedi: rover yeniden başlamış olabilir)"
    if mission.get("superseded_by"):
        return f"{word} (sonuç gelmedi: yerine {mission['superseded_by'][:8]} başladı)"
    if mission.get("no_answer_after_s") is not None and mission.get("state") is None:
        return f"yanıt yok ({mission['no_answer_after_s']} sn içinde rover yanıt vermedi)"
    return word


# ---- the report structure -------------------------------------------------------------

def report_window(mission: dict) -> tuple[str | None, str | None]:
    """When the mission ran, for picking context events: from its first command, until
    its final state (None = still open). mission_events stretches it with own events."""
    end = mission.get("updated_at") if mission.get("state") in ("completed", "failed", "cancelled") else None
    return mission.get("created_at"), end


def mission_events(events: list[dict], mission: dict) -> list[dict]:
    """The mission's own events, plus link/system/data events while it ran."""
    mid = mission["mission_id"]
    start, end = report_window(mission)
    own = [e for e in events if e.get("mission_id") == mid]
    if not start and own:
        start = own[0]["time"]
    if own:
        end = max(end or own[-1]["time"], own[-1]["time"])
    chosen = []
    for e in events:
        if e.get("mission_id") == mid:
            chosen.append(e)
        elif not e.get("mission_id") and e.get("category") in CONTEXT_CATEGORIES and start:
            if e["time"] >= start and (end is None or e["time"] <= end):
                chosen.append(e)
    return chosen


def georef_text(georef: dict) -> str:
    """One line: fix, the rover's georeference and the W12 gap (MQTT 1.3.0), if any."""
    if not georef["absolute_allowed"]:
        return "yok (yalnız local_map). " + georef["reason"].split(" Mutlak")[0]
    text = "var: " + georef["reason"]
    geo = georef.get("georeference") or {}
    if geo.get("received"):
        text += f" Harita bağı: {geo['text']}"
        if geo.get("rms_m") is not None:
            text += f", rms {geo['rms_m']:.2f} m"
        text += "."
    overlap = georef.get("overlap")
    if overlap and overlap.get("gap_m") is not None:
        text += f" RTK ile harita konumu farkı {overlap['gap_m']:.2f} m (rapor anı)."
    return text


def build_report(record: dict, events: list[dict], meta: dict) -> dict:
    """record = RoverState.mission_record(); meta = facts about this backend (see main.py)."""
    mission = record["mission"]
    mid = mission["mission_id"]
    command = mission.get("command")
    command_data = record.get("command_data") or {}
    survey = record.get("survey")
    anomalies = record.get("anomalies") or []
    sections: list[dict] = []

    georef = meta["georef"]
    sections.append({"title": "Künye", "fields": [
        ("Rapor zamanı", utc_text(meta["generated_at"])),
        ("Rapor biçimi", REPORT_FORMAT),
        ("Rover", meta["rover_id"]),
        ("Veri kaynağı (mod)", SOURCE_TEXT.get(meta["source"], meta["source"])),
        ("Gateway uç noktası", meta.get("gateway") or "yalnız .env"),
        ("Harita çerçevesi", "map (local_map), metre"),
        ("Coğrafi referans", georef_text(georef)),
        ("Yazılım sürümü", f"GS backend {meta['gs_version']}, git {meta['git_revision']}"),
        ("Sözleşme", f"MQTT {meta['contract_version']}, şema {meta['payload_schema_version']}"),
    ]})

    duration = seconds_between(mission.get("created_at"), mission.get("updated_at"))
    reason = failure_text(mission.get("error_code"), None) if mission.get("error_code") else ""
    sent = ", ".join(
        f"{COMMAND_LABELS.get(c['command'], c['command'])} ({utc_text(c['sent_at'])[11:19]})"
        for c in mission.get("commands", [])
    )
    sections.append({"title": "Görev özeti", "fields": [
        ("Görev kimliği", mid),
        ("Komut", COMMAND_LABELS.get(command, "bu ekrandan gönderilmedi") if command else "bu ekrandan gönderilmedi"),
        ("Durum", state_text(mission)),
        ("İlerleme", f"%{num(mission.get('progress_percent') or 0, 0)}"),
        ("Gönderilme zamanı", utc_text(mission.get("created_at"))),
        ("Son durum zamanı", utc_text(mission.get("updated_at"))),
        ("Süre", duration_text(duration) if duration is not None else "-"),
        ("Rover açıklaması", mission.get("detail") or "-"),
        ("Başarısızlık nedeni", reason or "-"),
        ("Gönderilen komutlar", sent or "-"),
    ]})

    if command == "command_navigate" and command_data.get("target"):
        t = command_data["target"]
        sections.append({"title": "Komut ayrıntısı", "fields": [
            ("Hedef (x, y)", f"{num(t['x_m'], 2)} m, {num(t['y_m'], 2)} m"),
            ("Yön (yaw)", f"{num(t.get('yaw_rad', 0), 2)} rad"),
            ("Çerçeve", command_data.get("frame_id", "map")),
        ]})
    corners = command_data.get("boundary") or []
    if command == "command_survey_area" and corners:
        sections.append({"title": "Komut ayrıntısı", "fields": [
            ("Köşe sayısı", str(len(corners))),
            ("Alan (köşelerden)", f"{num(polygon_area(corners))} m²"),
            ("Çevre", f"{num(polygon_perimeter(corners))} m"),
            ("Tarama kuralı", command_data.get("policy_version", "-")),
            ("Çerçeve", command_data.get("frame_id", "map")),
        ]})
        sections.append({
            "title": "Tarama alanı köşeleri",
            "columns": ["No", "x (m)", "y (m)"],
            "widths": [0.2, 0.4, 0.4],
            "rows": [[str(i + 1), num(p["x_m"], 2), num(p["y_m"], 2)] for i, p in enumerate(corners)],
        })

    if survey:
        d = survey["data"]
        fields = [
            ("Aşama", SURVEY_PHASES.get(d["phase"], d["phase"])),
            ("İlerleme", f"%{num(d['progress_percent'], 0)}"),
        ]
        fields += [(label, f"{num(d['areas_m2'][key])} m²") for key, label in AREA_LABELS]
        fields += [
            ("Şüpheli bölge sayısı (aday)", str(d["suspected_hazard_count"])),
            ("Bitiş kodu", d.get("completion_code") or "-"),
            ("Rover açıklaması", d.get("detail") or "-"),
            ("Son tarama mesajı", utc_text(survey.get("timestamp"))),
        ]
        sections.append({"title": "Tarama sonucu", "fields": fields})

    if command == "command_survey_area" or survey or anomalies:
        sections.append({
            "title": "Şüpheli noktalar (aday, doğrulanmış mayın değil)",
            "columns": ["Kimlik", "x (m)", "y (m)", "± (m)", "Güven", "Gözlem", "Durum"],
            "widths": [0.22, 0.11, 0.11, 0.1, 0.1, 0.1, 0.26],
            "rows": [
                [a["anomaly_id"], num(a["position"]["x_m"], 2), num(a["position"]["y_m"], 2),
                 num(a["position_uncertainty_m"], 2), f"%{num(a['confidence'] * 100, 0)}",
                 str(a["observation_count"]), "listede" if a.get("listed", True) else "rover listesinden çıktı"]
                for a in anomalies
            ],
            "empty": "Rover bu görev için şüpheli nokta bildirmedi (bu, bölgenin tehlikesiz olduğu anlamına gelmez).",
        })

    history = record.get("history") or []
    routes = [h for h in history if h["kind"] == "route"]
    if routes:
        sections.append({
            "title": "Rota revizyonları (aday rota, güvenlik sertifikası değil)",
            "columns": ["Revizyon", "Zaman (UTC)", "Nokta", "Uzunluk (m)"],
            "widths": [0.16, 0.36, 0.16, 0.32],
            "rows": [
                [str(h["route_revision"]), utc_text(h.get("rover_time") or h["received_at"])[:19],
                 str(len(h["points"])), num(path_length(h["points"]))]
                for h in routes
            ],
        })
    changes = [h for h in history if h["kind"] == "anomaly"]
    if changes:
        shown = history_summary(changes)
        sections.append({
            "title": f"Şüpheli nokta geçmişi ({len(shown)}/{len(changes)} değişiklik; tamamı veritabanında, silinmez)",
            "columns": ["Zaman (UTC)", "Kimlik", "Değişiklik", "x (m)", "y (m)", "± (m)", "Güven"],
            "widths": [0.2, 0.2, 0.2, 0.1, 0.1, 0.1, 0.1],
            "rows": [
                [utc_text(h.get("rover_time") or h["received_at"])[:19], h["anomaly_id"],
                 CHANGE_TEXT.get(h["change"], h["change"]), num(h["x_m"], 2), num(h["y_m"], 2),
                 num(h["uncertainty_m"], 2), f"%{num(h['confidence'] * 100, 0)}"]
                for h in shown
            ],
        })

    chosen = mission_events(events, mission)
    sections.append({
        "title": "Olaylar",
        "columns": ["Zaman (UTC)", "Seviye", "Kaynak", "Olay"],
        "widths": [0.17, 0.08, 0.09, 0.66],
        "rows": [
            [utc_text(e["time"])[:19], LEVEL_TEXT.get(e["level"], e["level"]), e.get("source", "-"), e["text"]]
            for e in chosen
        ],
        "empty": "Bu görev için olay kaydı yok (veritabanı kapalıyken backend yeniden başlatılmış olabilir).",
    })

    return {
        "title": "Görev raporu",
        "mission_id": mid,
        "generated_at": meta["generated_at"],
        "sections": sections,
        "statement": [STATEMENT, STATEMENT_DETAIL],
    }


def file_stem(report: dict) -> str:
    """gorev_raporu_<first 8 of id>_<UTC time>."""
    when = parse_timestamp(report["generated_at"]).strftime("%Y%m%d-%H%M%S")
    safe = "".join(c for c in report["mission_id"][:8] if c.isalnum() or c in "-_") or "gorev"
    return f"gorev_raporu_{safe}_{when}"


# ---- CSV -------------------------------------------------------------------------------

def report_csv(report: dict) -> str:
    """Every row starts with its section name, so the file can be filtered in Excel.
    Field sections: Bölüm, Alan, Değer. Table sections: a header row, then the rows.
    Starts with a BOM so Excel opens the Turkish letters correctly."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["Bölüm", "Alan", "Değer"])
    w.writerow(["Rapor", "Başlık", report["title"]])
    for section in report["sections"]:
        w.writerow([])
        if "fields" in section:
            for label, value in section["fields"]:
                w.writerow([section["title"], label, value])
        else:
            w.writerow([section["title"], *section["columns"]])
            if not section["rows"] and section.get("empty"):
                w.writerow([section["title"], section["empty"]])
            for row in section["rows"]:
                w.writerow([section["title"], *row])
    w.writerow([])
    w.writerow(["Not", "Uyarı", report["statement"][0]])
    w.writerow(["Not", "Açıklama", report["statement"][1]])
    return "﻿" + buf.getvalue()


# ---- PDF -------------------------------------------------------------------------------

MARGIN = 48.0
BOTTOM = 56.0  # room for the footer
CONTENT_W = PAGE_W - 2 * MARGIN
LABEL_W = 150.0


class _Writer:
    def __init__(self) -> None:
        self.pages: list[Page] = []
        self.y = 0.0
        self.new_page()

    def new_page(self) -> None:
        self.page = Page()
        self.pages.append(self.page)
        self.y = PAGE_H - MARGIN

    def need(self, height: float) -> None:
        if self.y - height < BOTTOM:
            self.new_page()


def _table_header(wr: _Writer, columns: list[str], xs: list[float], widths: list[float]) -> None:
    wr.need(18)
    wr.page.rect(MARGIN, wr.y - 14, CONTENT_W, 16, fill=0.92)
    for col, x, cw in zip(columns, xs, widths):
        wr.page.text(x + 3, wr.y - 9.5, wrap(col, "F2", 8, cw - 6)[0], "F2", 8)
    wr.y -= 16


def report_pdf(report: dict) -> bytes:
    wr = _Writer()
    p = wr.page
    # Title block
    p.text(MARGIN, wr.y - 16, "TURAN Ground · " + report["title"], "F2", 17)
    p.text(MARGIN, wr.y - 32, f"Görev {report['mission_id']} · {utc_text(report['generated_at'])}", "F1", 9, gray=0.35)
    wr.y -= 44
    # The statement, in a box at the top (it must not be missed)
    lines = wrap(report["statement"][1], "F1", 8.5, CONTENT_W - 16)
    box_h = 20 + 11 * len(lines)
    p.rect(MARGIN, wr.y - box_h, CONTENT_W, box_h, fill=0.96, stroke=0.55)
    p.text(MARGIN + 8, wr.y - 14, report["statement"][0], "F2", 9.5)
    for i, line in enumerate(lines):
        p.text(MARGIN + 8, wr.y - 27 - 11 * i, line, "F1", 8.5, gray=0.2)
    wr.y -= box_h + 10

    for section in report["sections"]:
        wr.need(40)
        wr.y -= 8
        wr.page.text(MARGIN, wr.y - 12, section["title"], "F2", 11.5)
        wr.page.line(MARGIN, wr.y - 16, MARGIN + CONTENT_W, wr.y - 16, gray=0.5, width=0.8)
        wr.y -= 22
        if "fields" in section:
            for label, value in section["fields"]:
                lines = wrap(str(value), "F1", 9, CONTENT_W - LABEL_W)
                height = 12 * len(lines) + 2
                wr.need(height)
                wr.page.text(MARGIN, wr.y - 10, label, "F2", 9, gray=0.25)
                for i, line in enumerate(lines):
                    wr.page.text(MARGIN + LABEL_W, wr.y - 10 - 12 * i, line, "F1", 9)
                wr.y -= height
            continue
        widths = [CONTENT_W * f for f in section["widths"]]
        xs = [MARGIN + sum(widths[:i]) for i in range(len(widths))]
        _table_header(wr, section["columns"], xs, widths)
        if not section["rows"]:
            for line in wrap(section.get("empty", "-"), "F1", 8.5, CONTENT_W - 6):
                wr.need(12)
                wr.page.text(MARGIN + 3, wr.y - 10, line, "F1", 8.5, gray=0.35)
                wr.y -= 12
            continue
        for n, row in enumerate(section["rows"]):
            cells = [wrap(str(v), "F1", 8, cw - 6) for v, cw in zip(row, widths)]
            height = 10 * max(len(c) for c in cells) + 5
            if wr.y - height < BOTTOM:
                wr.new_page()
                _table_header(wr, section["columns"], xs, widths)
            if n % 2:
                wr.page.rect(MARGIN, wr.y - height, CONTENT_W, height, fill=0.975)
            for cell, x in zip(cells, xs):
                for i, line in enumerate(cell):
                    wr.page.text(x + 3, wr.y - 10 - 10 * i, line, "F1", 8)
            wr.y -= height

    total = len(wr.pages)
    for i, page in enumerate(wr.pages, start=1):
        page.line(MARGIN, 40, PAGE_W - MARGIN, 40, gray=0.75)
        page.text(MARGIN, 28, f"{report['statement'][0]} · {REPORT_FORMAT}", "F1", 7.5, gray=0.4)
        label = f"Sayfa {i}/{total}"
        page.text(PAGE_W - MARGIN - text_width(label, "F1", 7.5), 28, label, "F1", 7.5, gray=0.4)
    return build_pdf(wr.pages, title=f"Görev raporu {report['mission_id'][:8]}")


def report_meta(*, generated_at: datetime, rover_id: str, source: str, gateway: str, contract_version: str,
                payload_schema_version: str, georef: dict, repo_root: Path | None) -> dict:
    return {
        "generated_at": generated_at.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "rover_id": rover_id,
        "source": source,
        "gateway": gateway,
        "contract_version": contract_version,
        "payload_schema_version": payload_schema_version,
        "georef": georef,
        "gs_version": backend_version(),
        "git_revision": git_revision(repo_root),
    }
