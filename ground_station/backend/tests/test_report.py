"""GS-REPORT-EXPORT-001: mission report as CSV and PDF ("Veri & Raporlar" -> "Görev raporu")."""

from __future__ import annotations

import csv
import io
import shutil
import subprocess

import pytest
from fastapi.testclient import TestClient

from conftest import message, raw, status_data
from test_api import RecordingTransport

from gs_backend.main import create_app
from gs_backend.pdf import text_width, wrap
from gs_backend.report import STATEMENT, polygon_area
from gs_backend.state import RoverState

SQUARE = [{"x_m": 0, "y_m": 0}, {"x_m": 6, "y_m": 0}, {"x_m": 6, "y_m": 4}, {"x_m": 0, "y_m": 4}]
# DECISIONS.md: the report never calls an area safe / clean / mine-free.
FORBIDDEN = ("güvenli bölge", "mayınsız", "temizlendi", "temiz alan")


@pytest.fixture
def transport(settings, contract):
    return RecordingTransport(settings, contract, RoverState(contract))


@pytest.fixture
def client(transport):
    with TestClient(create_app(transport=transport)) as c:
        yield c


def rover_says(transport, topic: str, data: dict) -> None:
    path = transport.contract[topic].path
    assert transport.handle_incoming(path, raw(message(data)), False).value == "accepted"


def survey_status(mid: str, phase: str = "partial", hazards: int = 1) -> dict:
    return {
        "mission_id": mid, "state": "completed", "phase": phase, "progress_percent": 80,
        "areas_m2": {"requested": 24, "reachable": 20, "valid_scanned": 18.5, "degraded": 1.5,
                     "unknown": 0, "unreachable": 4},
        "suspected_hazard_count": hazards, "detail": "fake survey", "completion_code": "PARTIAL_UNREACHABLE",
        "policy_version": "survey-policy-v0.1",
    }


def anomaly_list(mid: str, *ids: str) -> dict:
    return {
        "mission_id": mid, "coordinate_system": "local_map", "frame_id": "map",
        "anomalies": [
            {"anomaly_id": aid, "position": {"x_m": 3.0, "y_m": 1.25, "z_m": 0.0}, "position_uncertainty_m": 0.5,
             "confidence": 0.62, "detector_id": "ground_detector", "observation_count": 4,
             "classification": "suspected_hazard"}
            for aid in ids
        ],
    }


def finished_survey(client, transport) -> str:
    rover_says(transport, "telemetry_status", status_data("autonomous"))
    mid = client.post("/api/missions/survey", json={"boundary": SQUARE}).json()["mission_id"]
    rover_says(transport, "mission_status", {"mission_id": mid, "state": "running", "progress_percent": 10,
                                             "detail": "started"})
    rover_says(transport, "perception_ground_anomalies", anomaly_list(mid, "a-1", "a-2"))
    rover_says(transport, "perception_ground_anomalies", anomaly_list(mid, "a-1"))  # a-2 dropped
    rover_says(transport, "mission_survey_status", survey_status(mid))
    rover_says(transport, "mission_status", {"mission_id": mid, "state": "completed", "progress_percent": 80,
                                             "detail": "survey partial"})
    return mid


def rows(text: str) -> list[list[str]]:
    assert text.startswith("﻿")  # BOM: Excel reads the Turkish letters right
    return list(csv.reader(io.StringIO(text[1:])))


def test_survey_report_csv_has_every_required_part(client, transport):
    mid = finished_survey(client, transport)
    r = client.get(f"/api/missions/{mid}/report.csv")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    assert f'gorev_raporu_{mid[:8]}_' in r.headers["content-disposition"]
    table = rows(r.content.decode("utf-8"))
    fields = {(row[0], row[1]): row[2] for row in table if len(row) == 3}
    # GROUND_SURVEY_UI.md: mode, timestamps, frame/georeference, software revision, statement
    assert fields[("Künye", "Veri kaynağı (mod)")] == "Fake (simülasyon)"
    assert fields[("Künye", "Rapor zamanı")].endswith("UTC")
    assert fields[("Künye", "Harita çerçevesi")] == "map (local_map), metre"
    assert fields[("Künye", "Coğrafi referans")].startswith("yok (yalnız local_map)")
    assert fields[("Künye", "Yazılım sürümü")].startswith("GS backend ")
    assert fields[("Künye", "Sözleşme")] == "MQTT 1.3.0, şema 1.0.0"
    assert fields[("Not", "Uyarı")] == STATEMENT
    # the mission itself
    assert fields[("Görev özeti", "Görev kimliği")] == mid
    assert fields[("Görev özeti", "Komut")] == "Alanı tara"
    assert fields[("Görev özeti", "Durum")] == "tamamlandı"
    assert fields[("Komut ayrıntısı", "Alan (köşelerden)")] == "24,0 m²"
    assert fields[("Tarama sonucu", "Aşama")] == "kısmen bitti"
    assert fields[("Tarama sonucu", "Ulaşılamayan alan")] == "4,0 m²"
    corners = [row for row in table if row and row[0] == "Tarama alanı köşeleri"]
    assert len(corners) == 1 + 4  # header + 4 corners
    points = [row for row in table if row and row[0].startswith("Şüpheli noktalar")]
    assert [p[1] for p in points[1:]] == ["a-1", "a-2"]
    assert points[2][-1] == "rover listesinden çıktı"  # dropped points are kept, never deleted
    events = [row for row in table if row and row[0] == "Olaylar"][1:]
    assert any("Komut gönderildi: Alanı tara" in e[-1] for e in events)
    assert any("tamamlandı" in e[-1] for e in events)


