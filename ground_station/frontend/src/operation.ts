// TURAN Ground screen helpers (W10), the part without React so it can be tested.
// The layout follows the TURAN Ground reference design
// (docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md), but every number on
// screen comes from the contract. A box the contract has no field for says
// "yok" and why, instead of showing a made-up value.
import type { SurveyStatus } from "./types";

export type TabKey = "ops" | "plan" | "map3d" | "modules" | "data" | "settings";

export const TABS: { key: TabKey; label: string }[] = [
  { key: "ops", label: "Operasyon" },
  { key: "plan", label: "Görev Planlama" },
  { key: "map3d", label: "3B Harita" },
  { key: "modules", label: "Modüller" },
  { key: "data", label: "Veri & Raporlar" },
  { key: "settings", label: "Ayarlar" },
];

// Why a box of the reference design is empty today. One place, so the same
// sentence shows everywhere (tooltips, notes) and the tests can check it.
export const MISSING = {
  rtk: "Sözleşme 1.1.0 telemetry_pose şemasında fix kalitesi alanı yok.",
  temperature: "Sıcaklık (Jetson/motor) sözleşmede yok.",
  pause: "Duraklat/Devam bugün MQTT komutu değil (ayrı ADR + sözleşme sürümü gerekir).",
  manual: "Ağ üzerinden manuel kontrol yetki ve ölü-adam kabulü olmadan açılmaz.",
  route: "Rota takibi (Follow Route) bugün MQTT komutu değil.",
  lane: "Şerit aralığı ve hız limiti survey_area komutunda yok; rover kendi politikasıyla seçer.",
  eta: "Tahmini süre sözleşmede yok.",
  panorama: "360° panorama ve çoklu kamera henüz yok; aktif sözleşme tek ön kamera.",
  module: "Modül tanıma protokolü ve modül donanımı henüz yok.",
  basemap: "Uydu/arazi altlığı için WGS84 + RTK fixed ve çevrimdışı harita kararı gerekir.",
  export3d: "3B harita dışa aktarma formatı henüz belirlenmedi (canlı harita yalnız ekranda).",
} as const;

// operating_state (telemetry_status) in operator words.
export const OPERATING_TEXT: Record<string, string> = {
  idle: "Beklemede",
  manual: "Manuel",
  autonomous: "Otonom",
  stopped: "Durduruldu",
  fault: "Arıza",
};

export const RUNTIME_TEXT: Record<string, string> = {
  fake: "Fake Rover",
  gazebo: "Gazebo",
  real: "Gerçek rover",
};

export function operatingLabel(state: string | undefined, missionRunning: boolean): string {
  if (!state) return "Durum yok";
  const word = OPERATING_TEXT[state] ?? state;
  return state === "autonomous" && missionRunning ? `${word} (Görevde)` : word;
}

// "ok" green, "warn" amber, "bad" red: the colour of the state chip.
export function operatingTone(state: string | undefined, health: string | undefined): "ok" | "warn" | "bad" {
  if (state === "fault" || health === "error") return "bad";
  if (!state || state === "stopped" || health === "warning") return "warn";
  return "ok";
}

// The contract gives metres per second; the design shows km/h. Both are shown.
export function speedText(mps: number | null | undefined): string {
  if (mps === null || mps === undefined) return "-";
  return `${(mps * 3.6).toFixed(1)} km/sa`;
}

// "%76 (48.2 V)" when the rover sends a voltage, "%76" when it does not.
export function batteryText(percentage: number | undefined, voltage: number | null | undefined): string {
  if (percentage === undefined) return "-";
  const p = `%${percentage.toFixed(0)}`;
  return voltage === null || voltage === undefined ? p : `${p} (${voltage.toFixed(1)} V)`;
}

// Mission status box: requested / scanned / left, straight from mission/survey_status.
// "Taranan" counts valid + degraded scans (both were driven over); "Kalan" is the
// part not scanned yet. Unreachable ground is shown on its own, never as "kalan".
export interface MissionSummary {
  percent: number;
  requested: number;
  scanned: number;
  left: number;
  unreachable: number;
}

export function missionSummary(s: SurveyStatus | null | undefined): MissionSummary | null {
  if (!s) return null;
  const a = s.areas_m2;
  return {
    percent: s.progress_percent,
    requested: a.requested,
    scanned: a.valid_scanned + a.degraded,
    left: a.unknown,
    unreachable: a.unreachable,
  };
}

export function areaText(m2: number): string {
  return `${m2.toLocaleString("tr-TR", { maximumFractionDigits: 1 })} m²`;
}

// The time and date at the top right, like "14:27:36" and "26 Oca 2026".
export function clockParts(ms: number): { time: string; date: string } {
  const d = new Date(ms);
  return {
    time: d.toLocaleTimeString("tr-TR", { hour12: false }),
    date: d.toLocaleDateString("tr-TR", { day: "numeric", month: "short", year: "numeric" }),
  };
}
