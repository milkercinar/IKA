import { describe, expect, it } from "vitest";
import { errorText } from "./MissionCommands";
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
  it("H1: a mission the restarted rover forgot is not active", () => {
    expect(isMissionActive(m("running", { orphaned_after_s: 5 }))).toBe(false);
  });
});

describe("W09 user errors", () => {
  it("a mission the rover never answered stays active, so Stop stays available", () => {
    expect(isMissionActive(m(null, { no_answer_after_s: 10 }))).toBe(true);
  });
  it("a bad polygon from the backend gets operator words", () => {
    expect(errorText("POLYGON_INVALID")).toContain("yeniden çizin");
    expect(errorText("BROKER_DISCONNECTED")).toContain("broker bağlı değil");
    expect(errorText("Load failed")).toBe("backend'e ulaşılamıyor.");
  });
});
