// Low-GNSS-fix guard (W06) and RTK-over-local-map check (W12).
// Rule (same as backend gnss.py): a WGS84 position is shown or used only with an
// RTK *fixed* solution. Anything else (no fix, plain GNSS, RTK float, unknown)
// blocks it, and the screen stays on local_map.
// MQTT 1.3.0 (W12 proposal, GS-RTK-PREP-001) adds an optional `gnss` object to the
// WGS84 pose and the retained `navigation_georeference` topic (where frame "map"
// sits on Earth). Without them everything behaves as before: fix "unknown".
// W12: with RTK fixed + a valid, fresh georeference, the RTK position is turned
// into map metres and drawn on the 2D map next to the rover, with the gap in metres.
// Nothing is corrected with it, and WGS84 commands stay disabled.
import type { Point, Snapshot } from "./types";

export type FixQuality = "unknown" | "none" | "gnss" | "rtk_float" | "rtk_fixed";

const FIX_TEXT: Record<FixQuality, string> = {
  unknown: "bilinmiyor",
  none: "fix yok",
  gnss: "GNSS (RTK değil)",
  rtk_float: "RTK float",
  rtk_fixed: "RTK fixed",
};

// Receiver fix_type (MQTT 1.3.0) -> guard quality. single and dgps are both "not RTK".
const FROM_RECEIVER: Record<string, FixQuality> = {
  none: "none",
  single: "gnss",
  dgps: "gnss",
  rtk_float: "rtk_float",
  rtk_fixed: "rtk_fixed",
};

const METHOD_TEXT: Record<string, string> = {
  none: "yok",
  sim_world_origin: "simülasyon dünya başlangıcı",
  gnss_alignment: "GNSS hizalaması",
  surveyed: "ölçülmüş nokta",
};

// Above this the screen warns that RTK and the local map disagree (backend GAP_WARN_M).
export const GAP_WARN_M = 0.5;

export interface Georeference {
  frame_id: "map";
  valid: boolean;
  method: string;
  origin?: { latitude_deg: number; longitude_deg: number; altitude_m?: number };
  map_x_heading_deg?: number;
  rms_m?: number;
  pair_count?: number;
}

export interface Overlap {
  rtkMap: Point; // RTK position in map metres
  gapM: number | null; // distance to the rover's own map pose; null = no map pose yet
  warn: boolean;
}

export interface GnssView {
  localMap: boolean; // a local_map pose has been received
  wgs84Received: boolean; // a WGS84 pose arrived (shown only if allowed)
  wgs84: { lat: number; lon: number } | null; // null unless absoluteAllowed
  fix: FixQuality;
  absoluteAllowed: boolean;
  accuracyM: number | null;
  label: string; // short Turkish text for the chip
  warning: string | null; // shown as a banner while the guard blocks a received WGS84 pose
  note: string; // why, for the tooltip
  georef: { received: boolean; usable: boolean; text: string };
  overlap: Overlap | null; // W12; null = cannot compare
}

export function fixQuality(snapshot: Snapshot | null): FixQuality {
  const gnss = snapshot?.pose.wgs84?.message.data.gnss;
  if (!gnss) return "unknown";
  return FROM_RECEIVER[gnss.fix_type] ?? "unknown";
}

// WGS84 ellipsoid: metres per radian of latitude / longitude near a point.
const A = 6378137.0;
const E2 = 6.69437999014e-3;
const rad = (d: number) => (d * Math.PI) / 180;
const deg = (r: number) => (r * 180) / Math.PI;

function radii(latDeg: number): [number, number] {
  const s = Math.sin(rad(latDeg));
  const w = 1 - E2 * s * s;
  return [(A * (1 - E2)) / w ** 1.5, A / Math.sqrt(w)];
}

type UsableGeoref = Georeference & { origin: NonNullable<Georeference["origin"]>; map_x_heading_deg: number };

export function mapToWgs84(g: UsableGeoref, p: Point): { lat: number; lon: number } {
  const h = rad(g.map_x_heading_deg);
  const east = p.x * Math.sin(h) - p.y * Math.cos(h);
  const north = p.x * Math.cos(h) + p.y * Math.sin(h);
  const [m, n] = radii(g.origin.latitude_deg);
  return {
    lat: g.origin.latitude_deg + deg(north / m),
    lon: g.origin.longitude_deg + deg(east / (n * Math.cos(rad(g.origin.latitude_deg)))),
  };
}

