import { describe, expect, it } from "vitest";
import { ageText, base64Bytes, decodePoints, heightColor, heightColors, liveState, pointsText, type LiveMapInfo } from "./liveMap";

// interfaces/examples/mapping_cloud.json (the canonical example)
const EXAMPLE = {
  encoding: "uint16le_xyz_cm",
  scale_m: 0.01,
  origin: { x_m: 1.0, y_m: -1.0, z_m: 0.1 },
  point_count: 4,
  points_b64: "AAAsAQAAFAAsAQoAKABAARQAyAAAAG4A",
};

function pack(points: number[][]): string {
  const bytes = new Uint8Array(points.length * 6);
  const view = new DataView(bytes.buffer);
  points.forEach((p, i) => p.forEach((v, k) => view.setUint16(i * 6 + k * 2, v, true)));
  return btoa(String.fromCharCode(...bytes));
}

const info = (extra: Partial<LiveMapInfo> = {}): LiveMapInfo => ({
  in_contract: true, available: true, stale_after_s: 15, received_count: 1, age_s: 3, stale: false,
  point_count: 4, source_point_count: 4, truncated: false, voxel_size_m: 0.2, ...extra,
});

describe("live 3D map decoding (same maths as rover_gateway decode_points)", () => {
  it("decodes the canonical example", () => {
    const p = decodePoints(EXAMPLE);
    expect(p.length).toBe(12);
    // raw (0, 300, 0) cm -> origin + (0, 3, 0) m
    expect([p[0], p[1], p[2]].map((v) => +v.toFixed(3))).toEqual([1, 2, 0.1]);
    // raw (20, 300, 10) -> (1.2, 2.0, 0.2)
    expect([p[3], p[4], p[5]].map((v) => +v.toFixed(3))).toEqual([1.2, 2, 0.2]);
  });

  it("reads little-endian values above 255", () => {
    const b64 = pack([[0, 0, 0], [65535, 256, 1]]);
    const p = decodePoints({ ...EXAMPLE, origin: { x_m: 0, y_m: 0, z_m: 0 }, point_count: 2, points_b64: b64 });
    expect(+p[3].toFixed(2)).toBe(655.35);
    expect(+p[4].toFixed(2)).toBe(2.56);
    expect(+p[5].toFixed(2)).toBe(0.01);
  });

  it("refuses data that does not match the contract", () => {
    expect(() => decodePoints({ ...EXAMPLE, point_count: 5 })).toThrow();
    expect(() => decodePoints({ ...EXAMPLE, encoding: "float32" })).toThrow();
    expect(() => decodePoints({ ...EXAMPLE, points_b64: btoa("abcde") })).toThrow();
  });

  it("an empty map decodes to no points", () => {
    expect(decodePoints({ ...EXAMPLE, point_count: 0, points_b64: "" }).length).toBe(0);
    expect(base64Bytes("").length).toBe(0);
  });
});

describe("height colours", () => {
  it("low is blue, high is orange, out of range is clamped", () => {
    const low = heightColor(0);
    const high = heightColor(1);
    expect(low[2]).toBeGreaterThan(low[0]);
    expect(high[0]).toBeGreaterThan(high[2]);
    expect(heightColor(-5)).toEqual(low);
    expect(heightColor(9)).toEqual(high);
    expect(heightColor(NaN)).toEqual(low);
  });

  it("one colour per point", () => {
    const c = heightColors([0, 0, 0, 1, 1, 2], 0, 2);
    expect(c.length).toBe(6);
    expect(Array.from(c.slice(3))).toEqual(heightColor(1).map((v) => Math.fround(v)));
  });
});

describe("live map state and texts", () => {
  it("says what the chip shows", () => {
    expect(liveState(null, null)).toBe("waiting");
    expect(liveState(null, "HTTP 500")).toBe("error");
    expect(liveState(info({ in_contract: false, available: false }), null)).toBe("no_contract");
    expect(liveState(info({ available: false }), null)).toBe("waiting");
    expect(liveState(info(), null)).toBe("live");
    expect(liveState(info({ stale: true, age_s: 40 }), null)).toBe("stale");
    // A failed poll keeps showing the last map (it will turn stale by itself).
    expect(liveState(info(), "HTTP 500")).toBe("live");
  });

  it("writes ages and point counts in Turkish", () => {
    expect(ageText(3.4)).toBe("3 sn");
    expect(ageText(65)).toBe("1 dk 05 sn");
    expect(ageText(undefined)).toBe("-");
    expect(pointsText(info({ point_count: 40000, source_point_count: 52311, truncated: true }))).toBe(
      `${(40000).toLocaleString("tr-TR")} (kırpıldı, kaynakta ${(52311).toLocaleString("tr-TR")})`,
    );
    expect(pointsText(info({ available: false }))).toBe("-");
  });
});
