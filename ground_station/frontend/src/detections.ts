// Pure: what the detection panel shows, from the last few detections messages.
//
// Rules (from ai/samples/ground_station_v0.1/README.md):
// - backpack is our harmless "işaret nesnesi" (marker object). It is never
//   called a mine or a hazard on screen.
// - An empty list is valid and means "şu an tespit yok".
// - The model can be wrong for a single frame (the sample has one truck that
//   is not in the scene). An object counts as "doğrulandı" only when its class
//   is in at least CONFIRM_MIN of the last CONFIRM_FRAMES messages. Until then
//   it is shown faded as "doğrulanıyor". This only changes the drawing; it is
//   not a safety decision.
import type { BBoxPx, DetectionFrame, DetectionsData } from "./types";

export const CONFIRM_FRAMES = 3;
export const CONFIRM_MIN = 2;
export const DETECTIONS_STALE_MS = 3000; // no message for 3 s -> "yayın yok"

export type ClassKind = "person" | "vehicle" | "marker" | "unknown";

export const CLASS_INFO: Record<string, { label: string; kind: ClassKind }> = {
  person: { label: "İnsan", kind: "person" },
  car: { label: "Araba", kind: "vehicle" },
  truck: { label: "Kamyon", kind: "vehicle" },
  backpack: { label: "İşaret nesnesi", kind: "marker" },
};

export function classInfo(classId: string): { label: string; kind: ClassKind } {
  return CLASS_INFO[classId] ?? { label: `${classId} (tanımsız sınıf)`, kind: "unknown" };
}

// Keep only the newest frames we need for the confirmation rule.
export function addFrame(frames: DetectionFrame[], frame: DetectionFrame, max = CONFIRM_FRAMES): DetectionFrame[] {
  return [...frames, frame].slice(-max);
}

export interface DetectionItem {
  classId: string;
  label: string;
  kind: ClassKind;
  confidence: number;
  bbox: BBoxPx;
  confirmed: boolean;
}

export interface DetectionView {
  // none: never received; stale: stream stopped; empty: nothing in view; objects: something in view
  state: "none" | "stale" | "empty" | "objects";
  ageS: number | null;
  data: DetectionsData | null; // newest message (source, image size)
  items: DetectionItem[]; // newest message's detections, confirmed first, then by confidence
}

export function detectionView(frames: DetectionFrame[], nowMs: number): DetectionView {
  const latest = frames[frames.length - 1];
  if (!latest) return { state: "none", ageS: null, data: null, items: [] };
  const ageMs = nowMs - latest.receivedMs;
  const ageS = Math.max(0, ageMs / 1000);
  if (ageMs > DETECTIONS_STALE_MS) return { state: "stale", ageS, data: latest.data, items: [] };

  // In how many of the recent frames was each class seen?
  const recent = frames.slice(-CONFIRM_FRAMES);
  const seenIn = (classId: string) =>
    recent.filter((f) => f.data.detections.some((d) => d.class_id === classId)).length;

  const items = latest.data.detections
    .map((d) => ({
      classId: d.class_id,
      ...classInfo(d.class_id),
      confidence: d.confidence,
      bbox: d.bbox_px,
      confirmed: seenIn(d.class_id) >= CONFIRM_MIN,
    }))
    .sort((a, b) => Number(b.confirmed) - Number(a.confirmed) || b.confidence - a.confidence);

  return { state: items.length ? "objects" : "empty", ageS, data: latest.data, items };
}
