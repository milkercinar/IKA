import { describe, expect, it } from "vitest";
import { canApprove, draftPreview, secondsLeft, speechRecognizer, transcript, type Draft } from "./voice";

const base: Draft = {
  draft_id: "d1",
  text: "x 5 y 3 noktasına git",
  source: "typed",
  action: "navigate_to",
  status: "ready",
  summary: "",
  params: { target: { x_m: 5, y_m: 3, yaw_rad: 0 } },
  problems: [],
  warnings: [],
  created_at: "2026-12-02T12:00:00.000Z",
  expires_at: "2026-12-02T12:02:00.000Z",
  decision: null,
};
const t0 = Date.parse("2026-12-02T12:00:00.000Z");

describe("draft helpers", () => {
  it("counts down and blocks approval after expiry", () => {
    expect(secondsLeft(base, t0)).toBe(120);
    expect(canApprove(base, t0)).toBe(true);
    expect(secondsLeft(base, t0 + 200_000)).toBe(0);
    expect(canApprove(base, t0 + 200_000)).toBe(false);
  });
  it("only ready, undecided drafts can be approved", () => {
    expect(canApprove({ ...base, status: "needs_input" }, t0)).toBe(false);
    expect(canApprove({ ...base, status: "rejected" }, t0)).toBe(false);
    expect(canApprove({ ...base, decision: "approved" }, t0)).toBe(false);
  });
  it("previews target and area on the map", () => {
    expect(draftPreview(base).target).toEqual({ x: 5, y: 3 });
    const area = draftPreview({ ...base, params: { boundary: [{ x_m: 0, y_m: 0 }, { x_m: 2, y_m: 0 }, { x_m: 2, y_m: 2 }] } });
    expect(area.area).toHaveLength(3);
    expect(area.target).toBeNull();
    expect(draftPreview(null)).toEqual({ target: null, area: [] });
  });
});

describe("speech", () => {
  it("finds the webkit recognizer or reports none", () => {
    class R {}
    expect(speechRecognizer({ webkitSpeechRecognition: R })).toBe(R);
    expect(speechRecognizer({})).toBeNull();
  });
  it("joins results and knows when they are final", () => {
    const res = (t: string, isFinal: boolean) => Object.assign([{ transcript: t }], { isFinal });
    expect(transcript([res("x 5 ", true), res("y 3 git", false)])).toEqual({ text: "x 5 y 3 git", final: false });
    expect(transcript([res("dur", true)])).toEqual({ text: "dur", final: true });
    expect(transcript([])).toEqual({ text: "", final: false });
  });
});
