// Survey result as the rover reports it (mission/survey_status + ground_anomalies).
// Areas are shown as one stacked bar of the requested area. "No indication"
// is never called "safe"; uncertain points are listed separately.
// W07: below the counters, one row per suspicious point (also the ones the
// rover dropped from its list). A click on a row highlights it on the map.
import { hazardLevel, LEVEL_LABELS, sortForList, type TrackedHazard } from "./hazards";
import { PHASE_LABELS, type SurveyLayers } from "./survey";

const AREA_PARTS = [
  { key: "valid_scanned", label: "taranmış, işaret yok", cls: "a-scanned" },
  { key: "degraded", label: "zayıf tarama", cls: "a-degraded" },
  { key: "unknown", label: "taranmadı", cls: "a-unknown" },
  { key: "unreachable", label: "ulaşılamadı", cls: "a-unreachable" },
] as const;

interface Props {
  layers: SurveyLayers;
  hazards: TrackedHazard[];
  selected: string | null;
  onSelect: (anomalyId: string | null) => void;
}

function clock(ms: number): string {
  return new Date(ms).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

export default function SurveyPanel({ layers, hazards, selected, onSelect }: Props) {
  const s = layers.status;
  if (!s) return null;
  const total = s.areas_m2.requested || 1;
  const sure = hazards.filter((h) => hazardLevel(h) === "suspected");
  const unsure = hazards.filter((h) => hazardLevel(h) === "uncertain");
  const dropped = hazards.filter((h) => hazardLevel(h) === "dropped");

  return (
    <section className={layers.stale ? "panel survey-panel stale" : "panel survey-panel"}>
      <h2>Alan tarama {layers.stale && <span className="stale-tag">eski veri</span>}</h2>
      <div className="active-head">
        <strong>{PHASE_LABELS[s.phase] ?? s.phase}</strong>
        <span className={`badge ${s.state}`}>{s.state}</span>
        <code>%{s.progress_percent.toFixed(0)}</code>
      </div>
      <div className="areas">
        {AREA_PARTS.map((part) => (
          <div key={part.key} className={part.cls} style={{ width: `${(100 * s.areas_m2[part.key]) / total}%` }} />
        ))}
      </div>
      <ul className="area-legend">
        {AREA_PARTS.map((part) => (
          <li key={part.key}><i className={part.cls} />{part.label}<code>{s.areas_m2[part.key].toFixed(0)} m²</code></li>
        ))}
        <li className="total">istenen<code>{s.areas_m2.requested.toFixed(0)} m²</code></li>
      </ul>
      <div className="states">
        <span className={s.suspected_hazard_count ? "state bad" : "state"} title="Rover'ın kendi saydığı şüpheli bölge sayısı">
          şüpheli bölge: {s.suspected_hazard_count}
        </span>
        <span className={sure.length ? "state bad" : "state"} title="Haritaya gelen nokta: en az 3 gözlem ve %70 güven">kesin nokta: {sure.length}</span>
        <span className={unsure.length ? "state warn" : "state"}>belirsiz nokta: {unsure.length}</span>
        {dropped.length > 0 && (
          <span className="state" title="Rover yeni listesinde göndermedi; ekran kaydı silmez">listeden çıkan: {dropped.length}</span>
        )}
        {layers.routeRevision !== null && <span className="state">rota rev. {layers.routeRevision}</span>}
      </div>
      {s.suspected_hazard_count > 0 && hazards.length === 0 && (
        <small className="detail warn-note">
          Rover şüpheli bölge bildirdi ama konum listesi (nokta) gelmedi; haritada işaret yok, bölge yine de aday sayılır.
        </small>
      )}
      {hazards.length > 0 && (
        <ul className="hz-list">
          {sortForList(hazards).map((h) => {
            const a = h.anomaly;
            const level = hazardLevel(h);
            const on = a.anomaly_id === selected;
            return (
              <li key={a.anomaly_id} className={`${level}${on ? " on" : ""}`}>
                <button onClick={() => onSelect(on ? null : a.anomaly_id)} title="Haritada göster / gizle">
                  <i className={`hz-dot ${level}`} />
                  <span className="hz-id">{a.anomaly_id}</span>
                  <small>{LEVEL_LABELS[level]}</small>
                  <code>%{(a.confidence * 100).toFixed(0)}</code>
                  <code>{a.observation_count} okuma</code>
                  <code>±{a.position_uncertainty_m.toFixed(1)} m</code>
                  <small className="hz-time">
                    {h.listed ? `son ${clock(h.lastSeenMs)}` : `en son ${clock(h.lastSeenMs)}`}
                    {h.revisions > 0 && ` · ${h.revisions} güncelleme`}
                  </small>
                </button>
              </li>
            );
          })}
        </ul>
      )}
      <small className="detail">Noktalar aday şüpheli bölgedir, doğrulanmış mayın değildir.</small>
      <small className="detail">{s.completion_code ? `${s.completion_code} · ` : ""}{s.detail}</small>
    </section>
  );
}
