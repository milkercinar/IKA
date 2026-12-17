import { describe, expect, it } from "vitest";
import { FAILURE_LABELS, failureLine, failureReason, failureTitle, faultText, stoppedDistance } from "./failures";

// The detail texts the Gateway sends (rover_gateway/commands.py nav_abort_reason).
const NOT_TRAVERSABLE =
  "The goal cell is impassable on the traversability map (obstacle, slope above the limit, step or drop); " +
  "the rover drove as close as it could. Stopped 3.4 m from the goal.";

describe("failureReason", () => {
  it("shows the three navigation reasons of ADR 2026-12-03 in Turkish", () => {
    expect(failureReason("GOAL_NOT_TRAVERSABLE").label).toBe(
      "Hedef geçilmez zeminde (engel, dik eğim, basamak veya çukur); araç ulaşabildiği en yakın noktada durdu",
    );
    expect(failureReason("GOAL_OUTSIDE_MAP").label).toBe("Hedef haritalanan alanın dışında");
    expect(failureReason("GOAL_NOT_REACHED").label).toBe("Hedefe sürülebilir yol bulunamadı (kapalı ya da kesik)");
  });
  it("reads the stop distance from the English detail", () => {
    const r = failureReason("GOAL_NOT_TRAVERSABLE", NOT_TRAVERSABLE);
    expect(r.distanceM).toBe(3.4);
    expect(failureLine(r)).toMatch(/ · hedefe 3\.4 m$/);
    expect(failureTitle(r)).toBe(`GOAL_NOT_TRAVERSABLE: ${NOT_TRAVERSABLE}`);
  });
  it("has no distance when the rover had no pose", () => {
    expect(stoppedDistance("The goal lies outside the mapped area, Nav2 cannot plan there.")).toBeNull();
    expect(stoppedDistance(undefined)).toBeNull();
  });
  it("shows an unknown code as the code itself", () => {
    const r = failureReason("NEW_CODE_2027", "something");
    expect(r).toMatchObject({ label: "NEW_CODE_2027", known: false, code: "NEW_CODE_2027" });
  });
  it("falls back to the detail, then to a fixed text, when there is no code", () => {
    expect(failureReason(null, "Stopped: operator").label).toBe("Stopped: operator");
    expect(failureReason(null).label).toBe("Sebep bildirilmedi");
  });
  it("knows every code the Fake Rover and the Gateway send", () => {
    for (const code of [
      "INVALID_COMMAND", "ROVER_ID_MISMATCH", "WGS84_NOT_SUPPORTED", "WGS84_NOT_SUPPORTED_BY_FAKE_ROVER",
      "HOME_NOT_CONFIGURED", "PREEMPTED_BY_NEW_MISSION", "BATTERY_LOW", "NAV2_ABORTED", "NAV2_UNAVAILABLE",
      "NAV2_REJECTED", "SURVEY_NOT_AVAILABLE", "SURVEY_REJECTED", "SURVEY_POLICY_MISMATCH", "SURVEY_FAILED",
      "INVALID_SURVEY_POLYGON", "SURVEY_AREA_OUT_OF_LIMITS", "SURVEY_AREA_OUT_OF_FAKE_LIMITS",
      "SURVEY_POLYGON_NOT_IN_MAP",
    ]) {
      expect(FAILURE_LABELS[code], code).toBeTruthy();
    }
  });
  it("never calls a navigation reason a mine or a hazard", () => {
    for (const label of Object.values(FAILURE_LABELS)) expect(label.toLowerCase()).not.toMatch(/mayın|tehlike/);
  });
});

describe("faultText", () => {
  it("gives Turkish for known fault codes and the code otherwise", () => {
    expect(faultText("DETECTOR_DEGRADED")).toContain("Dedektör");
    expect(faultText("NEW_FAULT")).toBe("NEW_FAULT");
  });
});
