import { describe, expect, it } from "vitest";
import { boxToSvg, mapToScreen, mapViewBox, screenToMap, yawToSvgDegrees } from "./geometry";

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
  it("a square box keeps the old 0..600 viewBox", () => {
    expect(mapViewBox(600, 1)).toEqual({ x: 0, y: 0, w: 600, h: 600 });
  });
  it("a wide box shows more metres left and right, the centre stays the origin", () => {
    const vb = mapViewBox(600, 2);
    expect(vb).toEqual({ x: -300, y: 0, w: 1200, h: 600 });
    // the middle of the box is still map (0, 0)
    const mid = screenToMap(boxToSvg(0.5, 0.5, vb), view);
    expect(mid.x).toBeCloseTo(0);
    expect(mid.y).toBeCloseTo(0);
    // the right edge is 2 * 15 m = 30 m away (the box is twice as wide)
    expect(screenToMap(boxToSvg(1, 0.5, vb), view).x).toBeCloseTo(30);
    // top edge is still +15 m
    expect(screenToMap(boxToSvg(0.5, 0, vb), view).y).toBeCloseTo(15);
  });
  it("a tall box grows up and down; bad sizes fall back to a square", () => {
    expect(mapViewBox(600, 0.5)).toEqual({ x: 0, y: -300, w: 600, h: 1200 });
    expect(mapViewBox(600, 0)).toEqual({ x: 0, y: 0, w: 600, h: 600 });
    expect(mapViewBox(600, Number.NaN).w).toBe(600);
  });
});
