// The only file that calls the backend over HTTP. Paths start with /api and
// are forwarded by Vite to the backend (vite.config.ts).
import type { GatewayInfo } from "./gateway";
import type { HardwareStatus } from "./hardware";
import type { LiveMapInfo } from "./liveMap";
import type { Mission, Point } from "./types";
import type { VideoInfo } from "./video";
import type { Draft } from "./voice";

export class ApiError extends Error {}

async function call<T>(method: string, path: string, body?: unknown): Promise<T> {
  const response = await fetch(path, {
    method,
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const json = await response.json().catch(() => null);
  if (!response.ok) {
    // Backend errors look like {"detail": {"error": "BROKER_DISCONNECTED", ...}}
    const code = json?.detail?.error ?? `HTTP ${response.status}`;
    throw new ApiError(code);
  }
  return json as T;
}

export interface CommandAccepted {
  mission_id: string;
  message_id: string;
  topic: string;
}

export function getMissions(): Promise<Mission[]> {
  return call("GET", "/api/missions");
}

export function navigate(target: Point): Promise<CommandAccepted> {
  return call("POST", "/api/missions/navigate", {
    coordinate_system: "local_map",
    target: { x_m: target.x, y_m: target.y, yaw_rad: 0 },
  });
}

// Survey polygon in local_map metres; the backend adds mission_id and policy_version.
export function survey(boundary: Point[]): Promise<CommandAccepted> {
  return call("POST", "/api/missions/survey", {
    boundary: boundary.map((p) => ({ x_m: p.x, y_m: p.y })),
  });
}

export function stop(missionId: string): Promise<CommandAccepted> {
  return call("POST", `/api/missions/${encodeURIComponent(missionId)}/stop`, {
    reason: "operator_request",
  });
}

export function returnHome(): Promise<CommandAccepted> {
  return call("POST", "/api/missions/return_home", { reason: "operator_request" });
}

// Colored 3D cloud files the backend offers (the AI team's sample until the 3D transport is decided).
export interface CloudFile {
  name: string;
  label: string;
  size_bytes: number;
}

export interface CloudInfo {
  available: boolean;
  package?: string;
  simulated?: boolean;
  frame?: string;
  axes?: string;
  transport?: string;
  files: CloudFile[];
}

export function getCloud(): Promise<CloudInfo> {
  return call("GET", "/api/cloud");
}

export function cloudUrl(name: string): string {
  return `/api/cloud/${encodeURIComponent(name)}`;
}

// MQTT 1.2.0 live 3D map (liveMap.ts). `known` = message_id the screen already has:
// then the answer has no points (points_b64 null), only the facts (age, counts).
export function getLiveMap(known?: string | null): Promise<LiveMapInfo> {
  return call("GET", known ? `/api/map/live?known=${encodeURIComponent(known)}` : "/api/map/live");
}

// Hardware delivery status, read from config/hardware/bom.yaml by the backend.
export function getHardware(): Promise<HardwareStatus> {
  return call("GET", "/api/hardware");
}

// Where the front-camera video can be watched (W08). Only the address: the
// video itself comes straight from MediaMTX over WebRTC, never via the backend.
export function getVideo(): Promise<VideoInfo> {
  return call("GET", "/api/video");
}

// W10: which Gateway endpoint the backend uses (never the password).
export function getGateway(): Promise<GatewayInfo> {
  return call("GET", "/api/gateway");
}

// W08: operator request -> draft (sends nothing) -> approve (sends once) / reject.
export function createDraft(text: string, source: "voice" | "typed"): Promise<Draft> {
  return call("POST", "/api/drafts", { text, source });
}

export function approveDraft(draftId: string): Promise<CommandAccepted & { draft_id: string; action: string }> {
  return call("POST", `/api/drafts/${encodeURIComponent(draftId)}/approve`);
}

export function rejectDraft(draftId: string): Promise<{ draft_id: string; decision: string }> {
  return call("POST", `/api/drafts/${encodeURIComponent(draftId)}/reject`);
}
