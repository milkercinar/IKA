// 2D local map (frame "map", metres). Shows a 1 m grid, the rover, its trail,
// the picked target (dashed) and the sent target (solid, with a route line).
// A click picks a new target; it is not sent yet.
import type { MouseEvent } from "react";
import { mapToScreen, screenToMap, yawToSvgDegrees, type View } from "./geometry";
import type { LocalPose, Point } from "./types";

const VIEW: View = { sizePx: 600, extentM: 15 };
const SCALE = VIEW.sizePx / (2 * VIEW.extentM); // pixels per metre

interface Props {
  pose: LocalPose | null;
  trail: Point[];
  target: Point | null; // picked by a click, not sent yet
  sentTarget: Point | null; // target of the active navigate mission
  onPick: (p: Point) => void;
}

export default function MapView({ pose, trail, target, sentTarget, onPick }: Props) {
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
        <h2>Yerel harita <span>local_map · 1 kare = 1 m</span></h2>
        <div className="legend">
          <span><i className="lg-rover" />rover</span>
          <span><i className="lg-picked" />seçili hedef</span>
          <span><i className="lg-sent" />gönderilen</span>
        </div>
      </div>
      <div className="map-wrap">
        <svg className="map" viewBox={`0 0 ${VIEW.sizePx} ${VIEW.sizePx}`} onClick={handleClick}>
          {lines}
          <text className="axis-label" x={VIEW.sizePx - 22} y={origin.y - 6}>+x</text>
          <text className="axis-label" x={origin.x + 6} y={16}>+y</text>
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
