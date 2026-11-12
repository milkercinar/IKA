// What the screen may say about absolute position (GNSS / RTK).
// Contract 1.1.0 telemetry_pose has NO fix-quality field (RTK fixed / float / none),
// so the fix is always "unknown" and a WGS84 position is shown as unverified.
// When the team adds a fix field, only this file changes.
import type { Snapshot } from "./types";

export type FixQuality = "unknown"; // later: "rtk_fixed" | "rtk_float" | "gnss" | "none"

export interface GnssView {
  localMap: boolean; // a local_map pose has been received
  wgs84: { lat: number; lon: number } | null;
  fix: FixQuality;
  label: string; // short Turkish text for the screen
  note: string; // why, for the tooltip
}

export function gnssView(snapshot: Snapshot | null): GnssView {
  const wgs = snapshot?.pose.wgs84?.message.data;
  return {
    localMap: !!snapshot?.pose.local_map,
    wgs84: wgs ? { lat: wgs.pose.latitude_deg, lon: wgs.pose.longitude_deg } : null,
    fix: "unknown",
    label: "RTK: bilinmiyor",
    note: "telemetry_pose şemasında fix kalitesi alanı yok (sözleşme 1.1.0). Mutlak konum doğrulanmış sayılmaz.",
  };
}
