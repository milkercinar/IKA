// Mission list (W10): the active mission and the history, as the old "Görev"
// panel showed them. Lives in "Görev Planlama" and "Veri & Raporlar".
import { failureLine, failureReason, failureTitle } from "./failures";
import { isMissionActive, NO_ANSWER_HINT, ORPHANED_HINT, type Mission } from "./types";

// "command_navigate" -> "navigate"; a mission started outside this screen has no command.
function commandLabel(m: Mission): string {
  return m.command ? m.command.replace("command_", "") : "dışarıdan";
}

function Badge({ m }: { m: Mission }) {
  if (m.orphaned_after_s !== undefined) return <span className="badge unknown" title={ORPHANED_HINT}>sonuç gelmedi</span>;
  if (m.superseded_by) return <span className="badge unknown" title={`son durum: ${m.state ?? "-"}`}>sonuç gelmedi</span>;
  if (m.no_answer_after_s !== undefined && m.state === null) {
    return <span className="badge noanswer" title={NO_ANSWER_HINT}>yanıt yok</span>;
  }
  return <span className={`badge ${m.state ?? "sent"}`}>{m.state ?? "gönderildi"}</span>;
}

// A failed or cancelled mission's code in Turkish; the code and English detail on hover.
function reasonText(m: Mission): string {
  if (m.superseded_by) return `yerine ${m.superseded_by.slice(0, 8)} başladı`;
  if (m.error_code) return failureLine(failureReason(m.error_code, m.detail));
  return m.detail ?? "";
}

function reasonTitle(m: Mission): string | undefined {
  return m.error_code ? failureTitle(failureReason(m.error_code, m.detail)) : undefined;
}

export default function MissionList({ missions }: { missions: Mission[] }) {
  const active = missions.find(isMissionActive);
  const history = missions.filter((m) => m !== active);

  return (
    <section className="panel mission">
      <h2>Görevler</h2>
      {active && (
        <div className="active">
          <div className="active-head">
            <strong>{commandLabel(active)}</strong>
            <Badge m={active} />
            <code>%{(active.progress_percent ?? 0).toFixed(0)}</code>
          </div>
          <div className="bar"><div style={{ width: `${active.progress_percent ?? 0}%` }} /></div>
          <small>{active.detail ?? ""}</small>
        </div>
      )}
      <h3>Geçmiş</h3>
      <ul className="missions">
        {history.length === 0 && <li className="empty">Henüz görev yok</li>}
        {history.map((m) => (
          <li key={m.mission_id} title={m.mission_id}>
            <span>{commandLabel(m)}</span>
            <small title={reasonTitle(m)}>{reasonText(m)}</small>
            <Badge m={m} />
          </li>
        ))}
      </ul>
    </section>
  );
}
