import { describe, expect, it } from "vitest";
import { addressText, gatewayLabel, LOCK_TEXT, type GatewayInfo } from "./gateway";
import { errorText } from "./MissionCommands";

const base: GatewayInfo = {
  name: "fake",
  kind: "fake",
  file: "ground_station/gateways/fake.env",
  rover_id: "ika-dev-zeynep",
  mqtt: { host: "127.0.0.1", port: 1883, tls: false, tls_verify_host: false, login: false, connected: true },
  video: { transport: "webrtc", url: "http://127.0.0.1:8889/front/whep" },
  rover_runtime_mode: "fake",
  expected_runtime_mode: "fake",
  mismatch: null,
  physical: false,
  physical_motion: "n/a",
};

describe("gateway", () => {
  it("names the endpoint and shows the lock", () => {
    expect(gatewayLabel(null)).toBe("Gateway bilinmiyor");
    expect(gatewayLabel(base)).toBe("Fake Rover");
    expect(gatewayLabel({ ...base, kind: "physical", physical: true, physical_motion: "blocked" })).toBe("Fiziksel · hareket kilitli");
    expect(gatewayLabel({ ...base, kind: "custom", name: "lab" })).toBe("lab");
  });

  it("shows address, TLS and login but never a password", () => {
    expect(addressText(base)).toBe("127.0.0.1:1883");
    const phys = { ...base, mqtt: { ...base.mqtt, host: "10.0.0.5", port: 8883, tls: true, tls_verify_host: true, login: true } };
    expect(addressText(phys)).toBe("10.0.0.5:8883 · TLS · şifreli");
    expect(LOCK_TEXT.blocked).toContain("Dur çalışır");
  });

  it("explains the lock error to the operator", () => {
    expect(errorText("PHYSICAL_MOTION_BLOCKED")).toContain("kilitli");
  });
});
