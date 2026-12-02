// Which Rover Gateway the backend is connected to (W10), the part without React so it can be tested.
//
// Moving from Fake Rover to Gazebo to the physical rover changes only the backend's
// endpoint file (GS_GATEWAY=<name> -> ground_station/gateways/<name>.env). The screen,
// routes and messages stay the same; this only *shows* where we are connected and
// whether the physical motion lock is on. It never shows the password.

export interface GatewayInfo {
  name: string; // "env" when no endpoint file is used (only .env)
  kind: "env" | "fake" | "gazebo" | "physical" | "custom";
  file: string;
  rover_id: string;
  mqtt: { host: string; port: number; tls: boolean; tls_verify_host: boolean; login: boolean; connected: boolean };
  video: { transport: string; url: string };
  rover_runtime_mode: string | null;
  expected_runtime_mode: string | null;
  mismatch: string | null;
  physical: boolean;
  physical_motion: "n/a" | "blocked" | "allowed";
}

export const KIND_TEXT: Record<GatewayInfo["kind"], string> = {
  env: ".env",
  fake: "Fake Rover",
  gazebo: "Gazebo",
  physical: "Fiziksel",
  custom: "Özel",
};

// Short label for the top bar, e.g. "Fiziksel · kilitli".
export function gatewayLabel(info: GatewayInfo | null): string {
  // No answer from GET /api/gateway yet (useGateway asks again every few seconds).
  if (!info) return "Gateway bilinmiyor";
  const base = info.kind === "custom" ? info.name : KIND_TEXT[info.kind];
  if (info.physical_motion === "blocked") return `${base} · hareket kilitli`;
  if (info.physical_motion === "allowed") return `${base} · hareket açık`;
  return base;
}

// "10.0.0.5:8883 · TLS · şifreli"
export function addressText(info: GatewayInfo): string {
  const parts = [`${info.mqtt.host}:${info.mqtt.port}`];
  if (info.mqtt.tls) parts.push(info.mqtt.tls_verify_host ? "TLS" : "TLS (ad kontrolü kapalı)");
  if (info.mqtt.login) parts.push("şifreli");
  return parts.join(" · ");
}

export const LOCK_TEXT: Record<GatewayInfo["physical_motion"], string> = {
  "n/a": "yok (simülasyon)",
  blocked: "KİLİTLİ: hareket komutu gitmez, Dur çalışır (güvenlik kabulü bekleniyor)",
  allowed: "açık (GS_PHYSICAL_MOTION=allowed)",
};
