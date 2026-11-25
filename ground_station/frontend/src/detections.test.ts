import { describe, expect, it } from "vitest";
import { addFrame, classInfo, CONFIRM_FRAMES, detectionView, DETECTIONS_STALE_MS } from "./detections";
import type { DetectionFrame } from "./types";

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
  it("calls backpack a marker object, never a mine or hazard", () => {
    const info = classInfo("backpack");
    expect(info).toEqual({ label: "İşaret nesnesi", kind: "marker" });
    expect(info.label.toLowerCase()).not.toMatch(/mayın|tehlike/);
  });
  it("shows an unknown class by its id instead of hiding it", () => {
    expect(classInfo("dog").label).toBe("dog (tanımsız sınıf)");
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
