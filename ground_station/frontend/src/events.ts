// Event log helpers (pure, no React): add, merge, filter, format, export.
// Backend events come over /ws; the screen adds its own "link" events for the
// browser <-> backend connection, because the backend cannot report its own absence.
import type { EventCategory, GsEvent } from "./types";

export const EVENT_LIMIT = 300;

// Adds one event unless its id is already there (a snapshot may repeat it). Oldest first.
export function addEvent(list: GsEvent[], event: GsEvent, max = EVENT_LIMIT): GsEvent[] {
  if (list.some((e) => e.id === event.id)) return list;
  return [...list, event].slice(-max);
}

// Backend list + the screen's own list, newest first (what the panel shows).
export function mergeEvents(server: GsEvent[], local: GsEvent[], max = EVENT_LIMIT): GsEvent[] {
  return [...server, ...local]
    .sort((a, b) => Date.parse(b.time) - Date.parse(a.time))
    .slice(0, max);
}

let localCounter = 0;

// Screen-side events about the browser <-> backend WebSocket.
export function linkEvent(kind: "backend_connected" | "backend_lost" | "backend_back", now: Date, downMs = 0): GsEvent {
  const texts = {
    backend_connected: "Ekran backend'e bağlandı",
    backend_lost: "Ekran ile backend arasındaki bağlantı koptu, 2 sn'de bir yeniden deneniyor",
    backend_back: `Ekran backend'e yeniden bağlandı (${Math.round(downMs / 1000)} sn kesinti), liste yenilendi`,
  };
  localCounter += 1;
  return {
    id: `ui-${localCounter}`,
    time: now.toISOString(),
    kind,
    category: "link",
    level: kind === "backend_lost" ? "error" : "info",
    text: texts[kind],
  };
}

export const FILTERS: { key: "all" | EventCategory; label: string }[] = [
  { key: "all", label: "Tümü" },
  { key: "link", label: "Bağlantı" },
  { key: "command", label: "Komut" },
  { key: "mission", label: "Görev" },
  { key: "data", label: "Veri" },
];

export function filterEvents(list: GsEvent[], key: "all" | EventCategory): GsEvent[] {
  // "system" (backend opened/closed) is shown together with the link events.
  if (key === "all") return list;
  return list.filter((e) => e.category === key || (key === "link" && e.category === "system"));
}

// Local wall-clock time, e.g. "22:41:07".
export function clockText(iso: string): string {
  return new Date(iso).toLocaleTimeString("tr-TR", { hour12: false });
}

// CSV for the "İndir" button (evidence after a test run). Oldest first, like a logbook.
export function toCsv(list: GsEvent[]): string {
  const quote = (v: string) => `"${v.replace(/"/g, '""')}"`;
  // W14: "source" says where each line's data came from (fake / gazebo / physical /
  // unknown, from the backend); the screen's own link events are "ekran".
  const rows = [...list].reverse().map((e) =>
    [e.time, e.source ?? (e.id.startsWith("ui-") ? "ekran" : ""), e.level, e.category, e.kind, e.mission_id ?? "", e.text]
      .map(quote)
      .join(","),
  );
  return ["time,source,level,category,kind,mission_id,text", ...rows].join("\n") + "\n";
}
