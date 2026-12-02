// "Modüller" and "Ayarlar" pages (W10, TURAN Ground design).
// Both are read-only today. Modules: no recognition protocol or module
// hardware yet, so the page says what will come and shows the hardware
// delivery list. Settings: what this screen is connected to, read from the
// backend; changing it is done in .env files, not here (roles/permissions TBD).
import { useEffect, useState } from "react";
import { getCloud, getGateway, getVideo, type CloudInfo } from "./api";
import { addressText, KIND_TEXT, LOCK_TEXT, type GatewayInfo } from "./gateway";
import { MISSING, RUNTIME_TEXT } from "./operation";
import type { Snapshot } from "./types";
import type { VideoInfo } from "./video";

export function ModulesInfo() {
  return (
    <section className="panel info-page">
      <h2>Modüller</h2>
      <p className="na-banner">{MISSING.module} Bu sayfa şimdilik yalnızca bilgi verir.</p>
      <ul className="todo-list">
        <li><strong>Modül kimliği</strong><span>takılı modülün adı ve sürümü</span><code className="na">TBD</code></li>
        <li><strong>Kilit / sağlık</strong><span>mekanik kilit ve modül sağlık durumu</span><code className="na">TBD</code></li>
        <li><strong>Kalibrasyon</strong><span>son kalibrasyon zamanı</span><code className="na">TBD</code></li>
        <li><strong>Yetenek ve izinler</strong><span>modülün açtığı görevler (ör. zemin taraması)</span><code className="na">TBD</code></li>
      </ul>
      <small className="detail">Kaynak: docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md, "Modül tak/çıkar" satırı.</small>
    </section>
  );
}

function Item({ label, value, na }: { label: string; value: string; na?: boolean }) {
  return (
    <div className="ms-line">
      <span>{label}</span>
      <strong className={na ? "na" : undefined}>{value}</strong>
    </div>
  );
}

export function SettingsInfo({ snapshot, online }: { snapshot: Snapshot | null; online: boolean }) {
  const [video, setVideo] = useState<VideoInfo | null>(null);
  const [cloud, setCloud] = useState<CloudInfo | null>(null);
  const [gateway, setGateway] = useState<GatewayInfo | null>(null);
  useEffect(() => {
    getVideo().then(setVideo).catch(() => setVideo(null));
    getCloud().then(setCloud).catch(() => setCloud(null));
    getGateway().then(setGateway).catch(() => setGateway(null));
  }, [online, snapshot?.broker_connected]);
  const mode = (snapshot?.topics.telemetry_status?.message.data as { runtime_mode?: string } | undefined)?.runtime_mode;

  return (
    <section className="panel info-page">
      <h2>Ayarlar</h2>
      <p className="na-banner">Ayarlar bu ekrandan değiştirilmez. Backend ayarları depo kökündeki .env dosyasında, Gateway adresi ground_station/gateways/&lt;ad&gt;.env dosyasındadır (GS_GATEWAY=&lt;ad&gt;); rol/yetki TBD.</p>
      <div className="settings-grid">
        <div>
          <h3>Bağlantı</h3>
          <Item label="Backend" value={online ? "bağlı (/api ve /ws)" : "ulaşılamıyor"} na={!online} />
          <Item label="Broker" value={!online ? "bilinmiyor" : snapshot?.broker_connected ? "bağlı" : "bağlı değil"} na={!snapshot?.broker_connected} />
          <Item label="Rover" value={snapshot?.rover_id ?? "-"} />
          <Item label="Çalışma modu" value={mode ? RUNTIME_TEXT[mode] ?? mode : "-"} />
          <Item label="Sözleşme" value={snapshot?.contract_version ?? "-"} />
        </div>
        <div>
          <h3>Gateway</h3>
          <Item label="Gateway" value={gateway ? `${gateway.name} (${KIND_TEXT[gateway.kind]})` : "-"} na={!gateway} />
          <Item label="Dosya" value={gateway?.file ?? "-"} />
          <Item label="Broker adresi" value={gateway ? addressText(gateway) : "-"} />
          <Item label="Fiziksel hareket" value={gateway ? LOCK_TEXT[gateway.physical_motion] : "-"} na={gateway?.physical_motion === "blocked"} />
          {gateway?.mismatch && <Item label="Uyarı" value={gateway.mismatch} na />}
        </div>
        <div>
          <h3>Video ve 3B</h3>
          <Item label="Video" value={video?.available ? `${video.transport} · ${video.url}` : video?.reason ?? "-"} na={!video?.available} />
          <Item label="3B bulut" value={cloud?.available ? `${cloud.files.length} dosya` : "yok"} na={!cloud?.available} />
          <Item label="Konum" value="local_map (WGS84 kapalı)" />
          <Item label="Görünüm" value="koyu tema" />
        </div>
      </div>
    </section>
  );
}
