// 2D local map (frame "map", metres). Shows a 1 m grid, the rover, its trail,
// the picked target (dashed) and the sent target (solid, with a route line).
// Survey layers, bottom to top: area boundary, passed-over strip, planned
// route, suspicious points with their uncertainty circle.
// W07 detector overlay: the camera's field of view (faint triangle) and one
// dashed ray per detected object (direction only, the distance is unknown).
// Points the rover dropped from its list stay, grey and dashed (hazards.ts).
// A click picks a target (target mode) or adds a polygon corner (area mode); nothing is sent yet.
import type { MouseEvent } from "react";
import { mapToScreen, screenToMap, yawToSvgDegrees, type View } from "./geometry";
import type { CameraOverlay } from "./detections";
import { hazardLevel, LEVEL_LABELS, type TrackedHazard } from "./hazards";
import type { SurveyLayers } from "./survey";
import type { LocalPose, Point } from "./types";

const VIEW: View = { sizePx: 600, extentM: 15 };
const SCALE = VIEW.sizePx / (2 * VIEW.extentM); // pixels per metre
// Width of the "passed over" strip. Fake Rover marks cells within 1 m as scanned;
// the contract has no scanned-area geometry, so this is only an estimate.
const PASS_WIDTH_M = 2;

export type MapMode = "target" | "area";

interface Props {
  mode: MapMode;
  pose: LocalPose | null;
  trail: Point[];
  target: Point | null; // picked by a click, not sent yet
  sentTarget: Point | null; // target of the active navigate mission
  draft: Point[]; // polygon being drawn, not sent yet
  boundary: Point[]; // polygon of the last sent survey
  passed: Point[]; // where the rover drove during that survey
  layers: SurveyLayers;
  hazards: TrackedHazard[]; // suspicious points, also the dropped ones
  selectedHazard: string | null; // picked in the survey panel list
  camera: CameraOverlay | null; // field of view + object directions
  onPick: (p: Point) => void;
}

function toPoints(points: Point[]): string {
  return points.map((p) => mapToScreen(p, VIEW)).map((p) => `${p.x},${p.y}`).join(" ");
}

