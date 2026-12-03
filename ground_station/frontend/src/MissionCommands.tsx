// Mission commands (W10, TURAN Ground design, next to the map). Replaces the
// command half of the old "Görev" panel. Buttons call api.ts (through App);
// the result shows up through /ws (command_sent, mission_status).
// Tabs: "Bölge Taraması" (map click = polygon corner, survey_area),
// "Noktasal Git" (map click = target, navigate), "Rota Takip Et" (no contract
// command yet, greyed out) and "Eve Dön" (return_home).
// W08: "Sesli İstek" (VoiceRequest.tsx): spoken/typed request -> draft -> approval.
// Lane spacing and speed limit are not in the survey_area command: the rover
// picks them with its own policy, so they show "TBD" instead of an input.
import type { MapMode } from "./MapView";
import { areaText, MISSING } from "./operation";
import { polygonArea, polygonProblem } from "./survey";
import type { Point } from "./types";
import { DRAFT_ERROR_TEXT, type Draft } from "./voice";
import VoiceRequest from "./VoiceRequest";

export type CommandTab = "survey" | "goto" | "home" | "voice";

// Backend error codes in operator words; unknown codes are shown as they are.
const ERROR_TEXT: Record<string, string> = {
  BROKER_DISCONNECTED: "broker bağlı değil. Komut bekletilmez; bağlantı gelince yeniden basın.",
  SCHEMA_INVALID: "komut sözleşmeye uymadı.",
  POLYGON_INVALID: "alan geçersiz (kenarlar kesişiyor ya da alan 1 m²'den küçük). Alanı yeniden çizin.",
  WGS84_DISABLED: "WGS84 hedefi henüz kapalı.",
  GNSS_FIX_LOW: "GNSS fix düşük/bilinmiyor; mutlak (WGS84) hedef gönderilmez.",
  PHYSICAL_MOTION_BLOCKED: "fiziksel roverda hareket kilitli (güvenlik kabulü bekleniyor). Dur her zaman çalışır.",
  "Failed to fetch": "backend'e ulaşılamıyor.", // Chrome
  "Load failed": "backend'e ulaşılamıyor.", // Safari
  ...DRAFT_ERROR_TEXT,
};

export function errorText(code: string): string {
  return ERROR_TEXT[code] ?? code;
}

const TAB_ICON: Record<CommandTab | "route", string> = {
  survey: "M4 6h16v12H4zM4 10h16M4 14h16",
  goto: "M12 21s-6-6-6-11a6 6 0 1 1 12 0c0 5-6 11-6 11z",
  route: "M4 18c4 0 4-12 8-12s4 12 8 12",
  home: "M3 11l9-8 9 8M5 10v10h14V10",
  voice: "M12 3a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM5 11a7 7 0 0 0 14 0M12 18v3",
};

function Field({ label, value, title }: { label: string; value: string; title?: string }) {
  return (
    <div className="mc-field" title={title}>
      <span>{label}</span>
      <code className="na">{value}</code>
    </div>
  );
}

interface Props {
  tab: CommandTab;
  mode: MapMode;
  target: Point | null;
  draft: Point[];
  error: string | null;
  sending: boolean; // a mission command is on its way: start buttons are locked (W09)
  onTab: (tab: CommandTab) => void;
  onNavigate: () => void;
  onSurvey: () => void;
  onUndo: () => void;
  onClear: () => void;
  onReturnHome: () => void;
  voice: {
    draft: Draft | null;
    busy: boolean;
    now: number;
    onCreate: (text: string, source: "voice" | "typed") => void;
    onApprove: () => void;
    onReject: () => void;
  };
}

export default function MissionCommands(props: Props) {
  const { tab, target, draft, error, sending } = props;
  const problem = polygonProblem(draft);

  const tabButton = (key: CommandTab, label: string) => (
    <button key={key} className={tab === key ? "mc-tab on" : "mc-tab"} onClick={() => props.onTab(key)}>
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d={TAB_ICON[key]} /></svg>
      {label}
    </button>
  );

  return (
    <section className="panel mcommands">
      <h2>Görev komutları</h2>
      <div className="mc-tabs">
        {tabButton("survey", "Bölge Taraması")}
        {tabButton("goto", "Noktasal Git")}
        <button className="mc-tab" disabled title={MISSING.route}>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d={TAB_ICON.route} /></svg>
          Rota Takip Et
        </button>
        {tabButton("home", "Eve Dön")}
        {tabButton("voice", "Sesli İstek")}
      </div>

      {tab === "survey" && (
        <div className="mc-body">
          <strong>Bölge taraması</strong>
          <div className="mc-field">
            <span>Seçili alan</span>
            {draft.length === 0 ? (
              <em>haritada köşe ekleyin</em>
            ) : (
              <code className="accent">{draft.length} köşe · {areaText(polygonArea(draft))}</code>
            )}
          </div>
          {draft.length > 0 && problem && <p className="hint">{problem}</p>}
          <Field label="Desen · şerit aralığı · hız" value="TBD (rover)" title={MISSING.lane} />
          <Field label="Veri toplama" value="LiDAR + kamera" title="survey_area komutunda veri seçimi yok; rover kendi sensörlerini kullanır." />
          <div className="mc-tools">
            <button className="ghost" onClick={props.onUndo} disabled={draft.length === 0}>↶ Geri al</button>
            <button className="ghost" onClick={props.onClear} disabled={draft.length === 0}>Temizle</button>
          </div>
          <button className="go wide" onClick={props.onSurvey} disabled={problem !== null || sending}>
            {sending ? "Gönderiliyor…" : "▶ Görevi Oluştur ve Başlat"}
          </button>
        </div>
      )}

      {tab === "goto" && (
        <div className="mc-body">
          <strong>Noktasal git</strong>
          <div className="mc-field">
            <span>Seçili hedef</span>
            {target ? <code className="accent">x {target.x} · y {target.y} m</code> : <em>haritaya tıklayın</em>}
          </div>
          <Field label="Koordinat" value="local_map (m)" title={MISSING.basemap} />
          <button className="go wide" onClick={props.onNavigate} disabled={!target || sending}>
            {sending ? "Gönderiliyor…" : "▶ Hedefe Git"}
          </button>
        </div>
      )}

      {tab === "home" && (
        <div className="mc-body">
          <strong>Eve dön</strong>
          <p className="detail">Rover kayıtlı ev noktasına döner. Varış garantisi değildir; durumu Görev durumu kutusundan izleyin.</p>
          <button className="go wide" onClick={props.onReturnHome} disabled={sending}>
            {sending ? "Gönderiliyor…" : "⌂ Eve Dön"}
          </button>
        </div>
      )}

      {tab === "voice" && <VoiceRequest {...props.voice} />}

      {error && <p className="error">Komut gönderilemedi: {errorText(error)}</p>}
    </section>
  );
}
