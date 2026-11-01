// Commands and mission list. Buttons call api.ts; the result shows up through
// /ws (command_sent, mission_status), not from the button itself.
import { isMissionActive, type Mission, type Point } from "./types";

// "command_navigate" -> "navigate"; a mission started outside this screen has no command.
function commandLabel(m: Mission): string {
  return m.command ? m.command.replace("command_", "") : "dışarıdan";
}

function Badge({ m }: { m: Mission }) {
  return <span className={`badge ${m.state ?? "sent"}`}>{m.state ?? "gönderildi"}</span>;
}

interface Props {
  target: Point | null;
  missions: Mission[];
  error: string | null;
  onNavigate: () => void;
  onStop: (missionId: string) => void;
  onReturnHome: () => void;
}

export default function MissionPanel({ target, missions, error, onNavigate, onStop, onReturnHome }: Props) {
  const active = missions.find(isMissionActive);
  const history = missions.filter((m) => m !== active);

  return (
    <section className="panel mission">
      <h2>Görev</h2>
      <div className="target-box">
        <span>Seçili hedef</span>
        {target ? <code>x {target.x} · y {target.y} m</code> : <em>haritaya tıklayın</em>}
      </div>
      <div className="buttons">
        <button className="go" onClick={onNavigate} disabled={!target}>▶ Hedefe git</button>
        <button className="stop" onClick={() => active && onStop(active.mission_id)} disabled={!active}>■ Durdur</button>
        <button className="home" onClick={onReturnHome}>⌂ Eve dön</button>
      </div>
      {error && <p className="error">Komut gönderilemedi: {error}</p>}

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
            <small>{m.error_code ?? m.detail ?? ""}</small>
            <Badge m={m} />
          </li>
        ))}
      </ul>
    </section>
  );
}