export default function MapView(props: Props) {
  const { mode, pose, trail, target, sentTarget, draft, boundary, passed, layers, hazards, selectedHazard, camera, onPick } = props;
  function handleClick(e: MouseEvent<SVGSVGElement>) {
    const box = e.currentTarget.getBoundingClientRect();
    const px = ((e.clientX - box.left) / box.width) * VIEW.sizePx;
    const py = ((e.clientY - box.top) / box.height) * VIEW.sizePx;
    const p = screenToMap({ x: px, y: py }, VIEW);
    onPick({ x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10 });
  }

  const lines = [];
  for (let m = -VIEW.extentM; m <= VIEW.extentM; m++) {
    const a = mapToScreen({ x: m, y: -VIEW.extentM }, VIEW);
    const b = mapToScreen({ x: m, y: VIEW.extentM }, VIEW);
    const c = mapToScreen({ x: -VIEW.extentM, y: m }, VIEW);
    const d = mapToScreen({ x: VIEW.extentM, y: m }, VIEW);
    const cls = m === 0 ? "axis" : m % 5 === 0 ? "grid major" : "grid";
    lines.push(<line key={`v${m}`} className={cls} x1={a.x} y1={a.y} x2={b.x} y2={b.y} />);
    lines.push(<line key={`h${m}`} className={cls} x1={c.x} y1={c.y} x2={d.x} y2={d.y} />);
  }

  const trailPoints = trail.map((p) => mapToScreen(p, VIEW)).map((p) => `${p.x},${p.y}`).join(" ");
  const rover = pose ? mapToScreen({ x: pose.pose.x_m, y: pose.pose.y_m }, VIEW) : null;
  const goal = target ? mapToScreen(target, VIEW) : null;
  const sent = sentTarget ? mapToScreen(sentTarget, VIEW) : null;
  const distance = pose && sentTarget ? Math.hypot(sentTarget.x - pose.pose.x_m, sentTarget.y - pose.pose.y_m) : null;
  const origin = mapToScreen({ x: 0, y: 0 }, VIEW);

  return (
    <section className="panel map-card">
      <div className="map-head">
        <h2>Yerel harita <span>local_map · 1 kare = 1 m · {mode === "area" ? "tıkla: köşe ekle" : "tıkla: hedef seç"}</span></h2>
        <div className="legend">
          <span><i className="lg-rover" />rover</span>
          <span><i className="lg-picked" />seçili hedef</span>
          <span><i className="lg-sent" />gönderilen</span>
          <span><i className="lg-area" />tarama alanı</span>
          <span><i className="lg-passed" />geçilen şerit</span>
          <span><i className="lg-route" />plan rota</span>
          <span><i className="lg-hazard" />şüpheli</span>
          <span><i className="lg-uncertain" />belirsiz</span>
          <span><i className="lg-dropped" />listeden çıkan</span>
          <span><i className="lg-ray" />kamera yönü</span>
        </div>
      </div>
      <div className="map-wrap">
        <svg className="map" viewBox={`0 0 ${VIEW.sizePx} ${VIEW.sizePx}`} onClick={handleClick}>
          {lines}
          <text className="axis-label" x={VIEW.sizePx - 22} y={origin.y - 6}>+x</text>
          <text className="axis-label" x={origin.x + 6} y={16}>+y</text>
          <g className={layers.stale ? "survey stale" : "survey"}>
            {boundary.length >= 3 && <polygon className="area" points={toPoints(boundary)} />}
            {passed.length >= 2 && (
              <polyline className="passed" points={toPoints(passed)} strokeWidth={PASS_WIDTH_M * SCALE} />
            )}
            {layers.route.length >= 2 && <polyline className="plan" points={toPoints(layers.route)} />}
            {hazards.map((h) => {
              const a = h.anomaly;
              const c = mapToScreen({ x: a.position.x_m, y: a.position.y_m }, VIEW);
              const level = hazardLevel(h);
              const picked = a.anomaly_id === selectedHazard;
              const r = Math.max(4, a.position_uncertainty_m * SCALE);
              return (
                <g key={a.anomaly_id} className={`hazard ${level}${picked ? " picked" : ""}`} transform={`translate(${c.x} ${c.y})`}>
                  <title>
                    {`${a.anomaly_id}: ${LEVEL_LABELS[level]} · güven ${a.confidence.toFixed(2)} · ` +
                      `${a.observation_count} okuma · ±${a.position_uncertainty_m} m · aday, doğrulanmış mayın değil`}
                  </title>
                  {picked && <circle className="pick-ring" r={r + 8} />}
                  <circle className="unc" r={r} />
                  <polygon className="mark" points="0,-8 8,0 0,8 -8,0" />
                  {level === "uncertain" && <text className="q" x={11} y={-9}>?</text>}
                </g>
              );
            })}
          </g>
          {draft.length > 0 && (
            <g className="draft">
              {draft.length >= 3 ? <polygon points={toPoints(draft)} /> : <polyline points={toPoints(draft)} />}
              {draft.map((p, i) => {
                const c = mapToScreen(p, VIEW);
                return <circle key={i} cx={c.x} cy={c.y} r={4} />;
              })}
            </g>
          )}
          {camera && (
            <g className="camera">
              <polygon className="fov" points={toPoints(camera.fov)} />
              {camera.rays.map((ray, i) => {
                const a = mapToScreen(ray.from, VIEW);
                const b = mapToScreen(ray.to, VIEW);
                // Label a little past the middle of the ray, so it stays inside the map.
                const t = { x: a.x + 0.45 * (b.x - a.x), y: a.y + 0.45 * (b.y - a.y) };
                return (
                  <g key={i} className={`ray ${ray.kind}${ray.confirmed ? "" : " pending"}`}>
                    <title>{`${ray.label}: yön var, mesafe bilinmiyor`}</title>
                    <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} />
                    <text x={t.x + 4} y={t.y - 6}>{ray.label} · mesafe ?</text>
                  </g>
                );
              })}
            </g>
          )}
          <polyline className="trail" points={trailPoints} />
          {rover && sent && <line className="route" x1={rover.x} y1={rover.y} x2={sent.x} y2={sent.y} />}
          {sent && (
            <g transform={`translate(${sent.x} ${sent.y})`}>
              <circle className="sent-pulse" r={10} />
              <circle className="sent" r={10} />
              <circle className="sent-dot" r={3.5} />
              {distance !== null && <text className="sent-label" x={14} y={-10}>{distance.toFixed(1)} m</text>}
            </g>
          )}
          {goal && (
            <g transform={`translate(${goal.x} ${goal.y})`}>
              <circle className="target" r={9} />
              <line className="target" x1={-15} y1={0} x2={-5} y2={0} />
              <line className="target" x1={5} y1={0} x2={15} y2={0} />
              <line className="target" x1={0} y1={-15} x2={0} y2={-5} />
              <line className="target" x1={0} y1={5} x2={0} y2={15} />
            </g>
          )}
          {rover && pose && (
            <g transform={`translate(${rover.x} ${rover.y}) rotate(${yawToSvgDegrees(pose.pose.yaw_rad)})`}>
              <circle className="rover-halo" r={18} />
              <polygon className="rover" points="14,0 -9,-9 -5,0 -9,9" />
            </g>
          )}
          <g className="scale" transform={`translate(16 ${VIEW.sizePx - 18})`}>
            <line x1={0} y1={0} x2={5 * SCALE} y2={0} />
            <line x1={0} y1={-4} x2={0} y2={4} />
            <line x1={5 * SCALE} y1={-4} x2={5 * SCALE} y2={4} />
            <text x={5 * SCALE + 8} y={4}>5 m</text>
          </g>
        </svg>
      </div>
    </section>
  );
}
