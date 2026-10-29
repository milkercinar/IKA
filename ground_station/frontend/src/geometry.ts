// Converts between local_map metres (x right, y up, frame "map") and SVG
// pixels (x right, y DOWN). The map view is a square of side 2 * extent metres
// centred on the map origin.
import type { Point } from "./types";

export interface View {
  sizePx: number; // width = height of the SVG
  extentM: number; // metres from the centre to each edge
}

export function mapToScreen(p: Point, v: View): Point {
  const scale = v.sizePx / (2 * v.extentM);
  return { x: (p.x + v.extentM) * scale, y: (v.extentM - p.y) * scale };
}

export function screenToMap(p: Point, v: View): Point {
  const scale = v.sizePx / (2 * v.extentM);
  return { x: p.x / scale - v.extentM, y: v.extentM - p.y / scale };
}

// yaw_rad is counter-clockwise from +x; SVG rotate() is clockwise in degrees.
export function yawToSvgDegrees(yawRad: number): number {
  return (-yawRad * 180) / Math.PI;
}
