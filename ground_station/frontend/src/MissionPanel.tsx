// Commands and mission list. Buttons call api.ts; the result shows up through
// /ws (command_sent, mission_status), not from the button itself.
import type { Mission, Point } from "./types";

const FINISHED = ["completed", "failed", "cancelled"];

interface Props {
  target: Point | null;
  missions: Mission[];
  error: string | null;
  onNavigate: () => void;
  onStop: (missionId: string) => void;
  onReturnHome: () => void;
}

export default function MissionPanel({ target, missions, error, onNavigate, onStop, onReturnHome }: Props) {
  const active = missions.find((m) => m.state !== null && !FINISHED.includes(m.state));

  return (
    <section className="panel">
      <h2>Görev</h2>
      <p>Hedef: {target ? `x=${target.x} m, y=${target.y} m` : "haritaya tıklayın"}</p>
      <div className="buttons">
        <button onClick={onNavigate} disabled={!target}>Hedefe git</button>
        <button onClick={() => active && onStop(active.mission_id)} disabled={!active}>Durdur</button>
        <button onClick={onReturnHome}>Eve dön</button>
      </div>
      {error && <p className="error">Komut gönderilemedi: {error}</p>}
      <h3>Görevler</h3>
      <ul className="missions">
        {missions.length === 0 && <li>Henüz görev yok</li>}
        {missions.map((m) => (
          <li key={m.mission_id} className={m === active ? "active" : undefined}>
            <span>{m.command ?? "?"}</span>
            <span>{m.state ?? "gönderildi"}</span>
            <span>%{(m.progress_percent ?? 0).toFixed(0)}</span>
            <small title={m.mission_id}>{m.error_code ?? m.detail ?? ""}</small>
          </li>
        ))}
      </ul>
    </section>
  );
}
