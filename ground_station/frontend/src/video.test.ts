import { describe, expect, it } from "vitest";
import { fps, offText, RETRY_MS, startWhep, type VideoPhase, type WhepDeps } from "./video";

// A stand-in RTCPeerConnection: records what the player does, lets the test
// play the network's part.
class FakePc {
  connectionState = "new";
  iceGatheringState = "complete";
  localDescription: { sdp: string } | null = null;
  remote: { type: string; sdp: string } | null = null;
  transceivers: unknown[] = [];
  closed = false;
  ontrack: ((e: { streams: unknown[] }) => void) | null = null;
  onconnectionstatechange: (() => void) | null = null;
  addTransceiver(kind: string, init: unknown) { this.transceivers.push([kind, init]); }
  async createOffer() { return { type: "offer", sdp: "OFFER" }; }
  async setLocalDescription(d: { sdp: string }) { this.localDescription = d; }
  async setRemoteDescription(d: { type: string; sdp: string }) { this.remote = d; }
  addEventListener() {}
  removeEventListener() {}
  close() { this.closed = true; }
  set(state: string) { this.connectionState = state; this.onconnectionstatechange?.(); }
}

function harness(responses: Array<{ status: number; body?: string; location?: string } | "network-error">) {
  const pcs: FakePc[] = [];
  const calls: Array<{ url: string; init: RequestInit }> = [];
  const timers: Array<{ fn: () => void; ms: number; id: number }> = [];
  let next = 1;
  const deps: WhepDeps = {
    fetch: async (url, init) => {
      calls.push({ url, init });
      if (init.method === "DELETE") return new Response(null, { status: 200 });
      const r = responses.shift() ?? { status: 404 };
      if (r === "network-error") throw new TypeError("Failed to fetch");
      const headers = r.location ? { Location: r.location } : undefined;
      return new Response(r.body ?? "", { status: r.status, headers });
    },
    createPc: () => {
      const pc = new FakePc();
      pcs.push(pc);
      return pc as unknown as RTCPeerConnection;
    },
    setTimeout: (fn, ms) => { const id = next++; timers.push({ fn, ms, id }); return id; },
    clearTimeout: (id) => { const i = timers.findIndex((t) => t.id === id); if (i >= 0) timers.splice(i, 1); },
  };
  const phases: VideoPhase[] = [];
  const streams: unknown[] = [];
  const settle = () => new Promise((r) => setTimeout(r, 0));
  const runTimer = async () => { const t = timers.shift(); t?.fn(); await settle(); };
  return { deps, pcs, calls, timers, phases, streams, settle, runTimer };
}

const URL_ = "http://127.0.0.1:8889/front/whep";

describe("WHEP player", () => {
  it("posts a receive-only offer and plays the answer", async () => {
    const h = harness([{ status: 201, body: "ANSWER", location: "/front/whep/abc" }]);
    startWhep(URL_, (s) => h.streams.push(s), (p) => h.phases.push(p), h.deps);
    await h.settle();
    expect(h.calls[0].url).toBe(URL_);
    expect(h.calls[0].init.method).toBe("POST");
    expect(h.calls[0].init.body).toBe("OFFER");
    expect((h.calls[0].init.headers as Record<string, string>)["Content-Type"]).toBe("application/sdp");
    expect(h.pcs[0].transceivers).toEqual([["video", { direction: "recvonly" }]]);
    expect(h.pcs[0].remote).toEqual({ type: "answer", sdp: "ANSWER" });

    const stream = { id: "s1" };
    h.pcs[0].ontrack?.({ streams: [stream] });
    h.pcs[0].set("connected");
    expect(h.streams).toEqual([stream]);
    expect(h.phases).toEqual(["connecting", "live"]);
  });

  it("no camera yet (404): says waiting and tries again after RETRY_MS", async () => {
    const h = harness([{ status: 404 }, { status: 201, body: "ANSWER" }]);
    startWhep(URL_, (s) => h.streams.push(s), (p) => h.phases.push(p), h.deps);
    await h.settle();
    expect(h.phases).toEqual(["connecting", "waiting"]);
    expect(h.pcs[0].closed).toBe(true);
    expect(h.timers[0].ms).toBe(RETRY_MS);
    await h.runTimer();
    expect(h.pcs).toHaveLength(2);
    expect(h.pcs[1].remote?.sdp).toBe("ANSWER");
    h.pcs[1].set("connected");
    expect(h.phases.at(-1)).toBe("live");
  });

  it("MediaMTX not running (network error) is the same as no stream", async () => {
    const h = harness(["network-error"]);
    startWhep(URL_, () => {}, (p) => h.phases.push(p), h.deps);
    await h.settle();
    expect(h.phases).toEqual(["connecting", "waiting"]);
    expect(h.timers).toHaveLength(1);
  });

  it("a lost connection drops the picture, says goodbye to MediaMTX and reconnects", async () => {
    const h = harness([{ status: 201, body: "A", location: "/front/whep/abc" }]);
    startWhep(URL_, (s) => h.streams.push(s), (p) => h.phases.push(p), h.deps);
    await h.settle();
    h.pcs[0].ontrack?.({ streams: [{ id: "s1" }] });
    h.pcs[0].set("connected");
    h.pcs[0].set("failed");
    await h.settle();
    expect(h.phases).toEqual(["connecting", "live", "waiting"]);
    expect(h.streams.at(-1)).toBeNull(); // no frozen frame shown as live
    expect(h.calls.at(-1)).toMatchObject({ url: "http://127.0.0.1:8889/front/whep/abc", init: { method: "DELETE" } });
    expect(h.timers).toHaveLength(1);
  });

  it("stop closes everything and cancels the retry", async () => {
    const h = harness([{ status: 404 }]);
    const stop = startWhep(URL_, () => {}, (p) => h.phases.push(p), h.deps);
    await h.settle();
    expect(h.timers).toHaveLength(1);
    stop();
    expect(h.timers).toHaveLength(0);
    expect(h.pcs.every((p) => p.closed)).toBe(true);
  });

  it("an answer arriving after stop is ignored", async () => {
    const h = harness([{ status: 201, body: "LATE" }]);
    const stop = startWhep(URL_, () => {}, (p) => h.phases.push(p), h.deps);
    stop();
    await h.settle();
    expect(h.pcs[0].remote).toBeNull();
    expect(h.timers).toHaveLength(0);
  });
});

describe("texts and numbers", () => {
  it("explains why there is no video", () => {
    expect(offText(null)).toContain("backend");
    expect(offText({ available: false, reason: "VIDEO_TRANSPORT_TBD" })).toContain("VIDEO_TRANSPORT=TBD");
    expect(offText({ available: false, reason: "RTSP_NOT_PLAYABLE_IN_BROWSER" })).toContain("webrtc");
    expect(offText({ available: false, reason: "VIDEO_URL_INVALID" })).toContain("GS_VIDEO_URL");
    expect(offText({ available: false, reason: "VIDEO_TRANSPORT_UNKNOWN", transport: "hls" })).toContain("hls");
  });

  it("frames per second", () => {
    expect(fps(100, 115, 1000)).toBe(15);
    expect(fps(100, 130, 2000)).toBe(15);
    expect(fps(100, 90, 1000)).toBeNull(); // counter restarted (new connection)
    expect(fps(1, 2, 0)).toBeNull();
  });
});
