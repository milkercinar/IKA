// Where each part of the screen gets its data from (W14, deadlines.pdf Ground
// W14: "Son demo paketinde Fake/Gazebo/Physical kaynaklarını açık etiketle").
// Pure functions so they can be tested; SourceTag.tsx draws the label.
//
// Rules:
// - Rover data (telemetry, map, missions, detections): the rover's own
//   runtime_mode wins (fake / gazebo / real). Before the rover is heard, the
//   Gateway endpoint name (fake.env / gazebo.env / physical.env) is used.
//   Without either the source is "unknown"; it is never guessed.
// - Camera: comes from the same Gateway's video address; with only .env
//   (no endpoint file) it follows the rover's mode.
// - 3D cloud: the recorded sample file is "sample"; the live 3D map (MQTT 1.2.0
//   mapping_cloud) is rover data, so it follows the rover's mode like the 2D map.
// A screenshot or recording of any panel therefore says what it shows.
import type { GatewayInfo } from "./gateway";

export type SourceKey = "fake" | "gazebo" | "physical" | "sample" | "unknown";

export interface Source {
  key: SourceKey;
  short: string; // on the tag, upper case
  text: string; // full sentence for the tooltip and the Settings page
  simulated: boolean; // false only for the physical rover
}

const ROVER: Record<Exclude<SourceKey, "sample">, Source> = {
  fake: { key: "fake", short: "FAKE", text: "Fake Rover (yazılım simülasyonu, tek bilgisayar)", simulated: true },
  gazebo: { key: "gazebo", short: "GAZEBO", text: "Gazebo simülasyonu (TURAN, rover_gateway)", simulated: true },
  physical: { key: "physical", short: "FİZİKSEL", text: "Fiziksel rover (runtime_mode real)", simulated: false },
  unknown: { key: "unknown", short: "KAYNAK ?", text: "Kaynak bilinmiyor: rover henüz duyulmadı ve Gateway dosyası seçilmedi", simulated: true },
};

const MODE_KEY: Record<string, SourceKey> = { fake: "fake", gazebo: "gazebo", real: "physical" };

type GatewayKind = GatewayInfo["kind"] | null | undefined;

function fromGateway(kind: GatewayKind): SourceKey | null {
  return kind === "fake" || kind === "gazebo" || kind === "physical" ? kind : null;
}

export function roverSource(runtimeMode: string | null | undefined, gatewayKind?: GatewayKind): Source {
  const key = (runtimeMode && MODE_KEY[runtimeMode]) || fromGateway(gatewayKind) || "unknown";
  return ROVER[key as keyof typeof ROVER];
}

const CAMERA_TEXT: Record<string, string> = {
  fake: "Sahte kamera (test görüntüsü, rover_mock fake_camera)",
  gazebo: "Gazebo kamerası",
  physical: "Fiziksel ön kamera",
};

export function cameraSource(gatewayKind: GatewayKind, runtimeMode: string | null | undefined): Source {
  const key = fromGateway(gatewayKind) ?? roverSource(runtimeMode).key;
  const base = ROVER[key as keyof typeof ROVER];
  return CAMERA_TEXT[key] ? { ...base, text: CAMERA_TEXT[key] } : base;
}

export function cloudSource(simulated: boolean | undefined): Source {
  if (simulated === false) return { ...ROVER.physical, text: "Canlı 3B harita" };
  return { key: "sample", short: "ÖRNEK", text: "Kayıtlı örnek dosya (AI paketi); canlı 3B aktarım henüz yok", simulated: true };
}

// Live 3D map (MQTT 1.2.0 mapping_cloud): rover data, labelled like the rest of the rover data.
export function liveMapSource(runtimeMode: string | null | undefined, gatewayKind?: GatewayKind): Source {
  const base = roverSource(runtimeMode, gatewayKind);
  return { ...base, text: `Canlı 3B harita (mapping/cloud) · ${base.text}` };
}

// One line for an exported file or a caption, e.g. "Kaynak: FAKE · Fake Rover (...)".
export function sourceLine(source: Source): string {
  return `Kaynak: ${source.short} · ${source.text}`;
}

// Event "source" field from the backend (fake / gazebo / physical / unknown).
export const EVENT_SOURCE_SHORT: Record<string, string> = {
  fake: "FAKE",
  gazebo: "GAZEBO",
  physical: "FİZİKSEL",
  unknown: "?",
};
