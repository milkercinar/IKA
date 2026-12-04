// Polls the live 3D map (GET /api/map/live, MQTT 1.2.0 mapping_cloud) while a 3D panel is open.
// The points are downloaded and unpacked only when the rover sent a new map (liveMap.ts).
import { useEffect, useRef, useState } from "react";
import { getLiveMap } from "./api";
import { decodePoints, POLL_MS, type LiveMapInfo } from "./liveMap";

export interface LiveMap {
  info: LiveMapInfo | null; // newest facts (age, counts); null before the first answer
  positions: Float32Array | null; // x, y, z ... of the newest map, in map metres
  version: string | null; // message_id of `positions` (changes when a new map arrived)
  error: string | null;
}

export function useLiveMap(enabled = true): LiveMap {
  const [state, setState] = useState<LiveMap>({ info: null, positions: null, version: null, error: null });
  const known = useRef<string | null>(null);

  useEffect(() => {
    if (!enabled) return;
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const poll = async () => {
      try {
        const info = await getLiveMap(known.current);
        if (cancelled) return;
        if (info.available && info.points_b64 && info.message_id) {
          const positions = decodePoints(info);
          known.current = info.message_id;
          setState({ info: { ...info, points_b64: null }, positions, version: info.message_id, error: null });
        } else {
          setState((s) => ({ ...s, info, error: null }));
        }
      } catch (e) {
        if (!cancelled) setState((s) => ({ ...s, error: String((e as Error).message ?? e) }));
      }
      if (!cancelled) timer = setTimeout(poll, POLL_MS);
    };
    poll();
    return () => {
      cancelled = true;
      if (timer) clearTimeout(timer);
    };
  }, [enabled]);

  return state;
}
