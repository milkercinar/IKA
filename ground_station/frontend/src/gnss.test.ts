import { describe, expect, it } from "vitest";
import { fixQuality, gnssView, mapToWgs84, satelliteChip, wgs84ToMap, type FixQuality } from "./gnss";
import type { Snapshot } from "./types";

function snap(withWgs: boolean): Snapshot {
  const stored = (data: unknown) => ({ message: { data } as never, received_at: new Date().toISOString() });
  return {
    pose: {
      local_map: null,
      wgs84: withWgs
        ? (stored({ coordinate_system: "wgs84", pose: { latitude_deg: 41.0, longitude_deg: 29.0 }, linear_speed_mps: 0 }) as never)
        : null,
    },
    topics: {},
    rejected: {},
  } as unknown as Snapshot;
}

describe("gnssView (low-GNSS-fix guard)", () => {
  it("never claims an RTK fix without the receiver field", () => {
    const view = gnssView(null);
    expect(view.fix).toBe("unknown");
    expect(view.label).toBe("RTK: bilinmiyor");
    expect(view.absoluteAllowed).toBe(false);
    expect(view.wgs84).toBeNull();
    expect(view.warning).toBeNull(); // nothing to hide yet
  });

  it("hides a received WGS84 pose and warns while the fix is unknown", () => {
    const view = gnssView(snap(true));
    expect(view.wgs84Received).toBe(true);
    expect(view.wgs84).toBeNull();
    expect(view.warning).toMatch(/Düşük GNSS fix/);
  });

  it("allows absolute position only with RTK fixed", () => {
    const cases: [FixQuality, boolean][] = [["none", false], ["gnss", false], ["rtk_float", false], ["rtk_fixed", true]];
    for (const [fix, allowed] of cases) {
      const view = gnssView(snap(true), fix);
      expect(view.absoluteAllowed).toBe(allowed);
      expect(view.wgs84 !== null).toBe(allowed);
      expect(view.warning === null).toBe(allowed);
    }
  });
});

// MQTT 1.3.0 (W12 proposal, GS-RTK-PREP-001)
const GEOREF = {
  frame_id: "map",
  valid: true,
  method: "sim_world_origin",
  origin: { latitude_deg: 41.0082, longitude_deg: 28.9784 },
  map_x_heading_deg: 90,
};

function rtkSnap(fix: string | null, local: [number, number] | null, georef: object | null, stale = false): Snapshot {
  const stored = (data: unknown, st = false) => ({ message: { data } as never, received_at: "", stale: st });
  const at = mapToWgs84(GEOREF as never, { x: 2, y: 0 });
  return {
    pose: {
      local_map: local
        ? stored({ coordinate_system: "local_map", frame_id: "map", pose: { x_m: local[0], y_m: local[1], z_m: 0, yaw_rad: 0 }, linear_speed_mps: 0 })
        : null,
      wgs84: stored({
        coordinate_system: "wgs84",
        pose: { latitude_deg: at.lat, longitude_deg: at.lon },
        linear_speed_mps: 0,
        ...(fix ? { gnss: { fix_type: fix, horizontal_accuracy_m: 0.02 } } : {}),
      }),
    },
    topics: georef ? { navigation_georeference: stored(georef, stale) } : {},
    rejected: {},
  } as unknown as Snapshot;
}

describe("RTK over the local map (W12)", () => {
  it("reads the fix from the receiver field", () => {
    const cases: [string | null, FixQuality][] = [
      [null, "unknown"], ["none", "none"], ["single", "gnss"], ["dgps", "gnss"], ["rtk_float", "rtk_float"], ["rtk_fixed", "rtk_fixed"],
    ];
    for (const [receiver, fix] of cases) expect(fixQuality(rtkSnap(receiver, null, null))).toBe(fix);
  });

  it("map <-> WGS84 conversions are inverse for any heading", () => {
    for (const h of [0, 90, 37.5, 270]) {
      const g = { ...GEOREF, map_x_heading_deg: h } as never;
      const w = mapToWgs84(g, { x: 12.3, y: -45.6 });
      const back = wgs84ToMap(g, w.lat, w.lon);
      expect(back.x).toBeCloseTo(12.3, 6);
      expect(back.y).toBeCloseTo(-45.6, 6);
    }
  });

  it("measures the gap only with RTK fixed and a valid, fresh georeference", () => {
    const ok = gnssView(rtkSnap("rtk_fixed", [1.5, 0], GEOREF));
    expect(ok.overlap?.gapM).toBeCloseTo(0.5, 3);
    expect(ok.overlap?.warn).toBe(false);
    expect(ok.accuracyM).toBe(0.02);
    expect(gnssView(rtkSnap("rtk_fixed", [0, 0], GEOREF)).overlap?.warn).toBe(true);
    expect(gnssView(rtkSnap("rtk_float", [1.5, 0], GEOREF)).overlap).toBeNull();
    expect(gnssView(rtkSnap("rtk_fixed", [1.5, 0], { ...GEOREF, valid: false })).overlap).toBeNull();
    expect(gnssView(rtkSnap("rtk_fixed", [1.5, 0], GEOREF, true)).overlap).toBeNull();
    expect(gnssView(rtkSnap("rtk_fixed", [1.5, 0], null)).georef.text).toBe("coğrafi referans gelmedi");
  });

  it("the satellite chip never pretends a picture exists", () => {
    expect(satelliteChip(gnssView(rtkSnap(null, null, null))).text).toBe("yok");
    expect(satelliteChip(gnssView(rtkSnap("rtk_fixed", null, null))).text).toBe("bağ yok");
    const ready = satelliteChip(gnssView(rtkSnap("rtk_fixed", [2, 0], GEOREF)));
    expect(ready.text).toBe("hazır");
    expect(ready.on).toBe(false);
    expect(ready.title).toMatch(/çevrimdışı harita/);
  });
});
