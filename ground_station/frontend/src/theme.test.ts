import { describe, expect, it } from "vitest";
import { applyTheme, brandLogos, otherTheme, readTheme, sceneColors, THEME_KEY } from "./theme";

function mem(initial: Record<string, string> = {}) {
  const data = { ...initial };
  return { data, getItem: (k: string) => data[k] ?? null, setItem: (k: string, v: string) => void (data[k] = v) };
}

describe("TURAN theme", () => {
  it("defaults to dark, reads a stored light", () => {
    expect(readTheme(null)).toBe("dark");
    expect(readTheme(mem())).toBe("dark");
    expect(readTheme(mem({ [THEME_KEY]: "light" }))).toBe("light");
    expect(readTheme(mem({ [THEME_KEY]: "weird" }))).toBe("dark");
  });

  it("survives a storage that throws", () => {
    const bad = { getItem: () => { throw new Error("blocked"); }, setItem: () => { throw new Error("blocked"); } };
    expect(readTheme(bad)).toBe("dark");
    expect(() => applyTheme("light", bad)).not.toThrow();
  });

  it("remembers the applied theme", () => {
    const s = mem();
    applyTheme("light", s);
    expect(s.data[THEME_KEY]).toBe("light");
    expect(readTheme(s)).toBe("light");
  });

  it("toggles", () => {
    expect(otherTheme("dark")).toBe("light");
    expect(otherTheme("light")).toBe("dark");
  });

  it("white logo on dark, black logo on light", () => {
    expect(brandLogos("dark")).toEqual({ mark: "/brand/turan_kurt_beyaz.png", word: "/brand/turan_yazi_beyaz.png" });
    expect(brandLogos("light")).toEqual({ mark: "/brand/turan_kurt_siyah.png", word: "/brand/turan_yazi_siyah.png" });
  });

  it("3D view stays dark in both themes (light points must stay visible)", () => {
    expect(sceneColors("dark").background).toBeLessThan(0x202020);
    expect(sceneColors("light").background).toBeLessThan(0x303030);
    expect(sceneColors("light").background).toBeGreaterThan(sceneColors("dark").background);
  });
});
