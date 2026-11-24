import { describe, expect, it } from "vitest";
import { groupClass, hardwareSections, type HardwareItem, type HardwareStatus } from "./hardware";

function item(key: string, group: HardwareItem["group"]): HardwareItem {
  return {
    key, name: key, group, group_label: group, physical_state: null, physical_text: "",
    selection_state: null, selection_text: "", model: "TBD", screen_source: null,
  };
}

const groups = {
  olculdu: "Ölçüldü", geldi: "Geldi, ölçülmedi", gelecek: "Gelecek", gelmedi: "Gelmedi", bilinmiyor: "Bilinmiyor",
};

describe("hardwareSections", () => {
  it("returns nothing while the file is not readable", () => {
    expect(hardwareSections(null)).toEqual([]);
    expect(hardwareSections({ available: false, source: "x", groups, counts: {}, components: [] })).toEqual([]);
  });

  it("keeps the fixed group order and shows an empty 'Ölçüldü' group", () => {
    const status: HardwareStatus = {
      available: true, source: "config/hardware/bom.yaml", groups, counts: {},
      components: [item("gnss_rtk", "gelmedi"), item("battery", "geldi")],
    };
    const sections = hardwareSections(status);
    expect(sections.map((s) => s.group)).toEqual(["olculdu", "geldi", "gelecek", "gelmedi"]);
    expect(sections[0].items).toEqual([]);
    expect(sections[1].items.map((i) => i.key)).toEqual(["battery"]);
  });

  it("shows 'Bilinmiyor' only when something is in it", () => {
    const status: HardwareStatus = {
      available: true, source: "x", groups, counts: {}, components: [item("odd", "bilinmiyor")],
    };
    expect(hardwareSections(status).at(-1)?.group).toBe("bilinmiyor");
  });

  it("colors only measured items green", () => {
    expect(groupClass("olculdu")).toBe("badge ok");
    expect(groupClass("geldi")).toBe("badge warn");
    expect(groupClass("gelmedi")).toBe("badge");
  });
});
