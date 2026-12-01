import { describe, expect, it } from "vitest";
import { circle, lift, overlayLines, type Overlay } from "./scene3d";
import type { TrackedHazard } from "./hazards";
import type { GroundAnomaly } from "./types";

const empty: Overlay = {
  boundary: [], draft: [], passed: [], route: [], trail: [], sentTarget: null, picked: null,
  hazards: [], selectedHazard: null, camera: null,
};
const square = [{ x: 0, y: 0 }, { x: 6, y: 0 }, { x: 6, y: 4 }, { x: 0, y: 4 }];

function hazard(confidence: number, observations: number, listed = true): TrackedHazard {
  const anomaly: GroundAnomaly = {
    anomaly_id: `a${confidence}`, position: { x_m: 3, y_m: 2 }, position_uncertainty_m: 0.5,
    confidence, detector_id: "d", observation_count: observations, classification: "suspected_hazard",
  };
  return { anomaly, firstSeenMs: 0, lastSeenMs: 0, revisions: 0, listed };
}

describe("3D layers from the 2D map data", () => {
  it("draws nothing when there is nothing on the map", () => {
    expect(overlayLines(empty)).toEqual([]);
  });

  it("closes the survey area and keeps the same x, y as the 2D map", () => {
    const [area] = overlayLines({ ...empty, boundary: square });
    expect(area.key).toBe("area");
    expect(area.positions).toHaveLength(5 * 3); // 4 corners + back to the first
    expect(area.positions.slice(0, 3)).toEqual([0, 0, 0.05]);
    expect(area.positions.slice(-3)).toEqual([0, 0, 0.05]);
    expect(area.positions.slice(6, 8)).toEqual([6, 4]);
  });

  it("draws the route dashed and above the area", () => {
    const lines = overlayLines({ ...empty, boundary: square, route: square.slice(0, 2) });
    const area = lines.find((l) => l.key === "area")!;
    const route = lines.find((l) => l.key === "route")!;
    expect(route.dashed).toBe(true);
    expect(route.positions[2]).toBeGreaterThan(area.positions[2]);
  });

  it("skips a route with a single point", () => {
    expect(overlayLines({ ...empty, route: [{ x: 1, y: 1 }] })).toEqual([]);
  });

  it("colours suspicious points like the 2D map (sure = red, uncertain = dashed amber)", () => {
    const lines = overlayLines({ ...empty, hazards: [hazard(0.9, 4), hazard(0.4, 1)] });
    const sure = lines.find((l) => l.key === "hz-a0.9")!;
    const unsure = lines.find((l) => l.key === "hz-a0.4")!;
    expect(sure.color).toBe(0xff4d5e);
    expect(sure.dashed).toBe(false);
    expect(unsure.dashed).toBe(true);
  });

  it("keeps a point the rover dropped, grey and dashed", () => {
    const [ring] = overlayLines({ ...empty, hazards: [hazard(0.9, 4, false)] });
    expect(ring.color).toBe(0x8796a8);
    expect(ring.dashed).toBe(true);
  });

  it("adds a white ring and a pole to the point picked in the list", () => {
    const keys = overlayLines({ ...empty, hazards: [hazard(0.9, 4)], selectedHazard: "a0.9" }).map((l) => l.key);
    expect(keys).toContain("hz-a0.9-sel");
    expect(keys).toContain("hz-a0.9-pole");
  });

  it("draws the camera view edges and one ray per object, unconfirmed ones dashed", () => {
    const cam = { x: 0, y: 0 };
    const lines = overlayLines({
      ...empty,
      camera: {
        fov: [cam, { x: 5, y: 5 }, { x: 5, y: -5 }],
        rays: [{ from: cam, to: { x: 8, y: 0 }, label: "İnsan", kind: "person", confirmed: false }],
      },
    });
    expect(lines.map((l) => l.key)).toEqual(["fov-left", "fov-right", "ray-0"]);
    expect(lines[2].color).toBe(0xff8a3d);
    expect(lines[2].dashed).toBe(true);
  });

  it("marks a sent target with a ring and a pole", () => {
    const keys = overlayLines({ ...empty, sentTarget: { x: 5, y: 3 } }).map((l) => l.key);
    expect(keys).toEqual(["sent-ring", "sent-pole"]);
  });

  it("lift and circle helpers", () => {
    expect(lift([{ x: 1, y: 2 }], 0.5)).toEqual([1, 2, 0.5]);
    const ring = circle({ x: 0, y: 0 }, 2, 0, 4);
    expect(ring).toHaveLength(5 * 3);
    expect(ring[0]).toBeCloseTo(2);
  });
});
