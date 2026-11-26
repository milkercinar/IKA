// Low-GNSS-fix guard (W06): what the screen may say about absolute position.
// Rule (same as backend gnss.py): a WGS84 position is shown or used only with an
// RTK *fixed* solution. Anything else (no fix, plain GNSS, RTK float, unknown)
// blocks it, and the screen stays on local_map.
// Contract 1.1.0 telemetry_pose has NO fix-quality field, so the fix is always
// "unknown" and the guard is always on: no field, no claim.
// When the team adds a fix field, only fixQuality() changes.
import type { Snapshot } from "./types";

export type FixQuality = "unknown" | "none" | "gnss" | "rtk_float" | "rtk_fixed";

const FIX_TEXT: Record<FixQuality, string> = {
  unknown: "bilinmiyor",
  none: "fix yok",
  gnss: "GNSS (RTK değil)",
  rtk_float: "RTK float",
  rtk_fixed: "RTK fixed",
};

export interface GnssView {
  localMap: boolean; // a local_map pose has been received
  wgs84Received: boolean; // a WGS84 pose arrived (shown only if allowed)
  wgs84: { lat: number; lon: number } | null; // null unless absoluteAllowed
  fix: FixQuality;
  absoluteAllowed: boolean;
  label: string; // short Turkish text for the chip
  warning: string | null; // shown as a banner while the guard blocks a received WGS84 pose
  note: string; // why, for the tooltip
}

// The schema has no fix field yet, so this is always "unknown".
export function fixQuality(_snapshot: Snapshot | null): FixQuality {
  return "unknown";
}

export function gnssView(snapshot: Snapshot | null, fix: FixQuality = fixQuality(snapshot)): GnssView {
  const wgs = snapshot?.pose.wgs84?.message.data;
  const absoluteAllowed = fix === "rtk_fixed";
  const why =
    fix === "unknown"
      ? "GNSS fix kalitesi bilinmiyor: telemetry_pose şemasında fix alanı yok (sözleşme 1.1.0)."
      : `GNSS fix düşük (${FIX_TEXT[fix]}).`;
  return {
    localMap: !!snapshot?.pose.local_map,
    wgs84Received: !!wgs,
    wgs84: wgs && absoluteAllowed ? { lat: wgs.pose.latitude_deg, lon: wgs.pose.longitude_deg } : null,
    fix,
    absoluteAllowed,
    label: `RTK: ${FIX_TEXT[fix]}`,
    warning:
      wgs && !absoluteAllowed
        ? "Düşük GNSS fix: mutlak konum (WGS84) gösterilmiyor ve kullanılmıyor. Harita yalnızca local_map."
        : null,
    note: absoluteAllowed
      ? "RTK fixed: mutlak konum kullanılabilir."
      : `${why} Mutlak konum gösterilmez; yalnızca RTK fixed ile açılır.`,
  };
}
