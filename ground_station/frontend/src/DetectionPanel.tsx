// What the front camera's AI model sees right now (perception/detections).
// Top: a small 16:9 frame with the boxes where they are in the camera image.
// Below: one row per object. Faded rows are "doğrulanıyor" (seen in fewer
// than 2 of the last 3 messages), see detections.ts.
// The data is simulated until the physical rover exists: the "simulated"
// badge is shown unless the rover reports runtime_mode "real".
import { CONFIRM_FRAMES, CONFIRM_MIN, detectionView } from "./detections";
import type { DetectionFrame } from "./types";

interface Props {
  frames: DetectionFrame[];
  now: number;
  simulated: boolean;
}

const EMPTY_TEXT = {
  none: "Henüz tespit mesajı gelmedi",
  stale: "Tespit yayını yok",
  empty: "Şu an tespit yok",
} as const;

export default function DetectionPanel({ frames, now, simulated }: Props) {
  const view = detectionView(frames, now);
  const image = view.data?.image ?? { width_px: 1280, height_px: 720 };
  const confirmed = view.items.filter((i) => i.confirmed).length;

  return (
    <section className={view.state === "stale" ? "panel det-panel stale" : "panel det-panel"}>
      <h2>
        Kamera tespitleri
        {simulated && <span className="sim-tag">simulated</span>}
        {view.state === "stale" && <span className="stale-tag">{view.ageS?.toFixed(0)} sn önce</span>}
      </h2>

      <svg className="cam" viewBox={`0 0 ${image.width_px} ${image.height_px}`} aria-label="ön kamera görüntüsündeki kutular">
        {view.items.map((item, i) => {
          const b = item.bbox;
          return (
            <g key={i} className={`box ${item.kind}${item.confirmed ? "" : " pending"}`}>
              <rect x={b.center_x - b.width / 2} y={b.center_y - b.height / 2} width={b.width} height={b.height} />
              <text x={b.center_x - b.width / 2} y={b.center_y - b.height / 2 - 10}>{item.label}</text>
            </g>
          );
        })}
        {view.state !== "objects" && (
          <text className="cam-empty" x={image.width_px / 2} y={image.height_px / 2}>{EMPTY_TEXT[view.state]}</text>
        )}
      </svg>

      {view.state === "objects" && (
        <ul className="det-list">
          {view.items.map((item, i) => (
            <li key={i} className={item.confirmed ? "" : "pending"}>
              <i className={`dot ${item.kind}`} />
              <span>{item.label}</span>
              <small>{item.confirmed ? "doğrulandı" : "doğrulanıyor"}</small>
              <code>%{(item.confidence * 100).toFixed(0)}</code>
            </li>
          ))}
        </ul>
      )}

      <div className="states">
        <span className={confirmed ? "state ok" : "state"}>doğrulanan: {confirmed}</span>
        <span className="state" title={`Bir nesne son ${CONFIRM_FRAMES} mesajın en az ${CONFIRM_MIN} tanesinde görülünce doğrulanır`}>
          kural: {CONFIRM_MIN}/{CONFIRM_FRAMES} kare
        </span>
      </div>
      {view.data && <small className="detail">model {view.data.source.model_version} · veri {view.data.source.dataset_version}</small>}
    </section>
  );
}
