// 2D local map (frame "map", metres). Shows a 1 m grid, the rover, its trail
// and the picked target. A click picks a new target; it is not sent yet.
import type { MouseEvent } from "react";
import { mapToScreen, screenToMap, yawToSvgDegrees, type View } from "./geometry";
import type { LocalPose, Point } from "./types";

const VIEW: View = { sizePx: 600, extentM: 15 };

interface Props {
  pose: LocalPose | null;
  trail: Point[];
  target: Point | null;
  onPick: (p: Point) => void;
}

export default function MapView({ pose, trail, target, onPick }: Props) {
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

  return (
    <svg className="map" viewBox={`0 0 ${VIEW.sizePx} ${VIEW.sizePx}`} onClick={handleClick}>
      {lines}
      <polyline className="trail" points={trailPoints} />
      {goal && (
        <g transform={`translate(${goal.x} ${goal.y})`}>
          <circle className="target" r={8} />
          <line className="target" x1={-12} y1={0} x2={12} y2={0} />
          <line className="target" x1={0} y1={-12} x2={0} y2={12} />
        </g>
      )}
      {rover && pose && (
        <g transform={`translate(${rover.x} ${rover.y}) rotate(${yawToSvgDegrees(pose.pose.yaw_rad)})`}>
          <polygon className="rover" points="14,0 -9,-9 -5,0 -9,9" />
        </g>
      )}
      <text className="label" x={8} y={VIEW.sizePx - 8}>
        local_map (frame: map), 1 kare = 1 m
      </text>
    </svg>
  );
}
