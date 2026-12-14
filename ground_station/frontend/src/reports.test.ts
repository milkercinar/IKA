import { describe, expect, it } from "vitest";
import { defaultMission, missionLabel, reportUrl, stateWord } from "./reports";
import type { Mission } from "./types";

const done: Mission = {
  mission_id: "49cd602d-98d8-4ff4-a654-20b9f56f4ebd",
  command: "command_survey_area",
  state: "completed",
  created_at: "2026-12-04T10:20:00Z",
};

describe("mission report links", () => {
  it("points at the backend's CSV and PDF routes", () => {
    expect(reportUrl("a/b", "csv")).toBe("/api/missions/a%2Fb/report.csv");
    expect(reportUrl(done.mission_id, "pdf")).toBe(`/api/missions/${done.mission_id}/report.pdf`);
  });

  it("labels a mission in Turkish with its short id", () => {
    const label = missionLabel(done);
    expect(label.startsWith("Alanı tara · tamamlandı · ")).toBe(true);
    expect(label.endsWith(" · 49cd602d")).toBe(true);
    expect(missionLabel({ mission_id: "abcdef1234", state: "running" })).toBe("Dışarıdan başlayan görev · sürüyor · abcdef12");
  });

  it("says when no result came", () => {
    expect(stateWord({ mission_id: "x", state: null })).toBe("gönderildi");
    expect(stateWord({ mission_id: "x", state: null, no_answer_after_s: 10 })).toBe("yanıt yok");
    expect(stateWord({ mission_id: "x", state: "running", orphaned_after_s: 5 })).toBe("sonuç gelmedi");
  });

  it("picks the running mission first, else the newest", () => {
    const running: Mission = { mission_id: "run", state: "running" };
    expect(defaultMission([done, running])).toBe("run");
    expect(defaultMission([done])).toBe(done.mission_id);
    expect(defaultMission([])).toBeNull();
  });
});
