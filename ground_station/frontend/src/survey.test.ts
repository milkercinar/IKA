import { describe, expect, it } from "vitest";
import { anomalyLevel, cornerFrom3D, drawHint, polygonArea, polygonProblem, selfCrosses, surveyLayers } from "./survey";
import type { GroundAnomaly, Snapshot } from "./types";

const SQUARE = [{ x: 0, y: 0 }, { x: 6, y: 0 }, { x: 6, y: 4 }, { x: 0, y: 4 }];
const BOW_TIE = [{ x: 0, y: 0 }, { x: 6, y: 4 }, { x: 6, y: 0 }, { x: 0, y: 4 }];

function anomaly(observation_count: number, confidence: number): GroundAnomaly {
  return {
    anomaly_id: "anomaly-0001", position: { x_m: 3, y_m: 2, z_m: 0 }, position_uncertainty_m: 0.3,
    confidence, detector_id: "fake", observation_count, classification: "suspected_hazard",
  };
}

function stored(data: Record<string, unknown>, stale = false) {
  return {
    message: { schema_version: "1.0.0", message_id: "m", rover_id: "r", timestamp: "t", data },
    received_at: "t",
    stale,
  };
}

function snapshotWith(topics: Snapshot["topics"]): Snapshot {
  return {
    rover_id: "r", contract_version: "1.1.0", broker_connected: true, generated_at: "t",
    pose: { local_map: null, wgs84: null }, topics, rejected: {},
  };
}

const status = (mission_id: string) => stored({
  mission_id, state: "running", phase: "surveying", progress_percent: 40, suspected_hazard_count: 1, detail: "",
  areas_m2: { requested: 24, reachable: 24, valid_scanned: 10, degraded: 0, unknown: 14, unreachable: 0 },
});
const route = (mission_id: string) => stored({
  mission_id, coordinate_system: "local_map", frame_id: "map", route_revision: 2,
  classification: "candidate_hazard_avoiding_route_not_safety_certification",
  points: [{ x_m: 0, y_m: 0 }, { x_m: 6, y_m: 0 }],
});
const found = (mission_id: string) => stored({
  mission_id, coordinate_system: "local_map", frame_id: "map", anomalies: [anomaly(5, 0.95)],
});

describe("drawn polygon", () => {
  it("computes the area in m2", () => {
    expect(polygonArea(SQUARE)).toBe(24);
  });
  it("finds a bow tie", () => {
    expect(selfCrosses(SQUARE)).toBe(false);
    expect(selfCrosses(BOW_TIE)).toBe(true);
  });
  it("explains why a polygon cannot be sent", () => {
    expect(polygonProblem(SQUARE.slice(0, 2))).toBe("En az 3 köşe gerekli");
    expect(polygonProblem(BOW_TIE)).toBe("Kenarlar birbirini kesiyor");
    expect(polygonProblem([{ x: 0, y: 0 }, { x: 1, y: 0 }, { x: 2, y: 0 }])).toBe("Alan 1 m²'den küçük");
    expect(polygonProblem(SQUARE)).toBeNull();
  });
});

describe("suspicious points", () => {
  it("draws a point as uncertain until it is seen often and confidently", () => {
    expect(anomalyLevel(anomaly(1, 0.55))).toBe("uncertain");
    expect(anomalyLevel(anomaly(5, 0.6))).toBe("uncertain");
    expect(anomalyLevel(anomaly(3, 0.85))).toBe("suspected");
  });
});

describe("surveyLayers", () => {
  it("is empty before any survey", () => {
    const layers = surveyLayers(snapshotWith({}));
    expect(layers.status).toBeNull();
    expect(layers.route).toEqual([]);
    expect(layers.anomalies).toEqual([]);
  });
  it("shows route and points of the mission in survey_status", () => {
    const layers = surveyLayers(snapshotWith({
      mission_survey_status: status("s1"), navigation_survey_route: route("s1"), perception_ground_anomalies: found("s1"),
    }));
    expect(layers.missionId).toBe("s1");
    expect(layers.route).toEqual([{ x: 0, y: 0 }, { x: 6, y: 0 }]);
    expect(layers.routeRevision).toBe(2);
    expect(layers.anomalies).toHaveLength(1);
  });
  it("hides layers left over from an older mission", () => {
    const layers = surveyLayers(snapshotWith({
      mission_survey_status: status("s2"), navigation_survey_route: route("s1"), perception_ground_anomalies: found("s1"),
    }));
    expect(layers.route).toEqual([]);
    expect(layers.anomalies).toEqual([]);
  });
  it("marks the layers stale when survey_status is stale", () => {
    expect(surveyLayers(snapshotWith({ mission_survey_status: status("s1") })).stale).toBe(false);
    expect(surveyLayers(snapshotWith({ mission_survey_status: { ...status("s1"), stale: true } })).stale).toBe(true);
  });
});

describe("drawing the area in 3D (GS-AREA-3D-001)", () => {
  it("drops the height and rounds to 0.1 m like a 2D map click", () => {
    expect(cornerFrom3D([3.14159, -2.06, 1.7])).toEqual({ x: 3.1, y: -2.1 });
    expect(cornerFrom3D([0.04, 0, 0])).toEqual({ x: 0, y: 0 });
  });

  it("tells what is missing, and that drawing sends nothing", () => {
    expect(drawHint([])).toMatch(/tıkla/);
    expect(drawHint(SQUARE.slice(0, 2))).toBe("En az 3 köşe gerekli.");
    expect(drawHint(BOW_TIE)).toBe("Kenarlar birbirini kesiyor.");
    expect(drawHint(SQUARE)).toMatch(/Alan hazır/);
    expect(drawHint(SQUARE)).toMatch(/göndermez/);
  });
});
