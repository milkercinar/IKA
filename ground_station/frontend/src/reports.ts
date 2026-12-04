// Mission report download (GS-REPORT-EXPORT-001), "Veri & Raporlar" -> "Görev raporu".
// The backend writes the report (backend/src/gs_backend/report.py); the screen only
// lists the missions and links the two files:
//   GET /api/missions/{mission_id}/report.csv   GET /api/missions/{mission_id}/report.pdf
import { isMissionActive, type Mission } from "./types";

export type ReportFormat = "csv" | "pdf";

export function reportUrl(missionId: string, format: ReportFormat): string {
  return `/api/missions/${encodeURIComponent(missionId)}/report.${format}`;
}

const COMMAND_WORDS: Record<string, string> = {
  command_navigate: "Hedefe git",
  command_survey_area: "Alanı tara",
  command_return_home: "Eve dön",
};

const STATE_WORDS: Record<string, string> = {
  created: "oluşturuldu",
  accepted: "kabul edildi",
  running: "sürüyor",
  completed: "tamamlandı",
  failed: "başarısız",
  cancelled: "iptal edildi",
};

export function commandWord(m: Mission): string {
  return m.command ? COMMAND_WORDS[m.command] ?? m.command : "Dışarıdan başlayan görev";
}

export function stateWord(m: Mission): string {
  if (m.orphaned_after_s !== undefined || m.superseded_by) return "sonuç gelmedi";
  if (m.state === null) return m.no_answer_after_s !== undefined ? "yanıt yok" : "gönderildi";
  return STATE_WORDS[m.state] ?? m.state;
}

// "14:20" in the operator's local time; "" when the time is unknown.
export function clock(iso?: string): string {
  if (!iso) return "";
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? "" : d.toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" });
}

// One line in the mission picker: "Alanı tara · tamamlandı · 14:20 · 49cd602d".
export function missionLabel(m: Mission): string {
  return [commandWord(m), stateWord(m), clock(m.created_at ?? m.updated_at), m.mission_id.slice(0, 8)]
    .filter(Boolean)
    .join(" · ");
}

// The mission chosen by default: the one still running, else the newest (the list is newest first).
export function defaultMission(missions: Mission[]): string | null {
  return (missions.find(isMissionActive) ?? missions[0])?.mission_id ?? null;
}
