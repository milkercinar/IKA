// Top bar: which rover, which mode, and whether every link in the chain
// (browser -> backend -> broker) is up. Visible at a glance from a distance.
import type { Snapshot } from "./types";

function Link({ label, up }: { label: string; up: boolean }) {
  return (
    <span className={up ? "link up" : "link down"}>
      <i /> {label}
    </span>
  );
}

interface Props {
  snapshot: Snapshot | null;
  online: boolean;
  now: number;
}

export default function TopBar({ snapshot, online, now }: Props) {
  const status = snapshot?.topics.telemetry_status?.message.data as { runtime_mode?: string } | undefined;
  const clock = new Date(now).toLocaleTimeString("tr-TR", { hour12: false });

  return (
    <header className="topbar">
      <div className="brand">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 2 21 7v10l-9 5-9-5V7z" />
          <path d="M8 15l4-7 4 7-4-2z" />
        </svg>
        <strong>İKA</strong>
        <span>Ground Station</span>
      </div>
      <div className="chips">
        <span className="chip">{snapshot?.rover_id ?? "rover yok"}</span>
        {status?.runtime_mode && <span className="chip mode">{status.runtime_mode}</span>}
      </div>
      <div className="links">
        <Link label="Backend" up={online} />
        <Link label="Broker" up={!!snapshot?.broker_connected} />
        <span className="meta">sözleşme {snapshot?.contract_version ?? "-"}</span>
        <span className="clock">{clock}</span>
      </div>
    </header>
  );
}
