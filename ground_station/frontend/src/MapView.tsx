// 2D local map (frame "map", metres). Shows a 1 m grid, the rover, its trail,
// the picked target (dashed) and the sent target (solid, with a route line).
// Survey layers, bottom to top: area boundary, passed-over strip, planned
// route, suspicious points with their uncertainty circle.
// W07 detector overlay: the camera's field of view (faint triangle) and one
// dashed ray per detected object (direction only, the distance is unknown).
// Points the rover dropped from its list stay, grey and dashed (hazards.ts).
// A click picks a target (target mode) or adds a polygon corner (area mode); nothing is sent yet.
// W10 (TURAN Ground design): a tool column on the left of the map (passed in
// as "tools"), base-map chips in the header (only the local grid exists; the
// satellite/terrain base maps need WGS84 + RTK fixed), and the colour key moved
// to the "Harita katmanları" panel.
// W12 (MQTT 1.3.0 proposal): with RTK fixed + the rover's georeference, the RTK
// position is drawn as a ring next to the rover, joined by a line and labelled with
// the gap in metres (gnss.ts). Only shown, nothing is corrected with it.
import { useEffect, useRef, useState, type MouseEvent, type ReactNode } from "react";
import { MISSING } from "./operation";
import { boxToSvg, mapToScreen, mapViewBox, screenToMap, yawToSvgDegrees, type View } from "./geometry";
import type { CameraOverlay } from "./detections";
import { hazardLevel, LEVEL_LABELS, type TrackedHazard } from "./hazards";
import type { SurveyLayers } from "./survey";
import type { LocalPose, Point } from "./types";
import type { Overlap } from "./gnss";

// 2026-12 (layout fix): the map fills its whole box, not only a square in the middle.
// The square of side SIZE_PX (= 2 * extent metres) stays the same, so every drawing
// below is unchanged; the SVG viewBox just shows extra metres on the long side
// (padX / padY px), and the grid lines are drawn out to the edges.
// W10: the map can zoom. extentM is how many metres the map shows from the
// centre to each edge; "+" halves nothing fancy, it just steps through ZOOMS.
const SIZE_PX = 600;
export const ZOOMS = [5, 10, 15, 25, 40];
const START_ZOOM = 15;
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
  tools?: ReactNode; // tool buttons drawn on the left edge of the map
  rtk?: Overlap | null; // W12: RTK position in map metres + gap; null = not comparable
  satellite?: { on: boolean; text: string; title: string }; // header chip (gnss.ts satelliteChip)
  onPick: (p: Point) => void;
}

function toPoints(points: Point[], VIEW: View): string {
  return points.map((p) => mapToScreen(p, VIEW)).map((p) => `${p.x},${p.y}`).join(" ");
}

