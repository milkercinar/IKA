// W08: operator request (voice or typed) -> high-level DRAFT -> operator approval.
// Pure helpers (tested in voice.test.ts); the panel is VoiceRequest.tsx.
// The backend (gs_backend/drafts.py) makes the draft and never sends it; only
// "Onayla ve gönder" sends, once. Speech becomes text in the browser (Web
// Speech API, Safari/Chrome); audio never reaches our backend.
import type { Point } from "./types";

export type DraftAction =
  | "navigate_to" | "survey_area" | "stop" | "return_home"
  | "not_allowed" | "unknown" | "capture_image" | "inspect" | "generate_report";
export type DraftStatus = "ready" | "needs_input" | "rejected";

export interface Draft {
  draft_id: string;
  text: string;
  source: "voice" | "typed";
  action: DraftAction | null;
  status: DraftStatus;
  summary: string;
  params: {
    target?: { x_m: number; y_m: number; yaw_rad: number };
    boundary?: { x_m: number; y_m: number }[];
    mission_id?: string | null;
    reason?: string;
  } | null;
  problems: string[];
  warnings: string[];
  created_at: string;
  expires_at: string;
  decision: "approved" | "rejected" | null;
}

export const ACTION_LABEL: Record<string, string> = {
  navigate_to: "Noktaya git (navigate)",
  survey_area: "Alan tara (survey_area)",
  stop: "Durdur (stop)",
  return_home: "Eve dön (return_home)",
  not_allowed: "İzin yok",
  unknown: "Anlaşılmadı",
  capture_image: "Fotoğraf (TBD)",
  inspect: "İncele (TBD)",
  generate_report: "Rapor (TBD)",
};

export const STATUS_LABEL: Record<DraftStatus, { text: string; tone: "ok" | "warn" | "bad" }> = {
  ready: { text: "Onaya hazır", tone: "ok" },
  needs_input: { text: "Eksik bilgi", tone: "warn" },
  rejected: { text: "Gönderilemez", tone: "bad" },
};

export const DRAFT_ERROR_TEXT: Record<string, string> = {
  DRAFT_EXPIRED: "taslağın süresi doldu (2 dk). İsteği yeniden söyleyin.",
  DRAFT_ALREADY_DECIDED: "bu taslak zaten onaylandı ya da reddedildi.",
  DRAFT_NOT_READY: "taslak onaya hazır değil.",
  DRAFT_NOT_FOUND: "taslak bulunamadı (backend yeniden başlamış olabilir).",
};

export const EXAMPLES = ["x 5 y 3 noktasına git", "0 0 ile 10 8 arasını tara", "dur", "eve dön"];

// Seconds until the draft expires (never below 0).
export function secondsLeft(draft: Pick<Draft, "expires_at">, nowMs: number): number {
  return Math.max(0, Math.ceil((Date.parse(draft.expires_at) - nowMs) / 1000));
}

export function canApprove(draft: Draft, nowMs: number): boolean {
  return draft.status === "ready" && draft.decision === null && secondsLeft(draft, nowMs) > 0;
}

// What the map should preview for a draft: its target or its rectangle.
export function draftPreview(draft: Draft | null): { target: Point | null; area: Point[] } {
  const t = draft?.params?.target;
  const b = draft?.params?.boundary;
  return {
    target: t ? { x: t.x_m, y: t.y_m } : null,
    area: b ? b.map((p) => ({ x: p.x_m, y: p.y_m })) : [],
  };
}

// ---- Web Speech API (not in TypeScript's DOM types) ----------------------------
export interface Recognizer {
  lang: string;
  interimResults: boolean;
  continuous: boolean;
  start(): void;
  stop(): void;
  onresult: ((e: { results: ArrayLike<ArrayLike<{ transcript: string }> & { isFinal: boolean }> }) => void) | null;
  onerror: ((e: { error: string }) => void) | null;
  onend: (() => void) | null;
}

export function speechRecognizer(w: unknown = globalThis): (new () => Recognizer) | null {
  const g = w as { SpeechRecognition?: new () => Recognizer; webkitSpeechRecognition?: new () => Recognizer };
  return g.SpeechRecognition ?? g.webkitSpeechRecognition ?? null;
}

export const SPEECH_ERROR_TEXT: Record<string, string> = {
  "not-allowed": "mikrofon izni verilmedi (tarayıcı adres çubuğundan izin verin).",
  "service-not-allowed": "tarayıcı konuşma tanımayı kapattı (Mac: Sistem Ayarları > Klavye > Dikte açık olmalı).",
  "no-speech": "ses duyulmadı, yeniden deneyin.",
  "audio-capture": "mikrofon bulunamadı.",
  network: "konuşma tanıma servisine ulaşılamadı; yazarak deneyin.",
  aborted: "dinleme durduruldu.",
};

// Join recognizer results into one text and say whether it is final.
export function transcript(results: ArrayLike<ArrayLike<{ transcript: string }> & { isFinal: boolean }>): {
  text: string;
  final: boolean;
} {
  let text = "";
  let final = results.length > 0;
  for (let i = 0; i < results.length; i++) {
    text += results[i][0]?.transcript ?? "";
    if (!results[i].isFinal) final = false;
  }
  return { text: text.trim(), final };
}
