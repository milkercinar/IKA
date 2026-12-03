import { describe, expect, it } from "vitest";
import { addEvent, filterEvents, linkEvent, mergeEvents, toCsv } from "./events";
import type { GsEvent } from "./types";

function ev(id: string, time: string, category: GsEvent["category"] = "link", text = "x"): GsEvent {
  return { id, time, kind: "test", category, level: "info", text };
}

describe("event log helpers", () => {
  it("does not add the same backend event twice and keeps the newest when full", () => {
    let list: GsEvent[] = [];
    list = addEvent(list, ev("1", "2026-11-25T19:00:00Z"));
    list = addEvent(list, ev("1", "2026-11-25T19:00:00Z"));
    expect(list).toHaveLength(1);
    for (let i = 2; i <= 5; i++) list = addEvent(list, ev(String(i), "2026-11-25T19:00:00Z"), 3);
    expect(list.map((e) => e.id)).toEqual(["3", "4", "5"]);
  });

  it("merges backend and screen events newest first", () => {
    const server = [ev("1", "2026-11-25T19:00:00Z"), ev("2", "2026-11-25T19:00:10Z")];
    const local = [ev("ui-1", "2026-11-25T19:00:05Z")];
    expect(mergeEvents(server, local).map((e) => e.id)).toEqual(["2", "ui-1", "1"]);
  });

  it("writes the screen's own link events with the outage length", () => {
    const lost = linkEvent("backend_lost", new Date("2026-11-25T19:00:00Z"));
    const back = linkEvent("backend_back", new Date("2026-11-25T19:00:12Z"), 12_000);
    expect(lost.level).toBe("error");
    expect(back.text).toContain("12 sn kesinti");
    expect(back.id).not.toBe(lost.id);
    expect(back.id.startsWith("ui-")).toBe(true);
  });

  it("filters by category; system events count as link", () => {
    const list = [ev("1", "t", "command"), ev("2", "t", "system"), ev("3", "t", "link")];
    expect(filterEvents(list, "all")).toHaveLength(3);
    expect(filterEvents(list, "link").map((e) => e.id)).toEqual(["2", "3"]);
    expect(filterEvents(list, "command").map((e) => e.id)).toEqual(["1"]);
  });

  it("exports CSV oldest first with quotes escaped", () => {
    const csv = toCsv([ev("2", "2026-11-25T19:00:10Z", "link", 'b "2"'), ev("1", "2026-11-25T19:00:00Z")]);
    const lines = csv.trim().split("\n");
    expect(lines[0]).toBe("time,source,level,category,kind,mission_id,text");
    expect(lines[1].startsWith('"2026-11-25T19:00:00Z"')).toBe(true);
    expect(lines[2].endsWith('"b ""2"""')).toBe(true);
  });

  it("writes each line's data source (W14)", () => {
    const backend = { ...ev("1", "2026-12-03T10:00:00Z"), source: "gazebo" };
    const screen = ev("ui-1", "2026-12-03T10:00:01Z");
    const lines = toCsv([screen, backend]).trim().split("\n");
    expect(lines[1].split(",")[1]).toBe('"gazebo"');
    expect(lines[2].split(",")[1]).toBe('"ekran"');
  });
});
