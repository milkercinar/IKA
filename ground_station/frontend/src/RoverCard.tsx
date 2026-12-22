// Rover card (W10, TURAN Ground design, top left). Replaces the old
// "Telemetri" panel: the same contract values, as labelled rows.
// Rows the contract has no field for (RTK quality, temperatures) say "yok"
// and the tooltip says why (operation.ts MISSING). The GNSS row follows the
// low-fix guard in gnss.ts: no WGS84 numbers without RTK fixed.
import type { ReactNode } from "react";
import { faultText } from "./failures";
import { gnssView } from "./gnss";
import { batteryText, MISSING, operatingLabel, operatingTone, speedText } from "./operation";
import type { Source } from "./sources";
import SourceTag from "./SourceTag";
import type { LocalPose, Snapshot, Stored } from "./types";

function Row({ icon, label, children, warn, title }: {
  icon: string; label: string; children: ReactNode; warn?: boolean; title?: string;
}) {
  return (
    <div className={warn ? "rc-row warn" : "rc-row"} title={title}>
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d={icon} /></svg>
      <span>{label}</span>
      <strong>{children}</strong>
    </div>
  );
}

const ICON = {
  speed: "M4 16a8 8 0 1 1 16 0M12 16l4-5",
  battery: "M3 8h16v8H3zM21 11v2M6 11v2M9 11v2",
  rtk: "M12 3v4M12 17v4M3 12h4M17 12h4M12 9a3 3 0 1 0 0 6a3 3 0 1 0 0-6z",
  pin: "M12 21s-6-6-6-11a6 6 0 1 1 12 0c0 5-6 11-6 11zM12 8a2 2 0 1 0 0 4a2 2 0 1 0 0-4z",
  heading: "M12 3l5 16-5-4-5 4z",
  temp: "M10 4a2 2 0 1 1 4 0v10a4 4 0 1 1-4 0z",
  link: "M3 20h2v-4H3zM8 20h2v-8H8zM13 20h2v-12h-2zM18 20h2V4h-2z",
};

interface Props {
  snapshot: Snapshot | null;
  now: number;
  online: boolean;
  missionRunning: boolean;
  source: Source; // W14: FAKE / GAZEBO / FİZİKSEL label
}

export default function RoverCard({ snapshot, now, online, missionRunning, source }: Props) {
  const status = snapshot?.topics.telemetry_status;
  const battery = snapshot?.topics.telemetry_battery;
  const local = snapshot?.pose.local_map as Stored<LocalPose> | null | undefined;
  const s = status?.message.data as { operating_state?: string; health?: string; runtime_mode?: string; fault_codes?: string[] } | undefined;
  const b = battery?.message.data as { percentage: number; voltage_v?: number | null; charging?: boolean } | undefined;
  const p = local?.message.data;
  const rejected = snapshot ? Object.values(snapshot.rejected).reduce((a, n) => a + n, 0) : 0;
  const age = local ? Math.max(0, (now - Date.parse(local.received_at)) / 1000) : null;
  // yaw_rad is counter-clockwise from +x; shown as 0-359 degrees.
  const heading = p ? ((p.pose.yaw_rad * 180) / Math.PI + 360) % 360 : null;
  const gnss = gnssView(snapshot);
  const tone = status?.stale ? "warn" : operatingTone(s?.operating_state, s?.health);
  const low = !!b && b.percentage < 20;

  return (
    <section className="panel rover-card">
      <div className="rc-head">
        <i className={snapshot ? "dot-live on" : "dot-live"} />
        <strong>{snapshot?.rover_id ?? "rover yok"}</strong>
        <SourceTag source={source} />
      </div>
      <svg className="rc-pic" viewBox="0 0 200 80" aria-hidden="true">
        <rect x="40" y="18" width="110" height="26" rx="6" />
        <rect x="120" y="6" width="22" height="14" rx="3" />
        <line x1="131" y1="6" x2="131" y2="0" />
        <rect x="30" y="44" width="140" height="22" rx="11" className="track" />
        {[45, 70, 95, 120, 145].map((x) => <circle key={x} cx={x + 5} cy="55" r="7" />)}
        <rect x="6" y="52" width="26" height="8" rx="2" className="tool" />
      </svg>
      <span className={`rc-state ${tone}`}>{status?.stale ? "Durum eski" : operatingLabel(s?.operating_state, missionRunning)}</span>

      <div className="rc-rows">
        <Row icon={ICON.speed} label="Hız">{speedText(p?.linear_speed_mps)}</Row>
        <Row icon={ICON.battery} label="Batarya" warn={battery?.stale || low}>
          {batteryText(b?.percentage, b?.voltage_v)}{b?.charging ? " · şarjda" : ""}
          <span className="bar"><span style={{ width: `${b?.percentage ?? 0}%` }} /></span>
        </Row>
        <Row icon={ICON.rtk} label="RTK durumu" warn={!gnss.absoluteAllowed} title={`${gnss.note} Harita bağı: ${gnss.georef.text}.`}>
          <span className={gnss.absoluteAllowed ? undefined : "na"}>{gnss.label.replace("RTK: ", "")}</span>
          {gnss.accuracyM !== null && <small>±{gnss.accuracyM.toFixed(2).replace(".", ",")} m</small>}
          {gnss.overlap?.gapM != null && (
            <small className={gnss.overlap.warn ? "gap warn" : "gap"}>harita farkı {gnss.overlap.gapM.toFixed(2).replace(".", ",")} m</small>
          )}
        </Row>
        <Row icon={ICON.pin} label="Konum (local_map)">
          {p ? `x ${p.pose.x_m.toFixed(2)} · y ${p.pose.y_m.toFixed(2)} m` : "-"}
          {gnss.wgs84 && <small>{gnss.wgs84.lat.toFixed(6)}, {gnss.wgs84.lon.toFixed(6)}</small>}
        </Row>
        <Row icon={ICON.heading} label="Yön (heading)">{heading !== null ? `${heading.toFixed(1)}°` : "-"}</Row>
        <Row icon={ICON.temp} label="Sıcaklıklar" title={MISSING.temperature}><span className="na">yok</span></Row>
        <Row icon={ICON.link} label="Bağlantı" warn={!online || (age !== null && age > 3)}>
          {online ? (snapshot?.broker_connected ? "bağlı" : "broker yok") : "backend yok"}
          {age !== null && ` · ${age.toFixed(0)} sn`}
        </Row>
      </div>
      {gnss.warning && <p className="gnss-warning" role="alert">{gnss.warning}</p>}
      <div className="states">
        <span className={s && s.health !== "ok" ? "state warn" : "state ok"}>sağlık: {s?.health ?? "-"}</span>
        <span className={rejected > 0 ? "state warn" : "state"}>reddedilen: {rejected}</span>
        {s?.fault_codes?.map((c) => <span key={c} className="state bad" title={c}>{faultText(c)}</span>)}
      </div>
    </section>
  );
}
