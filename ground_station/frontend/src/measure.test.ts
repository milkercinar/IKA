import { describe, expect, it } from "vitest";
import {
  dist3, distFlat, fmtM, fmtM2, pathLength, pickPoint, polygonArea, rayGround, readout, selfIntersects,
  type MeasurePoint, type Vec3,
} from "./measure";

const on = (p: Vec3): MeasurePoint => ({ p, onCloud: true });

describe("3D measuring: distances", () => {
  it("measures a 3-4-5 triangle side and leaves height out of the flat length", () => {
    expect(dist3([0, 0, 0], [3, 4, 0])).toBe(5);
    expect(dist3([0, 0, 0], [0, 3, 4])).toBe(5);
    expect(distFlat([0, 0, 0], [0, 3, 4])).toBe(3);
  });

  it("adds the pieces of a path, and closes it when asked", () => {
    const ps: Vec3[] = [[0, 0, 0], [4, 0, 0], [4, 3, 0]];
    expect(pathLength(ps)).toBe(7);
    expect(pathLength(ps, true)).toBe(12);
    expect(pathLength([[0, 0, 0]])).toBe(0);
  });
});

describe("3D measuring: area seen from above", () => {
  it("gives 6 x 4 = 24 m² for a rectangle, in either corner order", () => {
    const rect: Vec3[] = [[0, 0, 0], [6, 0, 0], [6, 4, 0], [0, 4, 0]];
    expect(polygonArea(rect)).toBe(24);
    expect(polygonArea([...rect].reverse())).toBe(24);
  });

  it("ignores height: a tilted rectangle has its top-view area", () => {
    expect(polygonArea([[0, 0, 0], [6, 0, 2], [6, 4, 2], [0, 4, 0]])).toBe(24);
  });

  it("is 0 with fewer than 3 corners", () => {
    expect(polygonArea([[0, 0, 0], [5, 5, 0]])).toBe(0);
  });

  it("spots a bow-tie (edges crossing) and accepts a normal shape", () => {
    expect(selfIntersects([[0, 0, 0], [4, 4, 0], [4, 0, 0], [0, 4, 0]])).toBe(true);
    expect(selfIntersects([[0, 0, 0], [4, 0, 0], [4, 4, 0], [0, 4, 0]])).toBe(false);
    expect(selfIntersects([[0, 0, 0], [4, 0, 0], [2, 3, 0]])).toBe(false);
  });
});

describe("3D measuring: Turkish text", () => {
  it("writes metres with a decimal comma", () => {
    expect(fmtM(0.854)).toBe("0,85 m");
    expect(fmtM(12.4)).toBe("12,40 m");
    expect(fmtM(135.24)).toBe("135,2 m");
    expect(fmtM2(3.254)).toBe("3,25 m²");
    expect(fmtM2(48.64)).toBe("48,6 m²");
    expect(fmtM2(1250.4)).toBe("1.250 m²");
  });

  it("tells the operator what to click next", () => {
    expect(readout("distance", []).hint).toBe("Haritada ilk noktaya tıkla.");
    expect(readout("distance", [on([0, 0, 0])]).hint).toBe("İkinci noktaya tıkla.");
    expect(readout("area", [on([0, 0, 0])]).hint).toContain("2 köşe daha");
  });

  it("shows total, flat length and height difference for a distance", () => {
    const r = readout("distance", [on([0, 0, 1]), on([3, 4, 1]), on([3, 4, 0.5])]);
    expect(r.rows).toEqual([
      { label: "Toplam", value: "5,50 m" },
      { label: "Son parça", value: "0,50 m" },
      { label: "Yatay (üstten)", value: "5,00 m" },
      { label: "Yükseklik farkı", value: "−0,50 m" },
    ]);
  });

  it("shows area, perimeter and corners for an area; warns on crossing edges and ground points", () => {
    const r = readout("area", [on([0, 0, 0]), on([6, 0, 0]), on([6, 4, 0]), { p: [0, 4, 0], onCloud: false }]);
    expect(r.rows[0]).toEqual({ label: "Alan (üstten)", value: "24,0 m²" });
    expect(r.rows[1]).toEqual({ label: "Çevre (üstten)", value: "20,00 m" });
    expect(r.hint).toContain("z = 0 zeminine");
    const bow = readout("area", [on([0, 0, 0]), on([4, 4, 0]), on([4, 0, 0]), on([0, 4, 0])]);
    expect(bow.hint).toContain("Kenarlar kesişiyor");
  });
});

describe("3D measuring: picking a map point with the click ray", () => {
  // Camera 10 m above the origin looking straight down.
  const origin: Vec3 = [0, 0, 10];
  const down: Vec3 = [0, 0, -1];

  it("takes the point on the ray that is nearest to the camera", () => {
    const cloud = [0.05, 0, 0, /**/ 0, 0.05, 2, /**/ 5, 5, 3];
    expect(pickPoint(cloud, origin, down)).toEqual([0, 0.05, 2]);
  });

  it("finds nothing when no point is near the ray, or all are behind the camera", () => {
    expect(pickPoint([5, 5, 0, 3, 0, 0], origin, down)).toBeNull();
    expect(pickPoint([0, 0, 12], origin, down)).toBeNull();
  });

  it("puts the point on the z = 0 ground when there is no map point", () => {
    expect(rayGround([0, 0, 10], [0.6, 0, -0.8])).toEqual([7.5, 0, 0]);
    expect(rayGround([0, 0, 10], [1, 0, 0])).toBeNull(); // along the ground
    expect(rayGround([0, 0, 10], [0, 0, 1])).toBeNull(); // looking up
  });
});
