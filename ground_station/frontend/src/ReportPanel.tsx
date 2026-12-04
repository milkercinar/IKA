// "Görev raporu" panel (GS-REPORT-EXPORT-001) in "Veri & Raporlar": pick a mission,
// download its report as CSV (Excel) or PDF. The backend writes both files
// (backend/src/gs_backend/report.py), so they always say the same thing.
import { useState } from "react";
import { defaultMission, missionLabel, reportUrl } from "./reports";
import type { Mission } from "./types";

export default function ReportPanel({ missions }: { missions: Mission[] }) {
  const [picked, setPicked] = useState<string | null>(null);
  // A picked mission that is no longer listed (backend restarted) falls back to the default.
  const chosen = missions.some((m) => m.mission_id === picked) ? picked : defaultMission(missions);

  return (
    <section className="panel report-panel">
      <h2>Görev raporu</h2>
      {chosen === null ? (
        <p className="empty">Bu backend çalışmasında henüz görev yok.</p>
      ) : (
        <>
          <select value={chosen} onChange={(e) => setPicked(e.target.value)} aria-label="Rapor için görev">
            {missions.map((m) => (
              <option key={m.mission_id} value={m.mission_id}>{missionLabel(m)}</option>
            ))}
          </select>
          <div className="report-files">
            <a href={reportUrl(chosen, "pdf")} download>PDF indir</a>
            <a href={reportUrl(chosen, "csv")} download>CSV indir</a>
          </div>
          <p className="hint">
            Künye (mod, saat, harita çerçevesi, sürüm), görev özeti, tarama sonucu, şüpheli noktalar ve olaylar.
            Rover kanıtı arazi temizleme sertifikası değildir.
          </p>
        </>
      )}
    </section>
  );
}
