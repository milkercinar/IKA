import { describe, expect, it } from "vitest";
import { emptyTrack, hazardLevel, sortForList, trackHazards } from "./hazards";
import type { GroundAnomalies, GroundAnomaly } from "./types";

function point(id: string, confidence = 0.9, observation_count = 4): GroundAnomaly {
  return {
    anomaly_id: id, position: { x_m: 3, y_m: 2, z_m: 0 }, position_uncertainty_m: 0.3,
    confidence, detector_id: "ground_detector", observation_count, classification: "suspected_hazard",
  };
}

function list(mission_id: string, anomalies: GroundAnomaly[]): GroundAnomalies {
  return { mission_id, anomalies };
}

describe("suspected point memory", () => {
  it("adds new points in the order they first appear", () => {
    const t = trackHazards(emptyTrack, list("m1", [point("a"), point("b")]), 1000);
    expect(t.missionId).toBe("m1");
    expect(t.items.map((h) => h.anomaly.anomaly_id)).toEqual(["a", "b"]);
    expect(t.items[0]).toMatchObject({ firstSeenMs: 1000, lastSeenMs: 1000, revisions: 0, listed: true });
  });

  it("never deletes a point the rover stops listing; marks it dropped", () => {
    let t = trackHazards(emptyTrack, list("m1", [point("a"), point("b")]), 1000);
    t = trackHazards(t, list("m1", [point("b")]), 2000);
    expect(t.items).toHaveLength(2);
    expect(t.items[0].listed).toBe(false);
    expect(hazardLevel(t.items[0])).toBe("dropped");
    expect(t.items[0].lastSeenMs).toBe(1000); // last time the rover still listed it
  });

  it("counts a revision only when a visible value changes", () => {
    let t = trackHazards(emptyTrack, list("m1", [point("a", 0.5, 1)]), 1000);
    t = trackHazards(t, list("m1", [point("a", 0.5, 1)]), 2000); // same values again
    expect(t.items[0].revisions).toBe(0);
    t = trackHazards(t, list("m1", [point("a", 0.8, 3)]), 3000);
    expect(t.items[0].revisions).toBe(1);
    expect(t.items[0].anomaly.confidence).toBe(0.8);
    expect(t.items[0].firstSeenMs).toBe(1000);
    expect(t.items[0].lastSeenMs).toBe(3000);
  });

  it("brings a dropped point back when the rover lists it again", () => {
    let t = trackHazards(emptyTrack, list("m1", [point("a")]), 1000);
    t = trackHazards(t, list("m1", []), 2000);
    t = trackHazards(t, list("m1", [point("a")]), 3000);
    expect(t.items[0].listed).toBe(true);
  });

  it("a new survey mission starts a new list", () => {
    let t = trackHazards(emptyTrack, list("m1", [point("a")]), 1000);
    t = trackHazards(t, list("m2", [point("x")]), 2000);
    expect(t.items.map((h) => h.anomaly.anomaly_id)).toEqual(["x"]);
  });

  it("an older snapshot time after a reconnect does not move last seen back", () => {
    let t = trackHazards(emptyTrack, list("m1", [point("a")]), 5000);
    t = trackHazards(t, list("m1", [point("a")]), 4000);
    expect(t.items[0].lastSeenMs).toBe(5000);
  });

  it("lists sure points first, then uncertain, then dropped", () => {
    let t = trackHazards(emptyTrack, list("m1", [point("gone"), point("weak", 0.4, 1), point("sure")]), 1000);
    t = trackHazards(t, list("m1", [point("weak", 0.4, 1), point("sure")]), 2000);
    expect(sortForList(t.items).map((h) => h.anomaly.anomaly_id)).toEqual(["sure", "weak", "gone"]);
  });
});
