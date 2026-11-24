// "Donanım teslim durumu" paneli (W06). Read-only: what physically arrived,
// what is on the way, what has not come, and what is measured. Source is
// config/hardware/bom.yaml (owner Oğuzhan); this screen never edits it.
// The note under the title says the screen data is still simulated.
import { useCallback, useEffect, useState } from "react";
import { getHardware } from "./api";
import { groupClass, hardwareSections, type HardwareStatus } from "./hardware";

export default function HardwarePanel({ simulated }: { simulated: boolean }) {
  const [status, setStatus] = useState<HardwareStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    getHardware()
      .then((s) => {
        setStatus(s);
        setError(null);
      })
      .catch((e) => setError(e instanceof Error ? e.message : String(e)));
  }, []);

  useEffect(refresh, [refresh]);
  const sections = hardwareSections(status);

  return (
    <section className="panel hw-panel">
      <div className="bags-head">
        <h2>Donanım teslim durumu</h2>
        <button className="ghost" onClick={refresh}>Yenile</button>
      </div>
      {simulated && (
        <p className="hw-note">
          Ekrandaki veriler simülasyondan geliyor. Bu liste yalnızca parçaların teslim durumudur.
        </p>
      )}
      {error && <p className="error">Donanım listesi okunamadı: {error}</p>}
      {status && !status.available && <p className="error">{status.source} okunamadı ({status.error}).</p>}
      <div className="hw-counts">
        {sections.map((s) => (
          <span key={s.group} className={s.items.length ? groupClass(s.group) : "badge"}>
            {s.label}: {s.items.length}
          </span>
        ))}
      </div>
      {sections.map((s) => (
        <details key={s.group} className="hw-group" open={s.group === "olculdu" || s.group === "geldi"}>
          <summary>
            {s.label} <span>{s.items.length}</span>
          </summary>
          {s.items.length === 0 ? (
            <p className="empty">Bu grupta parça yok.</p>
          ) : (
            <ul className="hw-list">
              {s.items.map((c) => (
                <li key={c.key} title={`physical_state: ${c.physical_state ?? "-"} · selection_state: ${c.selection_state ?? "-"}`}>
                  <div>
                    <strong>{c.name}</strong>
                    <code>{c.model}</code>
                  </div>
                  <small>{c.physical_text}</small>
                  {c.screen_source && <small className="hw-source">Ekranda: {c.screen_source}</small>}
                </li>
              ))}
            </ul>
          )}
        </details>
      ))}
      {status?.available && (
        <p className="hw-foot">
          Kaynak: <code>{status.source}</code>
          {status.status_date ? ` · ${status.status_date}` : ""} · değiştirmek: Oğuzhan onayı + belge güncellemesi
        </p>
      )}
    </section>
  );
}
