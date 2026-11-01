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

export interface Snapshot {
  rover_id: string;
  contract_version: string;
  broker_connected: boolean;
  generated_at: string;
  pose: { local_map: Stored<LocalPose> | null; wgs84: Stored | null };
  topics: Record<string, Stored>;
  rejected: Record<string, number>;
}

// mission_status.state values after which a mission no longer moves the rover.
export const FINISHED_STATES = ["completed", "failed", "cancelled"];

export function isMissionActive(m: Mission): boolean {
  return m.state === null || !FINISHED_STATES.includes(m.state);
}

export interface Mission {
  mission_id: string;
  command?: string;
  state: string | null;
  progress_percent?: number;
  detail?: string;
  error_code?: string | null;
}

// Events on /ws
export type WsEvent =
  | { type: "snapshot"; snapshot: Snapshot }
  | { type: "rover_message"; topic: string; message: Envelope }
  | { type: "command_sent"; topic: string; message: Envelope }
  | { type: "broker"; connected: boolean };

export interface Point {
  x: number;
  y: number;
}
