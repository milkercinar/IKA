import { describe, expect, it } from "vitest";
import { exportUrl, formatDuration, formatSize, sortExports } from "./bags";

describe("bags helpers", () => {
  it("formats duration in minutes and seconds", () => {
    expect(formatDuration(101.5)).toBe("1 dk 42 sn");
    expect(formatDuration(42)).toBe("42 sn");
  });

  it("formats file size", () => {
    expect(formatSize(82968311)).toBe("79.1 MB");
    expect(formatSize(2048)).toBe("2 KB");
    expect(formatSize(10)).toBe("10 B");
  });

  it("builds a safe download url", () => {
    expect(exportUrl("demo drive", "a.csv")).toBe("/api/bags/demo%20drive/files/a.csv");
  });

  it("puts the Excel file first", () => {
    expect(sortExports(["tf.csv", "demo.xlsx", "clock.csv"])).toEqual(["demo.xlsx", "clock.csv", "tf.csv"]);
  });
});
