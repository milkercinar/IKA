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

// SVG viewBox for a map box of the given width / height (2026-12 layout fix).
// The square 0..sizePx (= 2 * extent metres) stays where it is and in the middle;
// the long side gets extra room on both ends, so the map fills its box.
export interface ViewBox { x: number; y: number; w: number; h: number }

export function mapViewBox(sizePx: number, aspect: number): ViewBox {
  const a = Number.isFinite(aspect) && aspect > 0 ? Math.min(4, Math.max(0.25, aspect)) : 1;
  const padX = a > 1 ? (sizePx * (a - 1)) / 2 : 0;
  const padY = a < 1 ? (sizePx * (1 / a - 1)) / 2 : 0;
  return { x: 0 - padX, y: 0 - padY, w: sizePx + 2 * padX, h: sizePx + 2 * padY }; // 0 - 0 is +0, not -0
}

// A click at (fx, fy), as fractions 0..1 of the drawn box, -> SVG pixels.
export function boxToSvg(fx: number, fy: number, vb: ViewBox): Point {
  return { x: vb.x + fx * vb.w, y: vb.y + fy * vb.h };
}
