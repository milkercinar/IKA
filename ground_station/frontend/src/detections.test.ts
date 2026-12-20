import { describe, expect, it } from "vitest";
import {
  addFrame, bearingRad, cameraOverlay, CAMERA_FORWARD_M, classInfo,
  itemLabel, CONFIRM_FRAMES, detectionView, DETECTIONS_STALE_MS, RAY_M,
} from "./detections";
import type { DetectionFrame, LocalPose } from "./types";

const box = { center_x: 640, center_y: 360, width: 80, height: 200 };

function frame(receivedMs: number, ...classes: string[]): DetectionFrame {
  return {
    receivedMs,
    data: {
      source: { sensor: "camera_front", frame_id: "camera_front_optical_frame", model_version: "m", dataset_version: "d" },
      image: { width_px: 1280, height_px: 720 },
      detections: classes.map((c) => ({ class_id: c, confidence: 0.9, bbox_px: box })),
    },
  };
}

describe("classInfo", () => {
  it("calls backpack a backpack (marker kind), never a mine or hazard", () => {
    const info = classInfo("backpack");
    expect(info).toEqual({ label: "Sırt çantası", kind: "marker" });
    expect(info.label.toLowerCase()).not.toMatch(/mayın|tehlike/);
  });
  it("adds the test-marker note only in a simulated run", () => {
    expect(itemLabel(classInfo("backpack"), true)).toBe("Sırt çantası (test işaret nesnesi)");
    expect(itemLabel(classInfo("backpack"), false)).toBe("Sırt çantası");
    expect(itemLabel(classInfo("person"), true)).toBe("İnsan");
  });
  it("shows an unknown class by its id instead of hiding it", () => {
    expect(classInfo("cat").label).toBe("cat (tanımsız sınıf)");
    expect(classInfo("cat").kind).toBe("unknown");
  });
  it("calls dog Köpek, an animal, with no test note (GS-DOG-LABEL-001)", () => {
    expect(classInfo("dog")).toEqual({ label: "Köpek", kind: "animal" });
    expect(itemLabel(classInfo("dog"), true)).toBe("Köpek");
  });
});

describe("addFrame", () => {
  it("keeps only the last frames needed for confirmation", () => {
    let frames: DetectionFrame[] = [];
    for (let i = 0; i < 5; i++) frames = addFrame(frames, frame(i, "person"));
    expect(frames).toHaveLength(CONFIRM_FRAMES);
    expect(frames[0].receivedMs).toBe(2);
  });
});

describe("detectionView", () => {
  it("says none before the first message", () => {
    expect(detectionView([], 0).state).toBe("none");
  });
  it("an empty list means nothing in view right now", () => {
    expect(detectionView([frame(0)], 100).state).toBe("empty");
  });
  it("a stream that stopped is stale, old objects are not shown", () => {
    const view = detectionView([frame(0, "person")], DETECTIONS_STALE_MS + 1);
    expect(view.state).toBe("stale");
    expect(view.items).toEqual([]);
  });
  it("a single-frame object stays unconfirmed (one-frame false alarm)", () => {
    const view = detectionView([frame(0), frame(1), frame(2, "truck")], 3);
    expect(view.state).toBe("objects");
    expect(view.items[0]).toMatchObject({ classId: "truck", confirmed: false });
  });
  it("an object seen in 2 of the last 3 frames is confirmed", () => {
    const view = detectionView([frame(0, "person"), frame(1), frame(2, "person", "backpack")], 3);
    const byClass = Object.fromEntries(view.items.map((i) => [i.classId, i.confirmed]));
    expect(byClass).toEqual({ person: true, backpack: false });
    expect(view.items[0].classId).toBe("person"); // confirmed first
  });
});

describe("camera directions on the map", () => {
  const at = (x: number) => ({ center_x: x, center_y: 360, width: 80, height: 200 });

  it("a box in the image centre is straight ahead", () => {
    expect(bearingRad(at(640), 1280)).toBeCloseTo(0);
  });
  it("the image edges are half the 90° field of view; left is +", () => {
    expect(bearingRad(at(0), 1280)).toBeCloseTo(Math.PI / 4);
    expect(bearingRad(at(1280), 1280)).toBeCloseTo(-Math.PI / 4);
  });

  function pose(x: number, y: number, yaw: number): LocalPose {
    return { coordinate_system: "local_map", frame_id: "map", pose: { x_m: x, y_m: y, z_m: 0, yaw_rad: yaw }, linear_speed_mps: 0 };
  }

  it("draws nothing without a rover position or when the stream stopped", () => {
    const live = detectionView([frame(0, "person")], 0);
    expect(cameraOverlay(live, null)).toBeNull();
    const stale = detectionView([frame(0, "person")], DETECTIONS_STALE_MS + 1);
    expect(cameraOverlay(stale, pose(0, 0, 0))).toBeNull();
  });

  it("an empty view still shows the field of view, with no rays", () => {
    const o = cameraOverlay(detectionView([frame(0)], 0), pose(0, 0, 0))!;
    expect(o.rays).toEqual([]);
    expect(o.fov[0]).toEqual({ x: CAMERA_FORWARD_M, y: 0 }); // camera sits in front of the rover centre
  });

  it("turns the ray with the rover's heading", () => {
    const view = detectionView([frame(0, "person")], 0); // box in the image centre
    const o = cameraOverlay(view, pose(1, 1, Math.PI / 2))!; // rover looks along +y
    const ray = o.rays[0];
    expect(ray.kind).toBe("person");
    expect(ray.from.x).toBeCloseTo(1);
    expect(ray.from.y).toBeCloseTo(1 + CAMERA_FORWARD_M);
    expect(ray.to.x).toBeCloseTo(1);
    expect(ray.to.y).toBeCloseTo(1 + CAMERA_FORWARD_M + RAY_M);
  });
});
