"""Turkish labels for mission failure codes (GS-FAILURE-REASONS-001).

The rover sends mission/status state "failed" with a code in error_code and an
English sentence in detail (contract unchanged: error_code is free text). The
event log shows the Turkish label with the code; an unknown code stays as it is,
because the rover can add codes later. Same table as frontend/src/failures.ts
(tests/test_failures.py keeps the two equal).
"""

from __future__ import annotations

FAILURE_LABELS: dict[str, str] = {
    # Navigation (ADR 2026-12-03 "Navigasyon Başarısızlık Nedenleri", HANDOFF 2026-12-03)
    "GOAL_NOT_TRAVERSABLE": (
        "Hedef geçilmez zeminde (engel, dik eğim, basamak veya çukur); araç ulaşabildiği en yakın noktada durdu"
    ),
    "GOAL_OUTSIDE_MAP": "Hedef haritalanan alanın dışında",
    "GOAL_NOT_REACHED": "Hedefe sürülebilir yol bulunamadı (kapalı ya da kesik)",
    "NAV2_ABORTED": "Navigasyon vazgeçti; nedenini gösterecek harita yoktu",
    "NAV2_UNAVAILABLE": "Navigasyon (Nav2) çalışmıyor",
    "NAV2_REJECTED": "Navigasyon hedefi kabul etmedi",
    # Command checks
    "INVALID_COMMAND": "Komut sözleşmeye uymadı, araç reddetti",
    "ROVER_ID_MISMATCH": "Komut başka bir araca gönderilmiş",
    "WGS84_NOT_SUPPORTED": "Araç GPS (WGS84) hedefini kabul etmiyor; haritada yerel hedef seçin",
    "WGS84_NOT_SUPPORTED_BY_FAKE_ROVER": "Fake Rover yalnız yerel harita hedefi kabul eder",
    "HOME_NOT_CONFIGURED": "Ev konumu tanımlı değil",
    "PREEMPTED_BY_NEW_MISSION": "Yeni görev başladığı için bu görev bırakıldı",
    "BATTERY_LOW": "Batarya düşük, yeni görev reddedildi",
    # Survey
    "SURVEY_NOT_AVAILABLE": "Tarama servisi çalışmıyor",
    "SURVEY_REJECTED": "Tarama alanı araç tarafından reddedildi",
    "SURVEY_POLICY_MISMATCH": "Tarama kuralı sürümü araçtakiyle uyuşmuyor",
    "SURVEY_FAILED": "Tarama başarısız oldu",
    "INVALID_SURVEY_POLYGON": "Tarama alanı geçersiz (en az 3 köşe, kendini kesmeyen çizgi)",
    "SURVEY_AREA_OUT_OF_LIMITS": "Tarama alanı izin verilen büyüklükte değil",
    "SURVEY_AREA_OUT_OF_FAKE_LIMITS": "Tarama alanı Fake Rover'ın sınırları dışında",
    "SURVEY_POLYGON_NOT_IN_MAP": "Tarama alanı harita çerçevesinde değil (GPS ile tarama kapalı)",
}


# telemetry/status fault_codes (free text in the contract). Same table as frontend/src/failures.ts.
FAULT_LABELS: dict[str, str] = {
    "LOW_BATTERY": "Batarya düşük",
    "DETECTOR_DEGRADED": "Dedektör bozuk ölçüyor (bu sırada taranan zemin geçerli kanıt değil)",
    "LOCALIZATION_LOST": "Konum kaybı (araç bekliyor, tarama yok)",
}


def fault_text(code: str) -> str:
    """'<Türkçe> (CODE)' for a known fault code, the code itself otherwise."""
    return f"{FAULT_LABELS[code]} ({code})" if code in FAULT_LABELS else code


def failure_text(code: str | None, detail: str | None = None) -> str:
    """'<Türkçe>, kod <CODE>' for a known code, the code itself for an unknown one, else the detail."""
    if code and code in FAILURE_LABELS:
        return f"{FAILURE_LABELS[code]}, kod {code}"
    return code or detail or ""
