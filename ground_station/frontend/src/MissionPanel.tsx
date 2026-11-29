// Commands and mission list. Buttons call api.ts; the result shows up through
// /ws (command_sent, mission_status), not from the button itself.
// Two map modes: "Hedef" (click = target for navigate) and "Alan" (click = polygon corner for survey).
import type { MapMode } from "./MapView";
import { polygonArea, polygonProblem } from "./survey";
import { isMissionActive, type Mission, type Point } from "./types";

// "command_navigate" -> "navigate"; a mission started outside this screen has no command.
function commandLabel(m: Mission): string {
  return m.command ? m.command.replace("command_", "") : "dışarıdan";
}

// Backend error codes in operator words; unknown codes are shown as they are.
const ERROR_TEXT: Record<string, string> = {
  BROKER_DISCONNECTED: "broker bağlı değil. Komut bekletilmez; bağlantı gelince yeniden basın.",
  SCHEMA_INVALID: "komut sözleşmeye uymadı.",
  WGS84_DISABLED: "WGS84 hedefi henüz kapalı.",
  GNSS_FIX_LOW: "GNSS fix düşük/bilinmiyor; mutlak (WGS84) hedef gönderilmez.",
  "Failed to fetch": "backend'e ulaşılamıyor.", // Chrome
  "Load failed": "backend'e ulaşılamıyor.", // Safari
};

function Badge({ m }: { m: Mission }) {
  if (m.superseded_by) return <span className="badge unknown" title={`son durum: ${m.state ?? "-"}`}>sonuç gelmedi</span>;
  return <span className={`badge ${m.state ?? "sent"}`}>{m.state ?? "gönderildi"}</span>;
}

interface Props {
  mode: MapMode;
  target: Point | null;
  draft: Point[];
  missions: Mission[];
  error: string | null;
  onMode: (mode: MapMode) => void;
  onNavigate: () => void;
  onSurvey: () => void;
  onUndo: () => void;
  onClear: () => void;
  onStop: (missionId: string) => void;
  onReturnHome: () => void;
}

export default function MissionPanel(props: Props) {
  const { mode, target, draft, missions, error } = props;
  const active = missions.find(isMissionActive);
  const history = missions.filter((m) => m !== active);
  const problem = polygonProblem(draft);

  return (
    <section className="panel mission">
      <h2>Görev</h2>
      <div className="tabs">
        <button className={mode === "target" ? "tab on" : "tab"} onClick={() => props.onMode("target")}>◎ Hedef</button>
        <button className={mode === "area" ? "tab on" : "tab"} onClick={() => props.onMode("area")}>⬠ Alan tarama</button>
      </div>

      {mode === "target" ? (
        <>
          <div className="target-box">
            <span>Seçili hedef</span>
            {target ? <code>x {target.x} · y {target.y} m</code> : <em>haritaya tıklayın</em>}
          </div>
          <div className="buttons">
            <button className="go" onClick={props.onNavigate} disabled={!target}>▶ Hedefe git</button>
            <button className="stop" onClick={() => active && props.onStop(active.mission_id)} disabled={!active}>■ Durdur</button>
            <button className="home" onClick={props.onReturnHome}>⌂ Eve dön</button>
          </div>
        </>
      ) : (
        <>
          <div className="target-box">
            <span>Alan</span>
            {draft.length === 0 ? (
              <em>haritaya tıklayıp köşe ekleyin</em>
            ) : (
              <code>{draft.length} köşe · {polygonArea(draft).toFixed(1)} m²</code>
            )}
          </div>
          {draft.length > 0 && problem && <p className="hint">{problem}</p>}
          <div className="buttons wide-first">
            <button className="go" onClick={props.onSurvey} disabled={problem !== null}>▶ Taramayı başlat</button>
            <button className="home" onClick={props.onUndo} disabled={draft.length === 0}>↶ Geri al</button>
            <button className="stop" onClick={() => active && props.onStop(active.mission_id)} disabled={!active}>■ Durdur</button>
          </div>
          <button className="link-btn" onClick={props.onClear} disabled={draft.length === 0}>Çizimi temizle</button>
        </>
      )}
      {error && <p className="error">Komut gönderilemedi: {ERROR_TEXT[error] ?? error}</p>}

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
            <small>{m.superseded_by ? `yerine ${m.superseded_by.slice(0, 8)} başladı` : (m.error_code ?? m.detail ?? "")}</small>
            <Badge m={m} />
          </li>
        ))}
      </ul>
    </section>
  );
}
