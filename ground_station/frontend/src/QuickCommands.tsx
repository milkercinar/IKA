// Quick commands (W10, TURAN Ground design, bottom left) and the module card.
// Only the commands the contract has are live: start (navigate or survey),
// stop, return home, go to point. Pause and manual control stay greyed out
// with the reason in the tooltip (operation.ts MISSING).
// The red strip is NOT a button: the on-screen Stop is a software command,
// the physical E-stop is on the rover (TURAN_GROUND_REQUIREMENTS.md).
import { MISSING } from "./operation";

const ICON = {
  play: "M7 4l13 8-13 8z",
  pause: "M7 4h4v16H7zM14 4h4v16h-4z",
  stop: "M5 5h14v14H5z",
  home: "M3 11l9-8 9 8M5 10v10h14V10",
  target: "M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18zM12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8z",
  manual: "M12 2v6M12 16v6M2 12h6M16 12h6M12 9a3 3 0 1 0 0 6a3 3 0 1 0 0-6z",
};

function Cmd({ icon, label, cls, onClick, disabled, title }: {
  icon: string; label: string; cls?: string; onClick?: () => void; disabled?: boolean; title?: string;
}) {
  return (
    <button className={`qc ${cls ?? ""}`} onClick={onClick} disabled={disabled} title={title}>
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d={ICON[icon as keyof typeof ICON]} /></svg>
      {label}
    </button>
  );
}

interface Props {
  startLabel: string; // what "Görevi Başlat" will send, e.g. "alan taraması"
  canStart: boolean;
  canGo: boolean;
  activeId: string | null;
  sending: boolean; // W09: a mission command is on its way (Stop is never locked)
  onStart: () => void;
  onGo: () => void;
  onStop: (missionId: string) => void;
  onReturnHome: () => void;
}

export default function QuickCommands(props: Props) {
  const { activeId } = props;
  return (
    <section className="panel quick">
      <h2>Hızlı komutlar</h2>
      <div className="qc-grid">
        <Cmd icon="play" label="Görevi Başlat" cls="start" onClick={props.onStart} disabled={!props.canStart}
          title={props.canStart ? `Gönderilecek: ${props.startLabel}` : "Önce haritada hedef seçin veya alan çizin"} />
        <Cmd icon="pause" label="Duraklat" disabled title={MISSING.pause} />
        <Cmd icon="stop" label="Durdur" cls="halt" onClick={() => activeId && props.onStop(activeId)} disabled={!activeId}
          title="Aktif görevi durdurur (command/stop). Yazılımsal komuttur." />
        <Cmd icon="home" label="Eve Dön" onClick={props.onReturnHome} disabled={props.sending} />
        <Cmd icon="target" label="Noktaya Git" onClick={props.onGo} disabled={!props.canGo}
          title={props.canGo ? "Seçili hedefe navigate gönderir" : "Önce haritada hedef seçin"} />
        <Cmd icon="manual" label="Manuel Kontrol" disabled title={MISSING.manual} />
      </div>
      <div className="estop-note" role="note">
        <strong>ACİL DURDUR = rover üstündeki fiziksel E-stop</strong>
        <small>Ekrandaki "Durdur" yazılımsal bir komuttur, fiziksel E-stop'un yerini tutmaz.</small>
      </div>
    </section>
  );
}

export function ModuleCard() {
  return (
    <section className="panel module-card">
      <h2>Görev modülü</h2>
      <div className="mod-row" title={MISSING.module}>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l9 5-9 5-9-5zM3 13l9 5 9-5" /></svg>
        <div>
          <strong>Takılı modül yok</strong>
          <small className="na">tanıma protokolü TBD</small>
        </div>
      </div>
    </section>
  );
}
