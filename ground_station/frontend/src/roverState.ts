// Pure function: (old state, one /ws event) -> new state. No network, easy to test.
import { addFrame } from "./detections";
import { addEvent, EVENT_LIMIT } from "./events";
import { emptyTrack, trackHazards, type HazardTrack } from "./hazards";
import type { DetectionFrame, DetectionsData, GroundAnomalies, GsEvent, LocalPose, Point, Snapshot, Stored, WgsPose, WsEvent } from "./types";

export const TRAIL_LENGTH = 300;
export const TRAIL_MIN_STEP_M = 0.05; // closer points are skipped (rover standing still)
export const PATH_LENGTH = 5000; // enough for a Fake Rover survey of a few hundred m2

// Where the rover drove while one mission was active (pose.mission_id).
// The survey layer draws it as "passed over", an estimate, not the scanned area.
export interface MissionPath {
  missionId: string | null;
  points: Point[];
}

export interface RoverView {
  snapshot: Snapshot | null;
  trail: Point[]; // last local_map positions, oldest first
  path: MissionPath;
  detections: DetectionFrame[]; // last few perception/detections messages, oldest first
  events: GsEvent[]; // backend event log, oldest first
  hazards: HazardTrack; // every suspected point of the current survey, also the ones the rover dropped
}

export const emptyView: RoverView = {
  snapshot: null, trail: [], path: { missionId: null, points: [] }, detections: [], events: [], hazards: emptyTrack,
};

function addToTrail(trail: Point[], pose: LocalPose, max = TRAIL_LENGTH): Point[] {
  const point = { x: pose.pose.x_m, y: pose.pose.y_m };
  const last = trail[trail.length - 1];
  if (last && Math.hypot(point.x - last.x, point.y - last.y) < TRAIL_MIN_STEP_M) return trail;
  return [...trail, point].slice(-max);
}

// A new mission id starts a new path; poses without a mission leave the path as it is.
function addToPath(path: MissionPath, pose: LocalPose): MissionPath {
  const id = pose.mission_id ?? null;
  if (id === null) return path;
  if (id !== path.missionId) return { missionId: id, points: [{ x: pose.pose.x_m, y: pose.pose.y_m }] };
  const points = addToTrail(path.points, pose, PATH_LENGTH);
  return points === path.points ? path : { missionId: id, points };
}

export function applyEvent(view: RoverView, event: WsEvent, now: string): RoverView {
  if (event.type === "snapshot") {
    const local = event.snapshot.pose.local_map;
    const trail = local ? addToTrail(view.trail, local.message.data) : view.trail;
    const path = local ? addToPath(view.path, local.message.data) : view.path;
    // After a (re)connect only the newest detections message is known; confirmation starts again.
    const det = event.snapshot.topics.perception_detections as unknown as Stored<DetectionsData> | undefined;
    const detections = det ? [{ receivedMs: Date.parse(det.received_at), data: det.message.data }] : [];
    // The backend sends its whole recent event list with every snapshot, so after a
    // reconnect the list is complete again (events from the gap are in it too).
    const events = (event.events ?? []).slice(-EVENT_LIMIT);
    // The point list is kept across a reconnect (same mission); the newest list is merged in.
    const found = event.snapshot.topics.perception_ground_anomalies as unknown as Stored<GroundAnomalies> | undefined;
    const hazards = found ? trackHazards(view.hazards, found.message.data, Date.parse(found.received_at)) : view.hazards;
    return { snapshot: event.snapshot, trail, path, detections, events, hazards };
  }
  if (event.type === "event") {
    return { ...view, events: addEvent(view.events, event.event) };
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
          path: addToPath(view.path, local.message.data),
          detections: view.detections,
          events: view.events,
          hazards: view.hazards,
        };
      }
      // WGS84 is stored separately and never mixed into the local map.
      const wgs = entry as unknown as Stored<WgsPose>;
      return { ...view, snapshot: { ...snap, pose: { ...snap.pose, wgs84: wgs } } };
    }
    const next = { ...view, snapshot: { ...snap, topics: { ...snap.topics, [event.topic]: entry } } };
    if (event.topic === "perception_detections") {
      const data = event.message.data as unknown as DetectionsData;
      next.detections = addFrame(view.detections, { receivedMs: Date.parse(now), data });
    }
    if (event.topic === "perception_ground_anomalies") {
      next.hazards = trackHazards(view.hazards, event.message.data as unknown as GroundAnomalies, Date.parse(now));
    }
    return next;
  }
  return view; // command_sent: the mission list is refreshed from /api/missions
}
