// The front camera: live video (W08) with what the AI model sees drawn on top
// (perception/detections).
// Top: a 16:9 frame. Behind: the live video from MediaMTX (useVideo.ts), when
// VIDEO_TRANSPORT=webrtc. In front: the boxes where they are in the camera image.
// Below: one row per object. Faded rows are "doğrulanıyor" (seen in fewer
// than 2 of the last 3 messages), see detections.ts.
// The boxes come from the newest detections message, not from the video frame
// itself, so they can lag the picture a little; the panel says so.
// W14: two source labels: the detections' (the rover's runtime_mode) and the
// camera picture's (the Gateway's video), e.g. "KAMERA FAKE" + "TESPİT FAKE".
// "Büyüt" makes the panel large over the page; the same connection keeps playing.
// W10 (TURAN Ground design): a camera list on the right. Only the front camera
// exists in the contract; panorama and the other cameras say "yok".
// The frame always has the picture's own shape (16:9 for 1280x720), so the video
// fills it with no black bars and nothing is cut off; the boxes stay on their
// objects. The free space next to the frame shows the object list.
import { useState } from "react";
import { MISSING } from "./operation";
import { CONFIRM_FRAMES, CONFIRM_MIN, detectionView, itemLabel } from "./detections";
import type { Source } from "./sources";
import SourceTag from "./SourceTag";
import type { DetectionFrame } from "./types";
import type { LiveVideo } from "./useVideo";
import { offText, PHASE_TEXT } from "./video";

interface Props {
  frames: DetectionFrame[];
  now: number;
  source: Source; // detections
  camera: Source; // the video picture
  video: LiveVideo;
}

const EMPTY_TEXT = {
  none: "Henüz tespit mesajı gelmedi",
  stale: "Tespit yayını yok",
  empty: "Şu an tespit yok",
} as const;

export default function DetectionPanel({ frames, now, source, camera, video }: Props) {
  const [big, setBig] = useState(false);
  const view = detectionView(frames, now);
  const image = view.data?.image ?? { width_px: 1280, height_px: 720 };
  const confirmed = view.items.filter((i) => i.confirmed).length;
  const live = video.phase === "live";
  // The frame takes the real picture's shape once the video plays.
  const shape = video.size ?? { width: image.width_px, height: image.height_px };

  const classes = ["panel", "det-panel"];
  if (view.state === "stale") classes.push("stale");
  if (big) classes.push("big");

  return (
    <section className={classes.join(" ")}>
      <h2>
        Ön kamera ve tespitler
        {live && <span className="live-tag">CANLI</span>}
        {live && <SourceTag source={camera} prefix="KAMERA" />}
        <SourceTag source={source} prefix="TESPİT" />
        {view.state === "stale" && <span className="stale-tag">{view.ageS?.toFixed(0)} sn önce</span>}
        <button className="cam-size" onClick={() => setBig((b) => !b)}>{big ? "Küçült" : "Büyüt"}</button>
      </h2>

      <div className="cam-row">
      <div className="cam-wrap" style={{ aspectRatio: `${shape.width} / ${shape.height}` }}>
        <video
          ref={video.videoRef}
          className={live ? "cam-video" : "cam-video hidden"}
          autoPlay
          muted
          playsInline
        />
        <svg className="cam" viewBox={`0 0 ${image.width_px} ${image.height_px}`} aria-label="ön kamera görüntüsündeki kutular">
          {view.items.map((item, i) => {
            const b = item.bbox;
            return (
              <g key={i} className={`box ${item.kind}${item.confirmed ? "" : " pending"}`}>
                <rect x={b.center_x - b.width / 2} y={b.center_y - b.height / 2} width={b.width} height={b.height} />
                <text x={b.center_x - b.width / 2} y={b.center_y - b.height / 2 - 10}>{itemLabel(item, source.simulated)}</text>
              </g>
            );
          })}
          {view.state !== "objects" && !live && (
            // Over a live picture the note is in the list next to the frame instead.
            <text className="cam-empty" x={image.width_px / 2} y={image.height_px / 2}>{EMPTY_TEXT[view.state]}</text>
          )}
        </svg>
      </div>
      <div className="cam-side">
        <div className="cam-side-title">Tespitler · doğrulanan {confirmed}</div>
        {view.state === "objects" ? (
          <ul className="det-list">
            {view.items.map((item, i) => (
              <li key={i} className={item.confirmed ? "" : "pending"}>
                <i className={`dot ${item.kind}`} />
                <span>{itemLabel(item, source.simulated)}</span>
                <small>{item.confirmed ? "doğrulandı" : "doğrulanıyor"}</small>
                <code>%{(item.confidence * 100).toFixed(0)}</code>
              </li>
            ))}
          </ul>
        ) : (
          <p className="det-none">{EMPTY_TEXT[view.state]}</p>
        )}
      </div>
      <ul className="cam-sources" title={MISSING.panorama}>
        <li className="na">Panoramik 360°<small>yok</small></li>
        <li className="on">Ön kamera<small>{live ? "canlı" : "aktif"}</small></li>
        <li className="na">Sol<small>yok</small></li>
        <li className="na">Sağ<small>yok</small></li>
        <li className="na">Arka<small>yok</small></li>
      </ul>
      </div>

      <div className={`video-line ${video.phase}`}>
        <i />
        {video.phase === "off" ? (
          <span>{offText(video.info)}</span>
        ) : live ? (
          <span>
            Video canlı
            {video.size && ` · ${video.size.width}×${video.size.height}`}
            {video.fps !== null && ` · ${video.fps} fps`}
            {" · WebRTC"}
          </span>
        ) : (
          <span>{PHASE_TEXT[video.phase]}</span>
        )}
      </div>
      {live && <small className="detail">Kutular son tespit mesajından; videoyla kare kare eşleşmeyebilir.</small>}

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
