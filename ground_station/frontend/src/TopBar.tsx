// Top bar (W10, TURAN Ground design): name, the six section tabs, and the
// connection state of every link in the chain (browser -> backend -> broker),
// with the clock and date. Readable at a glance from a distance.
// W14: a source chip (FAKE / GAZEBO / FİZİKSEL) next to the Gateway tag, so every
// screenshot and recording says where the data comes from.
// 2026-12-27 (owner request, theme.ts): the TURAN logo (wolf mark + word) replaces the
// drawn icon and the "TURAN" text; a dark / light theme switch next to the clock.
import { useState } from "react";
import { addressText, gatewayLabel, type GatewayInfo } from "./gateway";
import { clockParts, TABS, type TabKey } from "./operation";
import type { Source } from "./sources";
import SourceTag from "./SourceTag";
import { applyTheme, brandLogos, otherTheme, readTheme, THEME_TEXT, type Theme } from "./theme";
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
  const [theme, setTheme] = useState<Theme>(readTheme);
  const logo = brandLogos(theme);
  const flip = () => {
    const next = otherTheme(theme);
    applyTheme(next);
    setTheme(next);
  };

  return (
    <header className="topbar">
      <div className="brand">
        <img className="brand-mark" src={logo.mark} alt="TURAN" />
        <img className="brand-word" src={logo.word} alt="" aria-hidden="true" />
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
        <button
          className="theme-btn"
          onClick={flip}
          title={`${THEME_TEXT[theme]} açık; ${THEME_TEXT[otherTheme(theme)].toLowerCase()}ya geç`}
          aria-label={`${THEME_TEXT[otherTheme(theme)]}ya geç`}
        >
          {theme === "dark" ? (
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8zM12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" /></svg>
          ) : (
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" /></svg>
          )}
        </button>
        <span className="clock">
          <strong>{time}</strong>
          <small>{date}</small>
        </span>
      </div>
    </header>
  );
}
