// 3D map measuring tool (GS-MEASURE-3D-001). Pure helpers, no Three.js, so they are easy to test.
// The operator clicks points on the 3D map (CloudView.tsx):
// - "Mesafe": a line through the clicked points; total length, last piece, flat (top view)
//   length and the height difference between the first and the last point.
// - "Alan": a closed shape; its area and edge length seen from above (x-y plane),
//   i.e. the ground area a survey polygon would cover. Height is left out on purpose.
// All values are metres in the "map" frame (REP-103, z up), the same frame as the 2D map.
// Nothing is sent to the rover or the backend: measuring is screen only.

export type Vec3 = [number, number, number];
export type MeasureMode = "distance" | "area";

export interface MeasurePoint {
  p: Vec3;
  onCloud: boolean; // true: snapped to a map point; false: put on the z = 0 ground plane
}

export const MODE_TEXT: Record<MeasureMode, string> = { distance: "Mesafe", area: "Alan" };

export function dist3(a: Vec3, b: Vec3): number {
  return Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
}

export function distFlat(a: Vec3, b: Vec3): number {
  return Math.hypot(b[0] - a[0], b[1] - a[1]);
}

// Length along the clicked points, in 3D (closed: back to the first point too).
export function pathLength(points: Vec3[], closed = false, flat = false): number {
  const d = flat ? distFlat : dist3;
  let sum = 0;
  for (let i = 1; i < points.length; i++) sum += d(points[i - 1], points[i]);
  if (closed && points.length > 2) sum += d(points[points.length - 1], points[0]);
  return sum;
}

// Area seen from above (shoelace formula on x, y). Order of the corners does not matter.
export function polygonArea(points: Vec3[]): number {
  if (points.length < 3) return 0;
  let twice = 0;
  for (let i = 0; i < points.length; i++) {
    const [x1, y1] = points[i];
    const [x2, y2] = points[(i + 1) % points.length];
    twice += x1 * y2 - x2 * y1;
  }
  return Math.abs(twice) / 2;
}

// Do two edges of the closed shape cross (seen from above)? Then the area is not meaningful.
export function selfIntersects(points: Vec3[]): boolean {
  const n = points.length;
  if (n < 4) return false;
  const cross = (o: Vec3, a: Vec3, b: Vec3) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const hits = (a: Vec3, b: Vec3, c: Vec3, d: Vec3) => {
    const d1 = cross(c, d, a), d2 = cross(c, d, b), d3 = cross(a, b, c), d4 = cross(a, b, d);
    return ((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) && ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0));
  };
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      if (j === i + 1 || (i === 0 && j === n - 1)) continue; // neighbours share a corner
      if (hits(points[i], points[(i + 1) % n], points[j], points[(j + 1) % n])) return true;
    }
  }
  return false;
}

const num = (v: number, digits: number) =>
  v.toLocaleString("tr-TR", { minimumFractionDigits: digits, maximumFractionDigits: digits });

// "0,85 m", "12,40 m", "135,2 m"
export function fmtM(v: number): string {
  return `${num(v, Math.abs(v) < 100 ? 2 : 1)} m`;
}

// "3,25 m²", "48,6 m²", "1.250 m²"
export function fmtM2(v: number): string {
  return `${num(v, v < 10 ? 2 : v < 1000 ? 1 : 0)} m²`;
}

export interface Readout {
  rows: { label: string; value: string }[];
  hint: string; // what to do next, or a warning
}

// The text shown in the measuring box.
export function readout(mode: MeasureMode, points: MeasurePoint[]): Readout {
  const ps = points.map((m) => m.p);
  const ground = points.some((m) => !m.onCloud)
    ? " Gri noktalar buluta değil z = 0 zeminine kondu (orada harita noktası yok)."
    : "";
  if (mode === "distance") {
    if (ps.length < 2) {
      return { rows: [], hint: ps.length === 0 ? "Haritada ilk noktaya tıkla." : "İkinci noktaya tıkla." };
    }
    const last = ps.length - 1;
    const rows = [{ label: "Toplam", value: fmtM(pathLength(ps)) }];
    if (ps.length > 2) rows.push({ label: "Son parça", value: fmtM(dist3(ps[last - 1], ps[last])) });
    rows.push(
      { label: "Yatay (üstten)", value: fmtM(pathLength(ps, false, true)) },
      { label: "Yükseklik farkı", value: `${ps[last][2] - ps[0][2] >= 0 ? "+" : "−"}${fmtM(Math.abs(ps[last][2] - ps[0][2]))}` },
    );
    return { rows, hint: `Devam etmek için tıkla.${ground}` };
  }
  if (ps.length < 3) {
    return { rows: [], hint: `Alan için en az 3 köşe gerekli: ${3 - ps.length} köşe daha tıkla.` };
  }
  const rows = [
    { label: "Alan (üstten)", value: fmtM2(polygonArea(ps)) },
    { label: "Çevre (üstten)", value: fmtM(pathLength(ps, true, true)) },
    { label: "Köşe", value: String(ps.length) },
  ];
  const warn = selfIntersects(ps) ? "Kenarlar kesişiyor: alan yanlış olabilir, son köşeyi geri al." : "Köşe eklemek için tıkla.";
  return { rows, hint: `${warn}${ground}` };
}

// Picking: which map point did the click mean? The click is a ray from the camera
// (origin + t * dir, dir of length 1). Points closer to the ray than `radius(t)`
// count; the one nearest to the camera wins (the operator sees the front one).
// Returns null when no map point is near the ray.
export function pickPoint(
  positions: ArrayLike<number>,
  origin: Vec3,
  dir: Vec3,
  radius: (t: number) => number = (t) => Math.max(0.15, 0.012 * t),
): Vec3 | null {
  let best: Vec3 | null = null;
  let bestT = Infinity;
  for (let i = 0; i + 2 < positions.length; i += 3) {
    const vx = positions[i] - origin[0], vy = positions[i + 1] - origin[1], vz = positions[i + 2] - origin[2];
    const t = vx * dir[0] + vy * dir[1] + vz * dir[2];
    if (t <= 0 || t >= bestT) continue; // behind the camera, or not nearer than the best so far
    const px = vx - t * dir[0], py = vy - t * dir[1], pz = vz - t * dir[2];
    const r = radius(t);
    if (px * px + py * py + pz * pz <= r * r) {
      bestT = t;
      best = [positions[i], positions[i + 1], positions[i + 2]];
    }
  }
  return best;
}

// Where the click ray meets the ground plane z = 0 (null when looking up or along it).
export function rayGround(origin: Vec3, dir: Vec3, z = 0): Vec3 | null {
  if (Math.abs(dir[2]) < 1e-9) return null;
  const t = (z - origin[2]) / dir[2];
  if (t <= 0) return null;
  return [origin[0] + t * dir[0], origin[1] + t * dir[1], z];
}
