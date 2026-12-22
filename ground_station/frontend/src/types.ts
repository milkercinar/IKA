// Shapes of what the backend sends (see ground_station/backend/README.md).
// Field names come from interfaces/schemas/; nothing is renamed here.

export interface Envelope<T = Record<string, unknown>> {
  schema_version: string;
  message_id: string;
  rover_id: string;
  timestamp: string;
  data: T;
}

export interface Stored<T = Record<string, unknown>> {
  message: Envelope<T>;
  received_at: string;
  stale?: boolean;
}

export interface LocalPose {
  coordinate_system: "local_map";
  frame_id: "map";
  pose: { x_m: number; y_m: number; z_m: number; yaw_rad: number };
  linear_speed_mps: number;
  mission_id?: string | null;
}

export interface WgsPose {
  coordinate_system: "wgs84";
  pose: { latitude_deg: number; longitude_deg: number; altitude_m?: number; heading_deg?: number };
  // MQTT 1.3.0 (W12 proposal): optional receiver quality; absent = unknown.
  gnss?: {
    fix_type: "none" | "single" | "dgps" | "rtk_float" | "rtk_fixed";
    horizontal_accuracy_m?: number;
    vertical_accuracy_m?: number;
    satellites_used?: number;
    correction_age_s?: number;
  };
  linear_speed_mps: number;
  mission_id?: string | null;
}

export interface Snapshot {
  rover_id: string;
  contract_version: string;
  broker_connected: boolean;
  generated_at: string;
  pose: { local_map: Stored<LocalPose> | null; wgs84: Stored<WgsPose> | null };
  topics: Record<string, Stored>;
  rejected: Record<string, number>;
}

// mission_status.state values after which a mission no longer moves the rover.
export const FINISHED_STATES = ["completed", "failed", "cancelled"];

// superseded_by: the backend saw the rover run a newer mission while this one never got a
// final state (e.g. the sim was restarted). It is no longer active; its result is unknown.
// W09: shown when a mission command got no answer from the rover.
export const NO_ANSWER_HINT =
  "Rover bu komuta hiç yanıt vermedi. Rover/Fake Rover açık mı, rover_id ve broker adresi doğru mu? " +
  "Komut bekletilmez; sorun giderilince yeniden gönderin.";

// H1 (W14): the rover reports idle and has stopped mentioning this mission (it was
// restarted and forgot it). Not active any more; its result never came.
export const ORPHANED_HINT =
  "Rover boşta (idle) bildiriyor ve bu görevden artık söz etmiyor; yeniden başlamış olabilir. " +
  "Görevin sonucu gelmedi. Gerekirse görevi yeniden gönderin.";

export function isMissionActive(m: Mission): boolean {
  if (m.superseded_by || m.orphaned_after_s !== undefined) return false;
  return m.state === null || !FINISHED_STATES.includes(m.state);
}

export interface Mission {
  mission_id: string;
  command?: string;
  state: string | null;
  progress_percent?: number;
  detail?: string;
  error_code?: string | null;
  superseded_by?: string;
  // W09: backend note: the rover sent no mission_status for this many seconds
  // after the command (rover off, wrong rover_id or broker). Cleared by a late answer.
  no_answer_after_s?: number;
  // H1 (W14): backend note: rover idle this many seconds and silent about this mission.
  orphaned_after_s?: number;
  // Backend times (ISO, UTC): when this screen sent the command / the rover's last status.
  created_at?: string;
  updated_at?: string;
}

// One line of the event log (backend events.py, or made by the screen itself).
export type EventCategory = "link" | "command" | "mission" | "data" | "system";
export type EventLevel = "info" | "warn" | "error";

export interface GsEvent {
  id: string; // backend: "1", "2", ...; screen: "ui-1", "ui-2", ...
  time: string; // ISO 8601, UTC
  kind: string; // broker_lost, command_sent, mission_state, ...
  category: EventCategory;
  level: EventLevel;
  text: string; // Turkish, for the operator
  mission_id?: string;
  source?: string; // W14: fake / gazebo / physical / unknown (backend events only)
}

// Events on /ws
export type WsEvent =
  | { type: "snapshot"; snapshot: Snapshot; events?: GsEvent[] }
  | { type: "rover_message"; topic: string; message: Envelope }
  | { type: "command_sent"; topic: string; message: Envelope }
  | { type: "broker"; connected: boolean }
  | { type: "event"; event: GsEvent };

export interface Point {
  x: number;
  y: number;
}

// ---- Survey (mine-aware area scan). Field names from interfaces/schemas/. ----

export interface MapXY {
  x_m: number;
  y_m: number;
  z_m?: number;
}

export interface SurveyStatus {
  mission_id: string;
  state: string;
  phase: string; // created, mapping_boundary, surveying, replanning, completed, partial, failed, cancelled
  progress_percent: number;
  areas_m2: {
    requested: number;
    reachable: number;
    valid_scanned: number;
    degraded: number;
    unknown: number;
    unreachable: number;
  };
  suspected_hazard_count: number;
  detail: string;
  completion_code?: string | null;
  policy_version?: string;
}

export interface SurveyRoute {
  mission_id: string;
  route_revision: number;
  classification: string; // always "candidate_hazard_avoiding_route_not_safety_certification"
  points: MapXY[];
}

export interface GroundAnomaly {
  anomaly_id: string;
  position: MapXY;
  position_uncertainty_m: number;
  confidence: number; // 0..1
  detector_id: string;
  observation_count: number;
  classification: "suspected_hazard";
}

export interface GroundAnomalies {
  mission_id: string;
  anomalies: GroundAnomaly[];
}

// ---- AI detections (perception/detections 1.0.0). Field names from interfaces/schemas/. ----

export interface BBoxPx {
  center_x: number;
  center_y: number;
  width: number;
  height: number;
}

export interface Detection {
  class_id: string; // person, car, truck, backpack (harmless marker object), dog (when the model has it)
  confidence: number; // 0..1, the model publishes >= 0.40
  bbox_px: BBoxPx; // in the camera image, pixels
}

export interface DetectionsData {
  source: { sensor: string; frame_id: string; model_version: string; dataset_version: string };
  image: { width_px: number; height_px: number };
  detections: Detection[]; // an empty list is valid: nothing in view right now
}

// One received detections message and when it arrived (ms since 1970).
export interface DetectionFrame {
  receivedMs: number;
  data: DetectionsData;
}