def test_pdf_is_a_readable_a4_document_with_turkish_letters(client, transport, tmp_path):
    mid = finished_survey(client, transport)
    r = client.get(f"/api/missions/{mid}/report.pdf")
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/pdf"
    assert r.content.startswith(b"%PDF-1.4") and r.content.rstrip().endswith(b"%%EOF")
    if shutil.which("pdftotext") is None:
        pytest.skip("pdftotext not installed; the structure checks above passed")
    path = tmp_path / "r.pdf"
    path.write_bytes(r.content)
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True,
                          check=True).stdout
    for needle in (STATEMENT, "Görev özeti", "Şüpheli noktalar", "Tarama sonucu", "Coğrafi referans",
                   "Fake (simülasyon)", mid, "Sayfa 1/"):
        assert needle in text, needle


def test_long_event_log_flows_onto_more_pages(client, transport):
    mid = finished_survey(client, transport)
    for i in range(120):
        transport.events.add("note", f"Uzun deneme satırı {i} " + "ğüşiöç " * 12, category="mission",
                             mission_id=mid)
    pdf = client.get(f"/api/missions/{mid}/report.pdf").content
    assert pdf.count(b"/Type /Page ") >= 3


def test_navigate_report_and_unknown_mission(client, transport):
    mid = client.post(
        "/api/missions/navigate",
        json={"coordinate_system": "local_map", "target": {"x_m": 5, "y_m": 3, "yaw_rad": 0}},
    ).json()["mission_id"]
    table = rows(client.get(f"/api/missions/{mid}/report.csv").content.decode("utf-8"))
    fields = {(row[0], row[1]): row[2] for row in table if len(row) == 3}
    assert fields[("Komut ayrıntısı", "Hedef (x, y)")] == "5,00 m, 3,00 m"
    assert fields[("Görev özeti", "Durum")] == "gönderildi, yanıt yok"
    assert not any(row and row[0].startswith("Şüpheli") for row in table)  # no survey, no hazard table
    for kind in ("csv", "pdf"):
        r = client.get(f"/api/missions/nope/report.{kind}")
        assert r.status_code == 404
        assert r.json()["detail"] == {"error": "MISSION_NOT_FOUND"}


def test_failed_mission_reason_is_turkish(client, transport):
    mid = client.post(
        "/api/missions/navigate",
        json={"coordinate_system": "local_map", "target": {"x_m": 5, "y_m": 3, "yaw_rad": 0}},
    ).json()["mission_id"]
    rover_says(transport, "mission_status", {"mission_id": mid, "state": "failed", "progress_percent": 30,
                                             "detail": "goal outside", "error_code": "GOAL_OUTSIDE_MAP"})
    text = client.get(f"/api/missions/{mid}/report.csv").content.decode("utf-8")
    assert "Hedef haritalanan alanın dışında, kod GOAL_OUTSIDE_MAP" in text


def test_report_words_never_call_ground_safe(client, transport):
    mid = finished_survey(client, transport)
    rover_says(transport, "perception_ground_anomalies", anomaly_list(mid))  # all dropped
    for kind in ("csv", "pdf"):
        body = client.get(f"/api/missions/{mid}/report.{kind}").content
        text = body.decode("utf-8") if kind == "csv" else body.decode("cp1254", errors="replace")
        for word in FORBIDDEN:
            assert word not in text.lower()


def test_helpers():
    assert polygon_area(SQUARE) == 24
    assert text_width("ğ", "F1", 10) == text_width("g", "F1", 10)
    lines = wrap("kısa " * 40 + "x" * 300, "F1", 9, 200)
    assert all(text_width(line, "F1", 9) <= 200 for line in lines)
    assert "".join(lines).replace(" ", "").endswith("x" * 300)
