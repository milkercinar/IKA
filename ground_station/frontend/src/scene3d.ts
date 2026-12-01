// Pure helpers for the 3D view (no Three.js here, so they are easy to test).
// They turn the same 2D map layers (local_map metres, frame "map") into 3D line
// lists, so the 2D map and the 3D view always draw the same things in the same place.
// Each layer floats a few cm above z = 0, at a slightly different height, so
// layers lying on top of each other do not flicker.
import type { CameraOverlay, ClassKind } from "./detections";
import { hazardLevel, type TrackedHazard } from "./hazards";
import type { Point } from "./types";

export interface Overlay {
  boundary: Point[]; // sent survey area
  draft: Point[]; // polygon being drawn (not sent)
  passed: Point[]; // where the rover drove during that survey
  route: Point[]; // planned survey route from the rover
  trail: Point[]; // last rover positions
  sentTarget: Point | null; // target of the active navigate mission
  picked: Point | null; // clicked target, not sent yet
  hazards: TrackedHazard[]; // also the ones the rover dropped (drawn grey, dashed)
  selectedHazard: string | null; // anomaly_id picked in the survey panel
  camera: CameraOverlay | null; // camera field of view + directions of detected objects
}

export interface Line3D {
  key: string;
  color: number; // same colours as the 2D map (styles.css)
  dashed: boolean;
  positions: number[]; // x, y, z, x, y, z, ...
}

export const COLORS = {
  area: 0x7cc4ff,
  draft: 0xffb340,
  passed: 0x2fd08a,
  route: 0xc9d4e0,
  trail: 0x3ea6ff,
  target: 0xffb340,
  suspected: 0xff4d5e,
  uncertain: 0xffb340,
  dropped: 0x8796a8,
  selected: 0xffffff,
  fov: 0x8796a8,
};

// Same colours as the detection panel (styles.css --person, --vehicle, --marker).
export const KIND_COLORS: Record<ClassKind, number> = {
  person: 0xff8a3d,
  vehicle: 0xb48cff,
  marker: 0x2fd0c8,
  unknown: 0x8796a8,
};

const Z = { area: 0.05, passed: 0.06, draft: 0.08, route: 0.1, trail: 0.12, hazard: 0.15, target: 0.02, camera: 0.2 };

export function lift(points: Point[], z: number, closed = false): number[] {
  const list = closed && points.length >= 3 ? [...points, points[0]] : points;
  return list.flatMap((p) => [p.x, p.y, z]);
}

export function circle(center: Point, radius: number, z: number, segments = 32): number[] {
  const points: Point[] = [];
  for (let i = 0; i <= segments; i++) {
    const a = (i / segments) * 2 * Math.PI;
    points.push({ x: center.x + radius * Math.cos(a), y: center.y + radius * Math.sin(a) });
  }
  return lift(points, z);
}

// A target: a ring on the ground and a 1.5 m pole, easy to spot from any angle.
function targetLines(key: string, p: Point, dashed: boolean): Line3D[] {
  return [
    { key: `${key}-ring`, color: COLORS.target, dashed, positions: circle(p, 0.5, Z.target) },
    { key: `${key}-pole`, color: COLORS.target, dashed, positions: [p.x, p.y, 0, p.x, p.y, 1.5] },
  ];
}

export function overlayLines(o: Overlay): Line3D[] {
  const lines: Line3D[] = [];
  const add = (key: string, color: number, dashed: boolean, positions: number[], min = 2) => {
    if (positions.length / 3 >= min) lines.push({ key, color, dashed, positions });
  };
  add("area", COLORS.area, false, lift(o.boundary, Z.area, true), 4);
  add("passed", COLORS.passed, false, lift(o.passed, Z.passed));
  add("draft", COLORS.draft, true, lift(o.draft, Z.draft, o.draft.length >= 3));
  add("route", COLORS.route, true, lift(o.route, Z.route));
  add("trail", COLORS.trail, false, lift(o.trail, Z.trail));
  for (const h of o.hazards) {
    const a = h.anomaly;
    const level = hazardLevel(h);
    const c = { x: a.position.x_m, y: a.position.y_m };
    const color = COLORS[level];
    // Uncertainty circle (at least 30 cm so it stays visible) + a small cross on the point.
    add(`hz-${a.anomaly_id}`, color, level !== "suspected", circle(c, Math.max(0.3, a.position_uncertainty_m), Z.hazard));
    add(`hz-${a.anomaly_id}-x`, color, false, [c.x - 0.2, c.y, Z.hazard, c.x + 0.2, c.y, Z.hazard]);
    add(`hz-${a.anomaly_id}-y`, color, false, [c.x, c.y - 0.2, Z.hazard, c.x, c.y + 0.2, Z.hazard]);
    if (a.anomaly_id === o.selectedHazard) {
      // Picked in the list: a white ring and a 1 m pole, so it is easy to find.
      add(`hz-${a.anomaly_id}-sel`, COLORS.selected, false, circle(c, Math.max(0.3, a.position_uncertainty_m) + 0.25, Z.hazard));
      add(`hz-${a.anomaly_id}-pole`, COLORS.selected, false, [c.x, c.y, 0, c.x, c.y, 1]);
    }
  }
  if (o.camera) {
    // Field of view: two dashed edges. Rays: direction only (no distance is known).
    const [cam, left, right] = o.camera.fov;
    add("fov-left", COLORS.fov, true, lift([cam, left], Z.camera));
    add("fov-right", COLORS.fov, true, lift([cam, right], Z.camera));
    o.camera.rays.forEach((r, i) => add(`ray-${i}`, KIND_COLORS[r.kind], !r.confirmed, lift([r.from, r.to], Z.camera)));
  }
  if (o.sentTarget) lines.push(...targetLines("sent", o.sentTarget, false));
  if (o.picked) lines.push(...targetLines("picked", o.picked, true));
  return lines;
}
