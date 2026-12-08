// Pure: remembers every suspected point the rover reported during one survey mission.
//
// The rover sends its whole current list in each perception/ground_anomalies
// message. If a point is missing from a newer list, the screen does NOT delete it
// (docs/07_ground_station/GROUND_SURVEY_UI.md: "Do not silently overwrite or
// delete a hazard event"). It stays on the map, drawn faded and dashed, with
// the note "rover listeden çıkardı". A new survey mission starts a new list.
// Words follow DECISIONS.md: a point is a "şüpheli" candidate, never a confirmed mine.
import { anomalyLevel, type AnomalyLevel } from "./survey";
import type { GroundAnomalies, GroundAnomaly } from "./types";

export interface TrackedHazard {
  anomaly: GroundAnomaly; // newest values from the rover
  firstSeenMs: number; // when the screen first got it (ms since 1970)
  lastSeenMs: number; // last time it was in the rover's list
  revisions: number; // how many times its values changed (0 = never)
  listed: boolean; // is it in the rover's newest list?
}

export interface HazardTrack {
  missionId: string | null;
  items: TrackedHazard[]; // in the order they first appeared
}

export const emptyTrack: HazardTrack = { missionId: null, items: [] };

// "dropped" = the rover no longer lists it; the screen keeps it as a record.
export type HazardLevel = AnomalyLevel | "dropped";

export function hazardLevel(h: TrackedHazard): HazardLevel {
  return h.listed ? anomalyLevel(h.anomaly) : "dropped";
}

export const LEVEL_LABELS: Record<HazardLevel, string> = {
  suspected: "şüpheli",
  uncertain: "belirsiz",
  dropped: "rover listeden çıkardı",
};

// Did the rover change anything the operator can see?
function changed(a: GroundAnomaly, b: GroundAnomaly): boolean {
  return (
    a.confidence !== b.confidence ||
    a.observation_count !== b.observation_count ||
    a.position_uncertainty_m !== b.position_uncertainty_m ||
    a.position.x_m !== b.position.x_m ||
    a.position.y_m !== b.position.y_m
  );
}

export function trackHazards(track: HazardTrack, data: GroundAnomalies, nowMs: number): HazardTrack {
  const old = data.mission_id === track.missionId ? track.items : []; // new mission: new list
  const incoming = new Map(data.anomalies.map((a) => [a.anomaly_id, a]));

  // 1) Points we already know: update them, or mark them as no longer listed.
  const items = old.map((h): TrackedHazard => {
    const fresh = incoming.get(h.anomaly.anomaly_id);
    if (!fresh) return h.listed ? { ...h, listed: false } : h;
    incoming.delete(h.anomaly.anomaly_id);
    return {
      anomaly: fresh,
      firstSeenMs: h.firstSeenMs,
      lastSeenMs: Math.max(h.lastSeenMs, nowMs), // a snapshot after reconnect may carry an older time
      revisions: h.revisions + (changed(h.anomaly, fresh) ? 1 : 0),
      listed: true,
    };
  });
  // 2) Points we have never seen: add them at the end.
  for (const a of incoming.values()) {
    items.push({ anomaly: a, firstSeenMs: nowMs, lastSeenMs: nowMs, revisions: 0, listed: true });
  }
  return { missionId: data.mission_id, items };
}

// Order for the list: sure points first, then uncertain, then the dropped ones.
const ORDER: Record<HazardLevel, number> = { suspected: 0, uncertain: 1, dropped: 2 };

export function sortForList(items: TrackedHazard[]): TrackedHazard[] {
  return [...items].sort(
    (a, b) => ORDER[hazardLevel(a)] - ORDER[hazardLevel(b)] || b.anomaly.confidence - a.anomaly.confidence,
  );
}
