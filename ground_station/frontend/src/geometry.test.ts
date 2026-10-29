import { describe, expect, it } from "vitest";
import { mapToScreen, screenToMap, yawToSvgDegrees } from "./geometry";

const view = { sizePx: 600, extentM: 15 };

describe("geometry", () => {
  it("puts the map origin in the middle of the SVG", () => {
    expect(mapToScreen({ x: 0, y: 0 }, view)).toEqual({ x: 300, y: 300 });
  });
  it("draws +y upwards (smaller SVG y)", () => {
    expect(mapToScreen({ x: 0, y: 15 }, view).y).toBe(0);
  });
  it("screenToMap undoes mapToScreen", () => {
    const p = { x: 4.5, y: -2 };
    const back = screenToMap(mapToScreen(p, view), view);
    expect(back.x).toBeCloseTo(p.x);
    expect(back.y).toBeCloseTo(p.y);
  });
  it("turns counter-clockwise yaw into clockwise SVG degrees", () => {
    expect(yawToSvgDegrees(Math.PI / 2)).toBeCloseTo(-90);
  });
});
