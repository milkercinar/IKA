// Top bar (W10, TURAN Ground design): name, the six section tabs, and the
// connection state of every link in the chain (browser -> backend -> broker),
// with the clock and date. Readable at a glance from a distance.
// W14: a source chip (FAKE / GAZEBO / FİZİKSEL) next to the Gateway tag, so every
// screenshot and recording says where the data comes from.
import { addressText, gatewayLabel, type GatewayInfo } from "./gateway";
import { clockParts, TABS, type TabKey } from "./operation";
import type { Source } from "./sources";
import SourceTag from "./SourceTag";
import type { Snapshot } from "./types";

// "unknown": the screen cannot know (e.g. the broker while the backend is unreachable).
function Link({ label, state }: { label: string; state: "up" | "down" | "unknown" }) {
  return (
    <span className={`link ${state}`} title={state === "unknown" ? "backend'e ulaşılamadığı için bilinmiyor" : undefined}>
      <i /> {label}{state === "unknown" && " ?"}
    </span>
  );
}

// Simple line icons for the tabs, drawn in a 24x24 box.
const ICONS: Record<TabKey, string> = {
  ops: "M4 5h16v11H4zM9 20h6M12 16v4",
  plan: "M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14",
  map3d: "M12 3l8 4.5v9L12 21l-8-4.5v-9zM12 12l8-4.5M12 12v9M12 12L4 7.5",
  modules: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z",
  data: "M4 20V10M10 20V4M16 20v-8M22 20H2",
  settings: "M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8zM12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2",
};

interface Props {
  snapshot: Snapshot | null;
  online: boolean;
  now: number;
  tab: TabKey;
  onTab: (tab: TabKey) => void;
  gateway: GatewayInfo | null; // W10, asked by App (useGateway)
  source: Source;
}

export default function TopBar({ snapshot, online, now, tab, onTab, gateway, source }: Props) {
  const { time, date } = clockParts(now);
  const broker = !online ? "unknown" : snapshot?.broker_connected ? "up" : "down";
  const allUp = online && broker === "up";

  return (
    <header className="topbar">
      <div className="brand">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 2 21 7v10l-9 5-9-5V7z" />
          <path d="M8 15l4-7 4 7-4-2z" />
        </svg>
        <strong>TURAN</strong>
        <span>Ground</span>
      </div>
      <nav className="nav-tabs" aria-label="bölümler">
        {TABS.map((t) => (
          <button key={t.key} className={t.key === tab ? "nav-tab on" : "nav-tab"} onClick={() => onTab(t.key)}>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d={ICONS[t.key]} /></svg>
            {t.label}
          </button>
        ))}
      </nav>
      <div className="links">
        <span className={allUp ? "conn up" : "conn down"} title={`sözleşme ${snapshot?.contract_version ?? "-"}`}>
          <Link label="Backend" state={online ? "up" : "down"} />
          {/* The broker flag comes from the backend; with the backend gone it is only an old value. */}
          <Link label="Broker" state={broker} />
        </span>
        <SourceTag source={source} prefix="KAYNAK:" />
        {online && (
          <span
            className={gateway?.physical_motion === "blocked" ? "gw-tag locked" : gateway?.physical ? "gw-tag phys" : "gw-tag"}
            title={gateway
              ? `Bağlı Rover Gateway: ${addressText(gateway)} · ${gateway.file}${gateway.mismatch ? ` · ${gateway.mismatch}` : ""}`
              : "Backend hangi Gateway'e bağlı olduğunu henüz söylemedi (GET /api/gateway). Birkaç saniyede bir yeniden soruluyor."}
          >
            {gatewayLabel(gateway)}
          </span>
        )}
        <span className="clock">
          <strong>{time}</strong>
          <small>{date}</small>
        </span>
      </div>
    </header>
  );
}
