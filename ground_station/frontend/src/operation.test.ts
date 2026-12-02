import { describe, expect, it } from "vitest";
import {
  batteryText,
  missionSummary,
  MISSING,
  operatingLabel,
  operatingTone,
  speedText,
  TABS,
} from "./operation";
import type { SurveyStatus } from "./types";

const status = (areas: Partial<SurveyStatus["areas_m2"]>): SurveyStatus => ({
  mission_id: "m1",
  state: "running",
  phase: "surveying",
  progress_percent: 34,
  areas_m2: { requested: 100, reachable: 90, valid_scanned: 0, degraded: 0, unknown: 0, unreachable: 0, ...areas },
  suspected_hazard_count: 0,
  detail: "",
});

describe("TURAN Ground screen helpers", () => {
  it("has the six tabs of the design, in order", () => {
    expect(TABS.map((t) => t.label)).toEqual([
      "Operasyon", "Görev Planlama", "3B Harita", "Modüller", "Veri & Raporlar", "Ayarlar",
    ]);
  });

  it("says why a missing box is empty instead of inventing a value", () => {
    expect(MISSING.rtk).toContain("fix");
    expect(MISSING.pause).toContain("MQTT");
    expect(MISSING.manual).toContain("manuel");
  });

  it("shows speed in km/h from the contract's m/s", () => {
    expect(speedText(0.5)).toBe("1.8 km/sa");
    expect(speedText(null)).toBe("-");
  });

  it("adds the voltage only when the rover sends one", () => {
    expect(batteryText(76.4, 48.21)).toBe("%76 (48.2 V)");
    expect(batteryText(76.4, null)).toBe("%76");
    expect(batteryText(undefined, 48)).toBe("-");
  });

  it("names the operating state and marks a running mission", () => {
    expect(operatingLabel("autonomous", true)).toBe("Otonom (Görevde)");
    expect(operatingLabel("autonomous", false)).toBe("Otonom");
    expect(operatingLabel(undefined, false)).toBe("Durum yok");
    expect(operatingTone("fault", "ok")).toBe("bad");
    expect(operatingTone("idle", "warning")).toBe("warn");
    expect(operatingTone("autonomous", "ok")).toBe("ok");
  });

  it("splits the survey area into scanned, left and unreachable", () => {
    const s = missionSummary(status({ valid_scanned: 30, degraded: 4, unknown: 56, unreachable: 10 }))!;
    expect(s).toEqual({ percent: 34, requested: 100, scanned: 34, left: 56, unreachable: 10 });
    expect(missionSummary(null)).toBeNull();
  });
});
