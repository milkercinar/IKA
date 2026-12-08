import { describe, expect, it } from "vitest";
import { cameraSource, cloudSource, liveMapSource, roverSource, sourceLine } from "./sources";

describe("data sources (W14)", () => {
  it("uses the rover's own runtime_mode first", () => {
    expect(roverSource("fake").key).toBe("fake");
    expect(roverSource("gazebo", "fake").key).toBe("gazebo");
    expect(roverSource("real").key).toBe("physical");
    expect(roverSource("real").simulated).toBe(false);
  });

  it("falls back to the Gateway file before the rover is heard, never guesses", () => {
    expect(roverSource(undefined, "gazebo").key).toBe("gazebo");
    expect(roverSource(null, "physical").key).toBe("physical");
    expect(roverSource(undefined, "env").key).toBe("unknown");
    expect(roverSource(undefined, "custom").key).toBe("unknown");
    expect(roverSource("other").key).toBe("unknown");
  });

  it("names the camera by the Gateway, else by the rover", () => {
    expect(cameraSource("fake", undefined).text).toContain("Sahte kamera");
    expect(cameraSource("env", "gazebo").text).toBe("Gazebo kamerası");
    expect(cameraSource("physical", "fake").key).toBe("physical");
    expect(cameraSource("env", undefined).key).toBe("unknown");
  });

  it("marks the 3D cloud as a sample file unless it says otherwise", () => {
    expect(cloudSource(undefined).key).toBe("sample");
    expect(cloudSource(true).short).toBe("ÖRNEK");
    expect(cloudSource(false).key).toBe("physical");
  });

  it("writes one caption line", () => {
    expect(sourceLine(roverSource("fake"))).toBe("Kaynak: FAKE · Fake Rover (yazılım simülasyonu, tek bilgisayar)");
  });
});

describe("live 3D map source (MQTT 1.2.0)", () => {
  it("is labelled like the rest of the rover data", () => {
    expect(liveMapSource("fake").short).toBe("FAKE");
    expect(liveMapSource(null, "gazebo").key).toBe("gazebo");
    expect(liveMapSource(undefined).key).toBe("unknown");
    expect(liveMapSource("real").text).toContain("mapping/cloud");
  });
});
