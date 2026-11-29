import { describe, expect, it } from "vitest";
import { isMissionActive, type Mission } from "./types";

const m = (state: string | null, extra: Partial<Mission> = {}): Mission => ({ mission_id: "m1", state, ...extra });

describe("isMissionActive", () => {
  it("running and just-sent missions are active", () => {
    expect(isMissionActive(m("running"))).toBe(true);
    expect(isMissionActive(m(null))).toBe(true);
  });
  it("finished missions are not active", () => {
    expect(isMissionActive(m("completed"))).toBe(false);
  });
  it("a mission superseded by a newer one is not active, even if its last state was running", () => {
    expect(isMissionActive(m("running", { superseded_by: "m2" }))).toBe(false);
  });
});
