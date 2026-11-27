// Read-only rover telemetry as large tiles (battery, speed, heading, pose age)
// plus small state chips. Amber means stale or not ok.
// The GNSS row follows the low-fix guard in gnss.ts (no WGS84 numbers without RTK fixed).
import type { ReactNode } from "react";
import { gnssView } from "./gnss";
import type { LocalPose, Snapshot, Stored } from "./types";

function Tile({ label, value, unit, warn, children }: {
  label: string; value: string; unit?: string; warn?: boolean; children?: ReactNode;
}) {
  return (
    <div className={warn ? "tile warn" : "tile"}>
      <span>{label}</span>
      <strong>{value}<small>{unit}</small></strong>
      {children}
    </div>
  );
}

interface Props {
  snapshot: Snapshot | null;
  now: number;
}

export default function StatusPanel({ snapshot, now }: Props) {
  const status = snapshot?.topics.telemetry_status;
  const battery = snapshot?.topics.telemetry_battery;
  const local = snapshot?.pose.local_map as Stored<LocalPose> | null | undefined;
  const s = status?.message.data as Record<string, string> | undefined;
  const b = battery?.message.data as { percentage: number } | undefined;
  const p = local?.message.data;
  const rejected = snapshot ? Object.values(snapshot.rejected).reduce((a, n) => a + n, 0) : 0;
  const age = local ? Math.max(0, (now - Date.parse(local.received_at)) / 1000) : null;
  // yaw_rad is counter-clockwise from +x; shown as 0-359 degrees.
  const heading = p ? ((p.pose.yaw_rad * 180) / Math.PI + 360) % 360 : null;
  const gnss = gnssView(snapshot);

  return (
    <section className="panel">
      <h2>Telemetri</h2>
      <div className="tiles">
        <Tile label="Batarya" value={b ? b.percentage.toFixed(0) : "-"} unit="%" warn={battery?.stale || (b && b.percentage < 20)}>
          <div className="bar"><div style={{ width: `${b?.percentage ?? 0}%` }} /></div>
        </Tile>
        <Tile label="Hız" value={p ? p.linear_speed_mps.toFixed(2) : "-"} unit="m/s" />
        <Tile label="Yön" value={heading !== null ? heading.toFixed(0) : "-"} unit="°" />
        <Tile label="Son konum" value={age !== null ? age.toFixed(0) : "-"} unit="sn önce" warn={age !== null && age > 3} />
      </div>
      <div className="pose">
        <span>Konum</span>
        <code>x {p ? p.pose.x_m.toFixed(2) : "-"}</code>
        <code>y {p ? p.pose.y_m.toFixed(2) : "-"}</code>
        <span>m</span>
      </div>
      <div className="fix" title={gnss.note}>
        <span>Konum kaynağı</span>
        <span className={gnss.localMap ? "state ok" : "state"}>local_map</span>
        <span className={gnss.absoluteAllowed ? "state ok" : "state warn"}>{gnss.label}</span>
        <span className={gnss.wgs84Received && !gnss.absoluteAllowed ? "state warn" : "state"}>
          {gnss.wgs84
            ? `WGS84 ${gnss.wgs84.lat.toFixed(6)}, ${gnss.wgs84.lon.toFixed(6)}`
            : gnss.wgs84Received
              ? "WGS84 gizlendi"
              : "WGS84 yok"}
        </span>
      </div>
      {gnss.warning && <p className="gnss-warning" role="alert">{gnss.warning}</p>}
      <div className="states">
        <span className={status?.stale ? "state warn" : "state"}>{s?.operating_state ?? "durum yok"}</span>
        <span className={s && s.health !== "ok" ? "state warn" : "state ok"}>sağlık: {s?.health ?? "-"}</span>
        <span className={rejected > 0 ? "state warn" : "state"}>reddedilen: {rejected}</span>
      </div>
    </section>
  );
}
