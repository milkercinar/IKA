// Mission status (W10, TURAN Ground design, top right): the active mission's
// progress, and for a survey the requested / scanned / left areas straight
// from mission/survey_status. The design's "Tahmini süre" has no contract
// field, so it says "yok".
// GS-FAILURE-REASONS-001: when the newest mission failed and nothing runs, the
// panel says why in Turkish (failures.ts); the code and the rover's English
// sentence are under "Ayrıntı".
import { failureReason } from "./failures";
import { areaText, missionSummary, MISSING } from "./operation";
import { PHASE_LABELS, type SurveyLayers } from "./survey";
import { NO_ANSWER_HINT, type Mission } from "./types";

function Line({ label, value, cls, title }: { label: string; value: string; cls?: string; title?: string }) {
  return (
    <div className="ms-line" title={title}>
      <span>{label}</span>
      <strong className={cls}>{value}</strong>
    </div>
  );
}

function Failure({ m }: { m: Mission }) {
  const r = failureReason(m.error_code, m.detail);
  const name = m.command ? m.command.replace("command_", "") : "dışarıdan";
  return (
    <div className="ms-fail" role="status">
      <div className="ms-fail-head"><span className="badge failed">başarısız</span><small>son görev ({name})</small></div>
      <strong>{r.label}</strong>
      {r.distanceM !== null && <small>Hedefe {r.distanceM.toFixed(1)} m kala durdu</small>}
      {(r.code || r.detail) && (
        <details>
          <summary>Ayrıntı</summary>
          {r.code && <code>{r.code}</code>}
          {r.detail && <small>{r.detail}</small>}
        </details>
      )}
    </div>
  );
}

interface Props {
  active: Mission | null;
  layers: SurveyLayers;
  lastFailed?: Mission | null; // the newest mission, when it failed and nothing runs now
}

export default function MissionStatus({ active, layers, lastFailed = null }: Props) {
  const s = layers.status;
  // The survey numbers belong to the survey on screen; a newer navigate mission does not hide them.
  const sum = missionSummary(s);
  const percent = active?.progress_percent ?? sum?.percent ?? null;
  const name = active?.command ? active.command.replace("command_", "") : s ? "survey_area" : null;

  return (
    <section className={layers.stale ? "panel mstatus stale" : "panel mstatus"}>
      <div className="ms-head">
        <h2>Görev durumu</h2>
        <code>{percent !== null ? `%${percent.toFixed(0)}` : "-"}</code>
      </div>
      <div className="bar"><div style={{ width: `${percent ?? 0}%` }} /></div>
      <div className="ms-name">
        {name ? <strong>{name}</strong> : <em>Aktif görev yok</em>}
        {active?.state && <span className={`badge ${active.state}`}>{active.state}</span>}
        {active && !active.state && active.no_answer_after_s !== undefined && (
          <span className="badge noanswer" title={NO_ANSWER_HINT}>yanıt yok</span>
        )}
        {!active && s && <span className={`badge ${s.state}`}>{PHASE_LABELS[s.phase] ?? s.phase}</span>}
      </div>
      {!active && lastFailed && <Failure m={lastFailed} />}
      {sum ? (
        <>
          <Line label="Alan" value={areaText(sum.requested)} />
          <Line label="Taranan" value={areaText(sum.scanned)} cls="ok" />
          <Line label="Kalan" value={areaText(sum.left)} />
          {sum.unreachable > 0 && <Line label="Ulaşılamadı" value={areaText(sum.unreachable)} cls="bad" />}
        </>
      ) : (
        <small className="detail">Alan bilgisi tarama görevinde gelir.</small>
      )}
      <Line label="Tahmini süre" value="yok" cls="na" title={MISSING.eta} />
      {active && !active.state && active.no_answer_after_s !== undefined && (
        <small className="detail warn-note">Rover {active.no_answer_after_s} sn'dir yanıt vermedi.</small>
      )}
      {layers.stale && <small className="detail warn-note">Tarama durumu eski veri.</small>}
    </section>
  );
}
