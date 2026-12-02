// Event log panel: what happened and when, newest on top.
// Backend events (broker, commands, missions, rover data) and the screen's own
// link events are merged by time. A filter row narrows the list; "İndir" saves
// the list as CSV (evidence after a test run).
import { useState } from "react";
import { clockText, filterEvents, FILTERS, toCsv } from "./events";
import type { EventCategory, GsEvent } from "./types";

const LEVEL_WORD = { info: "bilgi", warn: "uyarı", error: "hata" };

function download(list: GsEvent[]) {
  const blob = new Blob([toCsv(list)], { type: "text/csv;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `olay_kaydi_${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.csv`;
  a.click();
  URL.revokeObjectURL(a.href);
}

// compact (W10, Operasyon page): "Uyarılar ve olaylar", no filter row, a
// "Tümü" link that opens the full log in "Veri & Raporlar".
export default function EventPanel({ events, compact = false, onAll }: {
  events: GsEvent[];
  compact?: boolean;
  onAll?: () => void;
}) {
  const [filter, setFilter] = useState<"all" | EventCategory>("all");
  const shown = filterEvents(events, compact ? "all" : filter);
  const problems = events.filter((e) => e.level !== "info").length;

  return (
    <section className={compact ? "panel events compact" : "panel events"}>
      {compact ? (
        <div className="events-head">
          <h2>Uyarılar ve olaylar {problems > 0 && <span>{problems} uyarı/hata</span>}</h2>
          {onAll && <button className="link-btn" onClick={onAll}>Tümü</button>}
        </div>
      ) : (
      <div className="events-head">
        <h2>
          Olay kaydı <span>{events.length} olay{problems > 0 && ` · ${problems} uyarı/hata`}</span>
        </h2>
        <div className="events-tools">
          {FILTERS.map((f) => (
            <button key={f.key} className={f.key === filter ? "tab on" : "tab"} onClick={() => setFilter(f.key)}>
              {f.label}
            </button>
          ))}
          <button className="tab" onClick={() => download(events)} disabled={events.length === 0}>İndir</button>
        </div>
      </div>
      )}
      {shown.length === 0 ? (
        <p className="empty">Henüz olay yok</p>
      ) : (
        <ol className="event-list">
          {shown.map((e) => (
            <li key={e.id} className={`ev ${e.level}`}>
              <time dateTime={e.time}>{clockText(e.time)}</time>
              <i title={LEVEL_WORD[e.level]} />
              <span title={e.text}>{e.text}</span>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
