// Live front-camera video (W08), the part without React so it can be tested.
//
// Path of a frame: camera -> RTSP -> MediaMTX -> WebRTC -> this browser.
// The backend only tells us the address (GET /api/video); the video never goes
// through the backend and never through MQTT.
//
// WHEP is the small "WebRTC playback over HTTP" handshake MediaMTX speaks:
//   1. we make an offer ("I want to receive one video track"),
//   2. POST it to the address (Content-Type application/sdp),
//   3. MediaMTX answers 201 + its answer, and the video starts flowing.
// If anything fails (MediaMTX not running, no camera publishing yet -> 404,
// connection lost) we close everything and try again every RETRY_MS. The
// panel then says "Kamera yayını yok", never shows an old frame as live.

export interface VideoInfo {
  available: boolean;
  transport?: string;
  protocol?: string;
  url?: string;
  reason?: string;
}

// off: no video configured; connecting: first try; live: frames arriving;
// waiting: no stream right now, trying again.
export type VideoPhase = "off" | "connecting" | "live" | "waiting";

export const RETRY_MS = 2000;
export const ICE_WAIT_MS = 1500;

export const PHASE_TEXT: Record<Exclude<VideoPhase, "off">, string> = {
  connecting: "Bağlanıyor…",
  live: "canlı",
  waiting: `Kamera yayını yok, ${RETRY_MS / 1000} sn'de bir yeniden deneniyor`,
};

// Why there is no video, in words the operator understands.
export function offText(info: VideoInfo | null): string {
  if (!info) return "Video ayarı okunamadı (backend kapalı mı?)";
  switch (info.reason) {
    case "VIDEO_TRANSPORT_TBD":
      return "Video kapalı: .env'de VIDEO_TRANSPORT=TBD";
    case "RTSP_NOT_PLAYABLE_IN_BROWSER":
      return "Tarayıcı RTSP oynatamaz: VIDEO_TRANSPORT=webrtc olmalı";
    case "VIDEO_URL_INVALID":
      return "GS_VIDEO_URL geçersiz (http://…/whep olmalı)";
    default:
      return `Video kapalı: bilinmeyen VIDEO_TRANSPORT (${info.transport ?? "?"})`;
  }
}

// Frames per second from two readings of the video's decoded-frame counter.
export function fps(prevFrames: number, frames: number, elapsedMs: number): number | null {
  if (elapsedMs <= 0 || frames < prevFrames) return null;
  return Math.round(((frames - prevFrames) * 1000) / elapsedMs);
}

// Browser pieces we use, passed in so tests can replace them.
export interface WhepDeps {
  fetch: (url: string, init: RequestInit) => Promise<Response>;
  createPc: () => RTCPeerConnection;
  setTimeout: (fn: () => void, ms: number) => number;
  clearTimeout: (id: number) => void;
}

const browserDeps = (): WhepDeps => ({
  fetch: (url, init) => window.fetch(url, init),
  createPc: () => new RTCPeerConnection(),
  setTimeout: (fn, ms) => window.setTimeout(fn, ms),
  clearTimeout: (id) => window.clearTimeout(id),
});

// Wait until our side has listed its network addresses (or give up after ICE_WAIT_MS;
// on a local network / Tailscale the host addresses are ready at once).
function waitIce(pc: RTCPeerConnection, deps: WhepDeps): Promise<void> {
  if (pc.iceGatheringState === "complete") return Promise.resolve();
  return new Promise((resolve) => {
    const done = () => {
      pc.removeEventListener("icegatheringstatechange", check);
      deps.clearTimeout(timer);
      resolve();
    };
    const check = () => pc.iceGatheringState === "complete" && done();
    const timer = deps.setTimeout(done, ICE_WAIT_MS);
    pc.addEventListener("icegatheringstatechange", check);
  });
}

// Start playing; returns the function that stops everything.
export function startWhep(
  url: string,
  onStream: (stream: MediaStream | null) => void,
  onPhase: (phase: VideoPhase) => void,
  deps: WhepDeps = browserDeps(),
): () => void {
  let stopped = false;
  let pc: RTCPeerConnection | null = null;
  let session: string | null = null; // MediaMTX's address for this viewer (to say goodbye)
  let timer: number | null = null;

  const cleanup = () => {
    if (pc) {
      pc.ontrack = null;
      pc.onconnectionstatechange = null;
      pc.close();
      pc = null;
    }
    if (session) {
      deps.fetch(session, { method: "DELETE" }).catch(() => {});
      session = null;
    }
  };

  const retry = () => {
    if (stopped) return;
    cleanup();
    onStream(null);
    onPhase("waiting");
    if (timer !== null) deps.clearTimeout(timer);
    timer = deps.setTimeout(() => {
      timer = null;
      void connect();
    }, RETRY_MS);
  };

  async function connect() {
    if (stopped) return;
    const own = deps.createPc();
    pc = own;
    own.addTransceiver("video", { direction: "recvonly" });
    own.ontrack = (e) => {
      if (pc === own && e.streams[0]) onStream(e.streams[0]);
    };
    own.onconnectionstatechange = () => {
      if (pc !== own) return;
      const s = own.connectionState;
      if (s === "connected") onPhase("live");
      else if (s === "failed" || s === "disconnected" || s === "closed") retry();
    };
    try {
      await own.setLocalDescription(await own.createOffer());
      await waitIce(own, deps);
      const res = await deps.fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/sdp" },
        body: own.localDescription?.sdp ?? "",
      });
      if (pc !== own) return; // stopped or replaced meanwhile
      if (res.status !== 201) throw new Error(`WHEP ${res.status}`);
      const location = res.headers.get("Location");
      session = location ? new URL(location, url).toString() : null;
      await own.setRemoteDescription({ type: "answer", sdp: await res.text() });
    } catch {
      if (pc === own) retry();
    }
  }

  onPhase("connecting");
  void connect();
  return () => {
    stopped = true;
    if (timer !== null) deps.clearTimeout(timer);
    cleanup();
    onStream(null);
  };
}
