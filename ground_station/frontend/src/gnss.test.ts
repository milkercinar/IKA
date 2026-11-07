import { describe, expect, it } from "vitest";
import { gnssView } from "./gnss";

describe("gnssView", () => {
  it("never claims an RTK fix, because the contract has no fix field", () => {
    const view = gnssView(null);
    expect(view.fix).toBe("unknown");
    expect(view.label).toBe("RTK: bilinmiyor");
    expect(view.localMap).toBe(false);
    expect(view.wgs84).toBeNull();
  });
});
