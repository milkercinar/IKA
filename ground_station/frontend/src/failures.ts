// Pure: why a mission failed, in Turkish (GS-FAILURE-REASONS-001).
//
// The rover sends a failed mission as mission/status state "failed" with a code in
// error_code and an English sentence in detail (contract unchanged: error_code is
// free text). The screen shows the Turkish label big and keeps the code and the
// English detail as the small "ayrıntı". An unknown code is shown as the code itself,
// because the rover can add codes later.
//
// Sources of the codes:
// - Gazebo / physical Gateway: ros2_ws/src/rover_gateway/rover_gateway/commands.py
//   (the GOAL_* labels are Oğuzhan's wording, HANDOFF 2026-12-03, ADR 2026-12-03
//   "Navigasyon Başarısızlık Nedenleri");
// - survey node: ros2_ws/src/rover_survey/rover_survey/{coverage,survey_node}.py;
// - Fake Rover: ros2_ws/src/rover_mock/standalone/src/rover_mock_gateway/{fake_rover,survey}.py.
// Navigation reasons are about driving cost only, never a safety or survey statement.

export const FAILURE_LABELS: Record<string, string> = {
  // Navigation (ADR 2026-12-03)
  GOAL_NOT_TRAVERSABLE:
    "Hedef geçilmez zeminde (engel, dik eğim, basamak veya çukur); araç ulaşabildiği en yakın noktada durdu",
  GOAL_OUTSIDE_MAP: "Hedef haritalanan alanın dışında",
  GOAL_NOT_REACHED: "Hedefe sürülebilir yol bulunamadı (kapalı ya da kesik)",
  NAV2_ABORTED: "Navigasyon vazgeçti; nedenini gösterecek harita yoktu",
  NAV2_UNAVAILABLE: "Navigasyon (Nav2) çalışmıyor",
  NAV2_REJECTED: "Navigasyon hedefi kabul etmedi",
  // Command checks
  INVALID_COMMAND: "Komut sözleşmeye uymadı, araç reddetti",
  ROVER_ID_MISMATCH: "Komut başka bir araca gönderilmiş",
  WGS84_NOT_SUPPORTED: "Araç GPS (WGS84) hedefini kabul etmiyor; haritada yerel hedef seçin",
  WGS84_NOT_SUPPORTED_BY_FAKE_ROVER: "Fake Rover yalnız yerel harita hedefi kabul eder",
  HOME_NOT_CONFIGURED: "Ev konumu tanımlı değil",
  PREEMPTED_BY_NEW_MISSION: "Yeni görev başladığı için bu görev bırakıldı",
  BATTERY_LOW: "Batarya düşük, yeni görev reddedildi",
  // Survey
  SURVEY_NOT_AVAILABLE: "Tarama servisi çalışmıyor",
  SURVEY_REJECTED: "Tarama alanı araç tarafından reddedildi",
  SURVEY_POLICY_MISMATCH: "Tarama kuralı sürümü araçtakiyle uyuşmuyor",
  SURVEY_FAILED: "Tarama başarısız oldu",
  INVALID_SURVEY_POLYGON: "Tarama alanı geçersiz (en az 3 köşe, kendini kesmeyen çizgi)",
  SURVEY_AREA_OUT_OF_LIMITS: "Tarama alanı izin verilen büyüklükte değil",
  SURVEY_AREA_OUT_OF_FAKE_LIMITS: "Tarama alanı Fake Rover'ın sınırları dışında",
  SURVEY_POLYGON_NOT_IN_MAP: "Tarama alanı harita çerçevesinde değil (GPS ile tarama kapalı)",
};

// telemetry/status fault_codes (free text in the contract); same table as backend failures.py.
export const FAULT_LABELS: Record<string, string> = {
  LOW_BATTERY: "Batarya düşük",
  DETECTOR_DEGRADED: "Dedektör bozuk ölçüyor (bu sırada taranan zemin geçerli kanıt değil)",
  LOCALIZATION_LOST: "Konum kaybı (araç bekliyor, tarama yok)",
};

export function faultText(code: string): string {
  return FAULT_LABELS[code] ?? code;
}

export interface FailureReason {
  label: string; // Turkish, or the code itself when it is unknown
  code: string | null;
  known: boolean;
  distanceM: number | null; // "Stopped X.X m from the goal." in detail
  detail: string; // the rover's own sentence (English), "" if none
}

const STOPPED_RE = /Stopped (\d+(?:\.\d+)?) m from the goal/;

export function stoppedDistance(detail: string | null | undefined): number | null {
  const m = detail ? STOPPED_RE.exec(detail) : null;
  return m ? Number(m[1]) : null;
}

export function failureReason(code: string | null | undefined, detail?: string | null): FailureReason {
  const c = code ? code.trim() : "";
  const known = c in FAILURE_LABELS;
  const label = known ? FAILURE_LABELS[c] : c || detail || "Sebep bildirilmedi";
  return { label, code: c || null, known, distanceM: stoppedDistance(detail), detail: detail ?? "" };
}

// One line for small places (mission history): label, then the distance if known.
export function failureLine(r: FailureReason): string {
  return r.distanceM !== null ? `${r.label} · hedefe ${r.distanceM.toFixed(1)} m` : r.label;
}

// Hover text: the code and the rover's English sentence.
export function failureTitle(r: FailureReason): string {
  return [r.code, r.detail].filter(Boolean).join(": ");
}
