// Pure: what the detection panel shows, from the last few detections messages.
//
// Rules (from ai/samples/ground_station_v0.1/README.md):
// - backpack is shown as what it is, "Sırt çantası" (İlker, 2026-12-03): in the
//   field a real bag must not look like our test object. In a simulated run
//   (Fake / Gazebo) the label adds "(test işaret nesnesi)", because there the bag
//   is our harmless marker. It is never called a mine or a hazard on screen.
// - dog is "Köpek", its own "animal" kind (İlker adds the class to the model; the
//   schema's class_id is free text, so nothing else changes). Added before the model
//   has it, so the first real detection is already labelled (GS-DOG-LABEL-001).
// - An empty list is valid and means "şu an tespit yok".
// - The model can be wrong for a single frame (the sample has one truck that
//   is not in the scene). An object counts as "doğrulandı" only when its class
//   is in at least CONFIRM_MIN of the last CONFIRM_FRAMES messages. Until then
//   it is shown faded as "doğrulanıyor". This only changes the drawing; it is
//   not a safety decision.
import type { BBoxPx, DetectionFrame, DetectionsData, LocalPose, Point } from "./types";

export const CONFIRM_FRAMES = 3;
export const CONFIRM_MIN = 2;
export const DETECTIONS_STALE_MS = 3000; // no message for 3 s -> "yayın yok"

export type ClassKind = "person" | "animal" | "vehicle" | "marker" | "unknown";

export const CLASS_INFO: Record<string, { label: string; kind: ClassKind }> = {
  person: { label: "İnsan", kind: "person" },
  car: { label: "Araba", kind: "vehicle" },
  truck: { label: "Kamyon", kind: "vehicle" },
  backpack: { label: "Sırt çantası", kind: "marker" },
  dog: { label: "Köpek", kind: "animal" },
};

export function classInfo(classId: string): { label: string; kind: ClassKind } {
  return CLASS_INFO[classId] ?? { label: `${classId} (tanımsız sınıf)`, kind: "unknown" };
}

// In a simulated run the marker class is our test object; say so next to its name.
export const MARKER_TEST_NOTE = "(test işaret nesnesi)";

export function itemLabel(item: { label: string; kind: ClassKind }, simulated: boolean): string {
  return item.kind === "marker" && simulated ? `${item.label} ${MARKER_TEST_NOTE}` : item.label;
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

// ---- camera directions on the map (W07 detector overlay) ---------------------
//
// The detections message has only a box in the camera image, no distance.
// So the map can show only the DIRECTION of each object, as a ray from the
// camera, never a position. The rays are RAY_M long only so they are visible.
//
// Camera numbers come from the simulation config (camera_front):
// - config/simulation/sensor_models.yaml: horizontal_fov_rad 1.5708 (90°)
// - config/simulation/sandbox_dimensions.yaml: 0.64 m in front of base_link, looking forward
// The physical camera may differ; then only these two numbers change.
export const CAMERA_HFOV_RAD = 1.5708;
export const CAMERA_FORWARD_M = 0.64;
export const RAY_M = 8;

// Angle of a box centre from the camera's forward axis, radians, + = to the left.
// Pinhole camera: focal length in pixels f = (width / 2) / tan(hfov / 2).
export function bearingRad(bbox: BBoxPx, imageWidthPx: number, hfovRad = CAMERA_HFOV_RAD): number {
  const f = imageWidthPx / 2 / Math.tan(hfovRad / 2);
  return Math.atan((imageWidthPx / 2 - bbox.center_x) / f); // image x grows to the right = rover's -y
}

export interface CameraRay {
  from: Point;
  to: Point;
  label: string;
  kind: ClassKind;
  confirmed: boolean;
}

export interface CameraOverlay {
  fov: Point[]; // triangle: camera, left edge end, right edge end
  rays: CameraRay[];
}

// null when there is no rover position or the detection stream is not alive.
export function cameraOverlay(view: DetectionView, pose: LocalPose | null, hfovRad = CAMERA_HFOV_RAD): CameraOverlay | null {
  if (!pose || view.state === "none" || view.state === "stale") return null;
  const { x_m, y_m, yaw_rad } = pose.pose;
  const cam = { x: x_m + CAMERA_FORWARD_M * Math.cos(yaw_rad), y: y_m + CAMERA_FORWARD_M * Math.sin(yaw_rad) };
  const at = (angle: number) => ({ x: cam.x + RAY_M * Math.cos(angle), y: cam.y + RAY_M * Math.sin(angle) });
  const width = view.data?.image.width_px ?? 1280;
  return {
    fov: [cam, at(yaw_rad + hfovRad / 2), at(yaw_rad - hfovRad / 2)],
    rays: view.items.map((item) => ({
      from: cam,
      to: at(yaw_rad + bearingRad(item.bbox, width, hfovRad)),
      label: item.label,
      kind: item.kind,
      confirmed: item.confirmed,
    })),
  };
}
