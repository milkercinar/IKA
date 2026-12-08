import { describe, expect, it } from "vitest";
import { applyEvent, emptyView, TRAIL_LENGTH } from "./roverState";
import type { Envelope, Snapshot, WsEvent } from "./types";

const NOW = "2026-10-29T12:00:00.000Z";

function snapshot(): Snapshot {
  return {
    rover_id: "ika-dev-test",
    contract_version: "1.1.0",
    broker_connected: true,
    generated_at: NOW,
    pose: { local_map: null, wgs84: null },
    topics: {},
    rejected: {},
  };
}

function envelope(data: Record<string, unknown>): Envelope {
  return { schema_version: "1.0.0", message_id: crypto.randomUUID(), rover_id: "ika-dev-test", timestamp: NOW, data };
}

function localPose(x: number, y: number): WsEvent {
  return {
    type: "rover_message",
    topic: "telemetry_pose",
    message: envelope({
      coordinate_system: "local_map", frame_id: "map",
      pose: { x_m: x, y_m: y, z_m: 0, yaw_rad: 0 }, linear_speed_mps: 0.5,
    }),
  };
}

const start = applyEvent(emptyView, { type: "snapshot", snapshot: snapshot() }, NOW);

describe("applyEvent", () => {
  it("ignores live messages before the first snapshot", () => {
    expect(applyEvent(emptyView, localPose(1, 1), NOW)).toBe(emptyView);
  });
  it("stores a local_map pose and extends the trail", () => {
    const v = applyEvent(start, localPose(1, 2), NOW);
    expect(v.snapshot?.pose.local_map?.message.data.pose.x_m).toBe(1);
    expect(v.trail).toEqual([{ x: 1, y: 2 }]);
  });
  it("keeps a WGS84 pose separate and out of the local trail", () => {
    const wgs: WsEvent = {
      type: "rover_message",
      topic: "telemetry_pose",
      message: envelope({ coordinate_system: "wgs84", pose: { latitude_deg: 41, longitude_deg: 29 }, linear_speed_mps: 0 }),
    };
    const v = applyEvent(start, wgs, NOW);
    expect(v.snapshot?.pose.wgs84).not.toBeNull();
    expect(v.snapshot?.pose.local_map).toBeNull();
    expect(v.trail).toEqual([]);
  });
  it("updates broker status", () => {
    const v = applyEvent(start, { type: "broker", connected: false }, NOW);
    expect(v.snapshot?.broker_connected).toBe(false);
  });
  it("does not grow the trail while the rover stands still", () => {
    let v = applyEvent(start, localPose(1, 2), NOW);
    v = applyEvent(v, localPose(1.01, 2), NOW);
    expect(v.trail).toHaveLength(1);
    expect(v.snapshot?.pose.local_map?.message.data.pose.x_m).toBe(1.01); // pose still updates
  });
  it("limits the trail length", () => {
    let v = start;
    for (let i = 0; i < TRAIL_LENGTH + 10; i++) v = applyEvent(v, localPose(i, 0), NOW);
    expect(v.trail).toHaveLength(TRAIL_LENGTH);
    expect(v.trail[0].x).toBe(10);
  });
});

describe("mission path", () => {
  function poseWithMission(x: number, y: number, missionId: string | null): WsEvent {
    const event = localPose(x, y) as Extract<WsEvent, { type: "rover_message" }>;
    (event.message.data as Record<string, unknown>).mission_id = missionId;
    return event;
  }

  it("collects poses of one mission and starts over for a new mission", () => {
    let v = applyEvent(start, poseWithMission(0, 0, "s1"), NOW);
    v = applyEvent(v, poseWithMission(1, 0, "s1"), NOW);
    v = applyEvent(v, poseWithMission(1, 0, null), NOW); // mission over: path is kept
    expect(v.path).toEqual({ missionId: "s1", points: [{ x: 0, y: 0 }, { x: 1, y: 0 }] });
    v = applyEvent(v, poseWithMission(5, 5, "s2"), NOW);
    expect(v.path).toEqual({ missionId: "s2", points: [{ x: 5, y: 5 }] });
  });

  it("keeps the last detections messages for the confirmation rule", () => {
    const det = (classes: string[]): WsEvent => ({
      type: "rover_message",
      topic: "perception_detections",
      message: envelope({
        source: { sensor: "camera_front", frame_id: "camera_front_optical_frame", model_version: "m", dataset_version: "d" },
        image: { width_px: 1280, height_px: 720 },
        detections: classes.map((c) => ({ class_id: c, confidence: 0.9, bbox_px: { center_x: 1, center_y: 1, width: 1, height: 1 } })),
      }),
    });
    let v = start;
    for (let i = 0; i < 4; i++) v = applyEvent(v, det(i === 3 ? [] : ["person"]), NOW);
    expect(v.detections).toHaveLength(3);
    expect(v.detections[2].data.detections).toEqual([]);
    expect(v.detections[2].receivedMs).toBe(Date.parse(NOW));
    expect(v.snapshot?.topics.perception_detections).toBeDefined();
  });
});

describe("event log in the rover view", () => {
  const e1 = { id: "1", time: NOW, kind: "broker_lost", category: "link" as const, level: "error" as const, text: "koptu" };
  const e2 = { ...e1, id: "2", kind: "broker_back", level: "info" as const, text: "geri geldi" };

  it("takes the event list from the snapshot and adds live events", () => {
    const view = applyEvent(emptyView, { type: "snapshot", snapshot: snapshot(), events: [e1] }, NOW);
    const next = applyEvent(view, { type: "event", event: e2 }, NOW);
    expect(next.events.map((e) => e.id)).toEqual(["1", "2"]);
    expect(applyEvent(next, { type: "event", event: e2 }, NOW).events).toHaveLength(2);
  });

  it("after a reconnect the new snapshot's list replaces the old one", () => {
    const before = applyEvent(start, { type: "event", event: e1 }, NOW);
    const after = applyEvent(before, { type: "snapshot", snapshot: snapshot(), events: [e1, e2] }, NOW);
    expect(after.events.map((e) => e.id)).toEqual(["1", "2"]);
  });

  it("keeps the event list when a pose arrives", () => {
    const view = applyEvent(emptyView, { type: "snapshot", snapshot: snapshot(), events: [e1] }, NOW);
    expect(applyEvent(view, localPose(1, 1), NOW).events).toHaveLength(1);
  });

  it("remembers suspected points across messages and after a reconnect snapshot", () => {
    const point = (id: string) => ({
      anomaly_id: id, position: { x_m: 1, y_m: 2, z_m: 0 }, position_uncertainty_m: 0.3, confidence: 0.7,
      detector_id: "d", observation_count: 3, classification: "suspected_hazard",
    });
    const anomalies = (...ids: string[]): WsEvent => ({
      type: "rover_message",
      topic: "perception_ground_anomalies",
      message: envelope({ mission_id: "s1", coordinate_system: "local_map", frame_id: "map", anomalies: ids.map(point) }),
    });
    let v = applyEvent(start, anomalies("a", "b"), NOW);
    v = applyEvent(v, anomalies("b"), NOW);
    expect(v.hazards.items.map((h) => [h.anomaly.anomaly_id, h.listed])).toEqual([["a", false], ["b", true]]);
    // Reconnect: the snapshot carries only the newest list; "a" must not disappear.
    const latest = (anomalies("b") as { message: Envelope }).message;
    const snap = snapshot();
    snap.topics.perception_ground_anomalies = { message: latest, received_at: NOW };
    v = applyEvent(v, { type: "snapshot", snapshot: snap }, NOW);
    expect(v.hazards.items).toHaveLength(2);
  });
});