export function wgs84ToMap(g: UsableGeoref, lat: number, lon: number): Point {
  const [m, n] = radii(g.origin.latitude_deg);
  const north = rad(lat - g.origin.latitude_deg) * m;
  const east = rad(lon - g.origin.longitude_deg) * n * Math.cos(rad(g.origin.latitude_deg));
  const h = rad(g.map_x_heading_deg);
  return { x: east * Math.sin(h) + north * Math.cos(h), y: -east * Math.cos(h) + north * Math.sin(h) };
}

function georefOf(snapshot: Snapshot | null): { data: Georeference | null; stale: boolean } {
  const stored = snapshot?.topics.navigation_georeference;
  return { data: (stored?.message.data as Georeference | undefined) ?? null, stale: !!stored?.stale };
}

export function gnssView(snapshot: Snapshot | null, fix: FixQuality = fixQuality(snapshot)): GnssView {
  const wgs = snapshot?.pose.wgs84?.message.data;
  const absoluteAllowed = fix === "rtk_fixed";
  const why =
    fix === "unknown"
      ? "GNSS fix kalitesi bilinmiyor: konum mesajında gnss alanı yok."
      : `GNSS fix düşük (${FIX_TEXT[fix]}).`;

  const { data: g, stale } = georefOf(snapshot);
  const usable = !!g && g.valid && !stale && !!g.origin && g.map_x_heading_deg !== undefined;
  let gtext = "coğrafi referans gelmedi";
  if (g) {
    gtext = METHOD_TEXT[g.method] ?? g.method;
    if (!g.valid) gtext += " (geçersiz)";
    else if (stale) gtext += " (bayat)";
    if (g.rms_m !== undefined) gtext += `, rms ${g.rms_m.toFixed(2)} m`;
  }

  let overlap: Overlap | null = null;
  if (absoluteAllowed && usable && wgs) {
    const rtkMap = wgs84ToMap(g as UsableGeoref, wgs.pose.latitude_deg, wgs.pose.longitude_deg);
    const local = snapshot?.pose.local_map?.message.data;
    const gapM = local ? Math.hypot(rtkMap.x - local.pose.x_m, rtkMap.y - local.pose.y_m) : null;
    overlap = { rtkMap, gapM, warn: gapM !== null && gapM > GAP_WARN_M };
  }

  return {
    localMap: !!snapshot?.pose.local_map,
    wgs84Received: !!wgs,
    wgs84: wgs && absoluteAllowed ? { lat: wgs.pose.latitude_deg, lon: wgs.pose.longitude_deg } : null,
    fix,
    absoluteAllowed,
    accuracyM: wgs?.gnss?.horizontal_accuracy_m ?? null,
    label: `RTK: ${FIX_TEXT[fix]}`,
    warning:
      wgs && !absoluteAllowed
        ? "Düşük GNSS fix: mutlak konum (WGS84) gösterilmiyor ve kullanılmıyor. Harita yalnızca local_map."
        : null,
    note: absoluteAllowed
      ? "RTK fixed: mutlak konum kullanılabilir."
      : `${why} Mutlak konum gösterilmez; yalnızca RTK fixed ile açılır.`,
    georef: { received: !!g, usable, text: gtext },
    overlap,
  };
}

// Text for the map header chip "Uydu". The picture itself needs an offline tile
// source the team has not chosen yet, so even when everything is ready it says so.
export function satelliteChip(view: GnssView): { on: boolean; text: string; title: string } {
  if (!view.absoluteAllowed) return { on: false, text: "yok", title: `Uydu altlığı kapalı: ${view.note}` };
  if (!view.georef.usable)
    return { on: false, text: "bağ yok", title: `RTK fixed var ama harita bağı yok: ${view.georef.text}.` };
  return {
    on: false,
    text: "hazır",
    title:
      "RTK fixed ve harita bağı var; RTK konumu haritada halka olarak çiziliyor. " +
      "Uydu resmi için çevrimdışı harita kaynağı kararı bekleniyor.",
  };
}
