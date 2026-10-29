// Read-only rover status: connections, operating state, battery, pose, and how
// many incoming messages the backend rejected.
import type { LocalPose, Snapshot, Stored } from "./types";

function ageSeconds(entry: { received_at: string } | null | undefined, now: number): string {
  if (!entry) return "veri yok";
  const s = Math.max(0, (now - Date.parse(entry.received_at)) / 1000);
  return `${s.toFixed(0)} sn önce`;
}

function Row({ label, value, warn }: { label: string; value: string; warn?: boolean }) {
  return (
    <div className={warn ? "row warn" : "row"}>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

interface Props {
  snapshot: Snapshot | null;
  online: boolean;
  now: number;
}

export default function StatusPanel({ snapshot, online, now }: Props) {
  const status = snapshot?.topics.telemetry_status;
  const battery = snapshot?.topics.telemetry_battery;
  const local = snapshot?.pose.local_map as Stored<LocalPose> | null | undefined;
  const s = status?.message.data as Record<string, string> | undefined;
  const b = battery?.message.data as { percentage: number } | undefined;
  const p = local?.message.data;
  const rejected = snapshot ? Object.values(snapshot.rejected).reduce((a, n) => a + n, 0) : 0;

  return (
    <section className="panel">
      <h2>Durum</h2>
      <Row label="Backend bağlantısı" value={online ? "bağlı" : "kopuk"} warn={!online} />
      <Row label="Broker" value={snapshot?.broker_connected ? "bağlı" : "kopuk"} warn={!snapshot?.broker_connected} />
      <Row label="Rover" value={snapshot?.rover_id ?? "-"} />
      <Row label="Mod (runtime_mode)" value={s?.runtime_mode ?? "-"} />
      <Row label="Çalışma durumu" value={s?.operating_state ?? "-"} warn={status?.stale} />
      <Row label="Sağlık" value={s?.health ?? "-"} warn={s !== undefined && s.health !== "ok"} />
      <Row label="Batarya" value={b ? `%${b.percentage.toFixed(0)}` : "-"} warn={battery?.stale} />
      <Row label="Konum (x, y)" value={p ? `${p.pose.x_m.toFixed(2)}, ${p.pose.y_m.toFixed(2)} m` : "-"} />
      <Row label="Hız" value={p ? `${p.linear_speed_mps.toFixed(2)} m/s` : "-"} />
      <Row label="Son konum" value={ageSeconds(local, now)} />
      <Row label="Reddedilen mesaj" value={String(rejected)} warn={rejected > 0} />
    </section>
  );
}
