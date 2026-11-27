import { describe, expect, it } from "vitest";
import { gnssView, type FixQuality } from "./gnss";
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
  it("never claims an RTK fix, because the contract has no fix field", () => {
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