export default function MapView(props: Props) {
  const { mode, pose, trail, target, sentTarget, draft, boundary, passed, layers, hazards, selectedHazard, camera, tools, rtk, satellite, onPick } = props;
  const [extent, setExtent] = useState(START_ZOOM);
  // Width / height of the box the map sits in (1 = square until it is measured).
  const box = useRef<HTMLDivElement>(null);
  const [aspect, setAspect] = useState(1);
  useEffect(() => {
    const el = box.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(() => {
      const { clientWidth: w, clientHeight: h } = el;
      if (w > 0 && h > 0) setAspect(w / h);
    });
    observer.observe(el);
    return () => observer.disconnect();
  }, []);
  const vb = mapViewBox(SIZE_PX, aspect);
  const VIEW: View = { sizePx: SIZE_PX, extentM: extent };
  const SCALE = SIZE_PX / (2 * extent); // pixels per metre
  const step = (dir: 1 | -1) => setExtent((e) => ZOOMS[Math.min(ZOOMS.length - 1, Math.max(0, ZOOMS.indexOf(e) + dir))]);
  // Grid lines every metre when close, every 5 m when far, so the map never turns into a wall of lines.
  const every = extent > 20 ? 5 : 1;
  const bar = extent > 20 ? 10 : extent <= 5 ? 1 : 5; // scale bar length in metres
  function handleClick(e: MouseEvent<SVGSVGElement>) {
    const rect = e.currentTarget.getBoundingClientRect();
    const p = screenToMap(boxToSvg((e.clientX - rect.left) / rect.width, (e.clientY - rect.top) / rect.height, vb), VIEW);
    onPick({ x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10 });
  }

  // Metres shown from the centre to the left/right and top/bottom edges.
  const extX = extent - vb.x / SCALE;
  const extY = extent - vb.y / SCALE;
  const lines = [];
  const gridClass = (m: number) => (m === 0 ? "axis" : m % (5 * every) === 0 ? "grid major" : "grid");
  for (let m = -Math.floor(extX / every) * every; m <= extX; m += every) {
    const a = mapToScreen({ x: m, y: -extY }, VIEW);
    const b = mapToScreen({ x: m, y: extY }, VIEW);
    lines.push(<line key={`v${m}`} className={gridClass(m)} x1={a.x} y1={a.y} x2={b.x} y2={b.y} />);
  }
  for (let m = -Math.floor(extY / every) * every; m <= extY; m += every) {
    const c = mapToScreen({ x: -extX, y: m }, VIEW);
    const d = mapToScreen({ x: extX, y: m }, VIEW);
    lines.push(<line key={`h${m}`} className={gridClass(m)} x1={c.x} y1={c.y} x2={d.x} y2={d.y} />);
  }

  const trailPoints = trail.map((p) => mapToScreen(p, VIEW)).map((p) => `${p.x},${p.y}`).join(" ");
  const rover = pose ? mapToScreen({ x: pose.pose.x_m, y: pose.pose.y_m }, VIEW) : null;
  const goal = target ? mapToScreen(target, VIEW) : null;
  const sent = sentTarget ? mapToScreen(sentTarget, VIEW) : null;
  const distance = pose && sentTarget ? Math.hypot(sentTarget.x - pose.pose.x_m, sentTarget.y - pose.pose.y_m) : null;
  const origin = mapToScreen({ x: 0, y: 0 }, VIEW);
  const rtkAt = rtk ? mapToScreen(rtk.rtkMap, VIEW) : null;

  return (
    <section className="panel map-card">
      <div className="map-head">
        <h2>Harita <span>local_map · {every === 1 ? "1 kare = 1 m" : "1 kare = 5 m"} · ±{extent} m · {mode === "area" ? "tıkla: köşe ekle" : "tıkla: hedef seç"}</span></h2>
        <div className="basemap" title={MISSING.basemap}>
          <span className="on">Yerel ızgara</span>
          <span className={satellite?.text === "hazır" ? "ready" : undefined} title={satellite?.title}>Uydu <small>{satellite?.text ?? "yok"}</small></span>
          <span>Arazi <small>yok</small></span>
        </div>
      </div>
      <div className="map-wrap">
        <div className="map-tools">
          {tools}
          <button className="tool" title="Yakınlaştır" onClick={() => step(-1)} disabled={extent === ZOOMS[0]}>+</button>
          <button className="tool" title="Uzaklaştır" onClick={() => step(1)} disabled={extent === ZOOMS[ZOOMS.length - 1]}>−</button>
        </div>
        <div className="map-box" ref={box}>
        <svg className="map" viewBox={`${vb.x} ${vb.y} ${vb.w} ${vb.h}`} preserveAspectRatio="xMidYMid meet" onClick={handleClick}>
          {lines}
          <text className="axis-label" x={vb.x + vb.w - 22} y={origin.y - 6}>+x</text>
          <text className="axis-label" x={origin.x + 6} y={vb.y + 16}>+y</text>
          <g className={layers.stale ? "survey stale" : "survey"}>
            {boundary.length >= 3 && <polygon className="area" points={toPoints(boundary, VIEW)} />}
            {passed.length >= 2 && (
              <polyline className="passed" points={toPoints(passed, VIEW)} strokeWidth={PASS_WIDTH_M * SCALE} />
            )}
            {layers.route.length >= 2 && <polyline className="plan" points={toPoints(layers.route, VIEW)} />}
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
              {draft.length >= 3 ? <polygon points={toPoints(draft, VIEW)} /> : <polyline points={toPoints(draft, VIEW)} />}
              {draft.map((p, i) => {
                const c = mapToScreen(p, VIEW);
                return <circle key={i} cx={c.x} cy={c.y} r={4} />;
              })}
            </g>
          )}
          {camera && (
            <g className="camera">
              <polygon className="fov" points={toPoints(camera.fov, VIEW)} />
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
          {rtk && rtkAt && (
            <g className={rtk.warn ? "rtk warn" : "rtk"}>
              <title>RTK konumu (harita bağıyla metreye çevrildi){rtk.gapM !== null ? `; haritadaki konumla fark ${rtk.gapM.toFixed(2)} m` : ""}</title>
              {rover && <line x1={rover.x} y1={rover.y} x2={rtkAt.x} y2={rtkAt.y} />}
              <circle cx={rtkAt.x} cy={rtkAt.y} r={10} />
              <text x={rtkAt.x + 14} y={rtkAt.y - 12}>RTK{rtk.gapM !== null ? ` ${rtk.gapM.toFixed(2).replace(".", ",")} m` : ""}</text>
            </g>
          )}
          <g className="scale" transform={`translate(${vb.x + 16} ${vb.y + vb.h - 18})`}>
            <line x1={0} y1={0} x2={bar * SCALE} y2={0} />
            <line x1={0} y1={-4} x2={0} y2={4} />
            <line x1={bar * SCALE} y1={-4} x2={bar * SCALE} y2={4} />
            <text x={bar * SCALE + 8} y={4}>{bar} m</text>
          </g>
        </svg>
        </div>
      </div>
    </section>
  );
}
