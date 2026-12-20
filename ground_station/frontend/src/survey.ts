// Pure survey helpers: check a drawn polygon before sending it, and pick the
// survey layers (route, suspicious points) out of the latest snapshot.
// Words follow DECISIONS.md: "suspected hazard" / "no indication", never "safe".
import type { GroundAnomalies, GroundAnomaly, Point, Snapshot, SurveyRoute, SurveyStatus } from "./types";

// ---- the polygon the operator draws ------------------------------------------

export function polygonArea(poly: Point[]): number {
  let twice = 0;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i];
    const b = poly[(i + 1) % poly.length];
    twice += a.x * b.y - b.x * a.y;
  }
  return Math.abs(twice) / 2;
}

function crosses(a: Point, b: Point, c: Point, d: Point): boolean {
  const side = (p: Point, q: Point, r: Point) => Math.sign((q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x));
  return side(a, b, c) * side(a, b, d) < 0 && side(c, d, a) * side(c, d, b) < 0;
}

// True when two non-neighbouring edges cross (a "bow tie").
export function selfCrosses(poly: Point[]): boolean {
  const n = poly.length;
  for (let i = 0; i < n; i++) {
    for (let j = i + 2; j < n; j++) {
      if (i === 0 && j === n - 1) continue; // first and last edge share a corner
      if (crosses(poly[i], poly[(i + 1) % n], poly[j], poly[(j + 1) % n])) return true;
    }
  }
  return false;
}

// null = ready to send; otherwise a short Turkish reason for the operator.
export function polygonProblem(poly: Point[]): string | null {
  if (poly.length < 3) return "En az 3 köşe gerekli";
  if (selfCrosses(poly)) return "Kenarlar birbirini kesiyor";
  if (polygonArea(poly) < 1) return "Alan 1 m²'den küçük";
  return null;
}

// ---- drawing the area in the 3D view (GS-AREA-3D-001) ------------------------

// A 3D pick (map point or z = 0 ground) -> a polygon corner, rounded like a 2D map click
// (0.1 m). Height is dropped: survey_area is a top-view polygon in the map frame.
export function cornerFrom3D(p: readonly [number, number, number]): Point {
  return { x: Math.round(p[0] * 10) / 10, y: Math.round(p[1] * 10) / 10 };
}

// The one-line help under the 3D drawing box. Drawing never sends anything.
export function drawHint(poly: Point[]): string {
  if (poly.length === 0) return "Köşe eklemek için zemine ya da harita noktasına tıkla (sürüklemek görünümü döndürür).";
  const problem = polygonProblem(poly);
  if (problem) return `${problem}.`;
  return "Alan hazır. Göndermek için Görev komutları'nda \"Görevi Oluştur ve Başlat\". Çizmek rovera bir şey göndermez.";
}

// ---- what the rover reports back ---------------------------------------------

// Display-only thresholds. They decide how a point is DRAWN, not whether a place is safe.
export const SURE_MIN_OBSERVATIONS = 3;
export const SURE_MIN_CONFIDENCE = 0.7;

export type AnomalyLevel = "suspected" | "uncertain";

export function anomalyLevel(a: GroundAnomaly): AnomalyLevel {
  return a.observation_count >= SURE_MIN_OBSERVATIONS && a.confidence >= SURE_MIN_CONFIDENCE
    ? "suspected"
    : "uncertain";
}

export interface SurveyLayers {
  status: SurveyStatus | null;
  missionId: string | null;
  route: Point[];
  routeRevision: number | null;
  anomalies: GroundAnomaly[];
  stale: boolean; // some survey topic is older than its stale_after_seconds
}

// Layers belong to the mission in the latest survey_status; older missions' data is ignored.
export function surveyLayers(snapshot: Snapshot | null): SurveyLayers {
  const topics = snapshot?.topics ?? {};
  const statusEntry = topics.mission_survey_status;
  const routeEntry = topics.navigation_survey_route;
  const anomalyEntry = topics.perception_ground_anomalies;
  const status = (statusEntry?.message.data as unknown as SurveyStatus | undefined) ?? null;
  const missionId = status?.mission_id ?? null;
  const route = routeEntry?.message.data as unknown as SurveyRoute | undefined;
  const found = anomalyEntry?.message.data as unknown as GroundAnomalies | undefined;
  const sameMission = (id?: string) => missionId !== null && id === missionId;

  return {
    status,
    missionId,
    route: sameMission(route?.mission_id) ? route!.points.map((p) => ({ x: p.x_m, y: p.y_m })) : [],
    routeRevision: sameMission(route?.mission_id) ? route!.route_revision : null,
    anomalies: sameMission(found?.mission_id) ? found!.anomalies : [],
    stale: !!(statusEntry?.stale || (sameMission(route?.mission_id) && routeEntry?.stale)),
  };
}

export const PHASE_LABELS: Record<string, string> = {
  created: "oluşturuldu",
  mapping_boundary: "sınır çiziliyor",
  surveying: "taranıyor",
  replanning: "rota yeniden planlanıyor",
  completed: "bitti",
  partial: "kısmen bitti",
  failed: "başarısız",
  cancelled: "iptal",
};
