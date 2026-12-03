// Live 3D map (MQTT contract 1.2.0 "mapping_cloud", ADR 2026-12-03).
// Pure helpers (no Three.js, no fetch), so they are easy to test.
//
// The rover sends its thinned map every 5 s. The backend keeps only the newest one
// and the 3D panel asks GET /api/map/live?known=<message_id>; the points come back
// only when the map changed (useLiveMap.ts).
//
// Packing (same as rover_gateway/map_cloud.py decode_points):
//   each point = 3 x uint16, little-endian, x y z, in centimetres (scale_m = 0.01)
//   real metres = origin + value * scale_m        (frame "map", z up)
// There is no colour (ADR 2026-11-28: no live colored cloud), so the panel colours
// the points by height.
//
// Meaning: a sparse navigation map. An empty-looking place is "not mapped", never
// "free" or "safe"; the panel says so.

export interface LiveMapInfo {
  in_contract: boolean; // false: the backend's MQTT contract has no mapping_cloud (< 1.2.0)
  available: boolean;
  stale_after_s: number;
  received_count: number;
  message_id?: string;
  received_at?: string;
  received_age_s?: number | null;
  map_stamp?: string;
  age_s?: number;
  stale?: boolean;
  frame_id?: string;
  voxel_size_m?: number;
  point_count?: number;
  source_point_count?: number;
  truncated?: boolean;
  encoding?: string;
  scale_m?: number;
  origin?: { x_m: number; y_m: number; z_m: number };
  points_b64?: string | null; // only when the map is new for this screen
}

export const ENCODING = "uint16le_xyz_cm";
export const BYTES_PER_POINT = 6;
export const POLL_MS = 2000; // the rover sends every 5 s; 2 s keeps the age honest

// base64 -> bytes (atob exists in every browser and in Node 16+).
export function base64Bytes(b64: string): Uint8Array {
  const text = atob(b64);
  const bytes = new Uint8Array(text.length);
  for (let i = 0; i < text.length; i++) bytes[i] = text.charCodeAt(i);
  return bytes;
}

// Packed points -> x, y, z, x, y, z ... in map-frame metres.
// Throws when the data cannot be what the contract says (the backend checks this too).
export function decodePoints(info: Pick<LiveMapInfo, "points_b64" | "origin" | "scale_m" | "point_count" | "encoding">): Float32Array {
  if (info.encoding !== ENCODING) throw new Error(`bilinmeyen kodlama: ${info.encoding}`);
  const bytes = base64Bytes(info.points_b64 ?? "");
  const count = Math.floor(bytes.length / BYTES_PER_POINT);
  if (bytes.length % BYTES_PER_POINT !== 0 || (info.point_count !== undefined && count !== info.point_count)) {
    throw new Error(`nokta verisi bozuk: ${bytes.length} bayt, ${info.point_count} nokta`);
  }
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  const o = info.origin ?? { x_m: 0, y_m: 0, z_m: 0 };
  const s = info.scale_m ?? 0.01;
  const out = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const b = i * BYTES_PER_POINT;
    out[i * 3] = o.x_m + view.getUint16(b, true) * s;
    out[i * 3 + 1] = o.y_m + view.getUint16(b + 2, true) * s;
    out[i * 3 + 2] = o.z_m + view.getUint16(b + 4, true) * s;
  }
  return out;
}

// Height colours: low = blue, middle = green, high = yellow/orange. lo/hi are the
// heights that get the two ends (e.g. the 3rd and 97th percentile of z, robustBox).
const STOPS: [number, [number, number, number]][] = [
  [0, [0.2, 0.45, 0.95]],
  [0.5, [0.2, 0.82, 0.5]],
  [1, [1.0, 0.7, 0.25]],
];

export function heightColor(t: number): [number, number, number] {
  const v = Math.min(1, Math.max(0, Number.isFinite(t) ? t : 0));
  for (let k = 1; k < STOPS.length; k++) {
    const [t1, c1] = STOPS[k];
    const [t0, c0] = STOPS[k - 1];
    if (v <= t1) {
      const f = (v - t0) / (t1 - t0);
      return [c0[0] + (c1[0] - c0[0]) * f, c0[1] + (c1[1] - c0[1]) * f, c0[2] + (c1[2] - c0[2]) * f];
    }
  }
  return STOPS[STOPS.length - 1][1];
}

export function heightColors(positions: ArrayLike<number>, lo: number, hi: number): Float32Array {
  const count = Math.floor(positions.length / 3);
  const span = hi - lo > 1e-6 ? hi - lo : 1;
  const out = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const c = heightColor((positions[i * 3 + 2] - lo) / span);
    out[i * 3] = c[0];
    out[i * 3 + 1] = c[1];
    out[i * 3 + 2] = c[2];
  }
  return out;
}

// "3 sn", "1 dk 05 sn"
export function ageText(seconds: number | undefined | null): string {
  if (seconds === undefined || seconds === null || !Number.isFinite(seconds)) return "-";
  const s = Math.max(0, Math.round(seconds));
  if (s < 60) return `${s} sn`;
  return `${Math.floor(s / 60)} dk ${String(s % 60).padStart(2, "0")} sn`;
}

export type LiveState = "no_contract" | "waiting" | "live" | "stale" | "error";

// What the panel's chip says about the live map.
export function liveState(info: LiveMapInfo | null, error: string | null): LiveState {
  if (error && !info?.available) return "error";
  if (!info) return "waiting";
  if (!info.in_contract) return "no_contract";
  if (!info.available) return "waiting";
  return info.stale ? "stale" : "live";
}

export const LIVE_TEXT: Record<LiveState, string> = {
  no_contract: "canlı harita yok (sözleşmede mapping_cloud yok)",
  waiting: "canlı harita bekleniyor",
  live: "canlı",
  stale: "bayat",
  error: "canlı harita alınamadı",
};

// "40 000 (kırpıldı, kaynakta 52 311)"
export function pointsText(info: LiveMapInfo | null): string {
  if (!info?.available || info.point_count === undefined) return "-";
  const n = info.point_count.toLocaleString("tr-TR");
  if (!info.truncated) return n;
  return `${n} (kırpıldı, kaynakta ${(info.source_point_count ?? 0).toLocaleString("tr-TR")})`;
}

export const SPARSE_NOTE =
  "Seyrek seyir haritası (0.2 m'de bir nokta, renk yok, yüksekliğe göre boyandı). Boş görünen yer haritalanmamış demektir; güvenli ya da temiz anlamına gelmez.";
