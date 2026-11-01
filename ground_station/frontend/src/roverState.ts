// Pure function: (old state, one /ws event) -> new state. No network, easy to test.
import type { LocalPose, Point, Snapshot, Stored, WsEvent } from "./types";

export const TRAIL_LENGTH = 300;
export const TRAIL_MIN_STEP_M = 0.05; // closer points are skipped (rover standing still)

export interface RoverView {
  snapshot: Snapshot | null;
  trail: Point[]; // last local_map positions, oldest first
}

export const emptyView: RoverView = { snapshot: null, trail: [] };

function addToTrail(trail: Point[], pose: LocalPose): Point[] {
  const point = { x: pose.pose.x_m, y: pose.pose.y_m };
  const last = trail[trail.length - 1];
  if (last && Math.hypot(point.x - last.x, point.y - last.y) < TRAIL_MIN_STEP_M) return trail;
  return [...trail, point].slice(-TRAIL_LENGTH);
}

export function applyEvent(view: RoverView, event: WsEvent, now: string): RoverView {
  if (event.type === "snapshot") {
    const local = event.snapshot.pose.local_map;
    const trail = local ? addToTrail(view.trail, local.message.data) : view.trail;
    return { snapshot: event.snapshot, trail };
  }
  if (!view.snapshot) return view; // nothing to update before the first snapshot
  const snap = view.snapshot;

  if (event.type === "broker") {
    return { ...view, snapshot: { ...snap, broker_connected: event.connected } };
  }
  if (event.type === "rover_message") {
    const entry: Stored = { message: event.message, received_at: now, stale: false };
    if (event.topic === "telemetry_pose") {
      const data = event.message.data as unknown as { coordinate_system: string };
      if (data.coordinate_system === "local_map") {
        const local = entry as unknown as Stored<LocalPose>;
        return {
          snapshot: { ...snap, pose: { ...snap.pose, local_map: local } },
          trail: addToTrail(view.trail, local.message.data),
        };
      }
      // WGS84 is stored separately and never mixed into the local map.
      return { ...view, snapshot: { ...snap, pose: { ...snap.pose, wgs84: entry } } };
    }
    return { ...view, snapshot: { ...snap, topics: { ...snap.topics, [event.topic]: entry } } };
  }
  return view; // command_sent: the mission list is refreshed from /api/missions
}
