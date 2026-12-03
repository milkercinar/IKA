// Asks the backend which Rover Gateway it uses (GET /api/gateway, W10), again
// whenever a link or the rover's runtime_mode changes. Shared by the top bar and
// the panels' source labels (W14), so the screen asks only once.
import { useEffect, useState } from "react";
import { getGateway } from "./api";
import type { GatewayInfo } from "./gateway";

// 2026-12: if the answer did not come (e.g. the backend was still starting, or the
// request failed once), it used to stay "Gateway ?" until a link changed. Now it asks
// again every RETRY_MS while there is no answer, and every REFRESH_MS after that.
const RETRY_MS = 5000;
const REFRESH_MS = 30000;

export function useGateway(online: boolean, brokerConnected: boolean | undefined, mode: string | undefined): GatewayInfo | null {
  const [gateway, setGateway] = useState<GatewayInfo | null>(null);
  const known = gateway !== null;
  useEffect(() => {
    if (!online) return;
    let alive = true;
    const ask = () => getGateway().then((g) => alive && setGateway(g)).catch(() => alive && setGateway(null));
    ask();
    const timer = setInterval(ask, known ? REFRESH_MS : RETRY_MS);
    return () => {
      alive = false;
      clearInterval(timer);
    };
  }, [online, brokerConnected, mode, known]);
  return gateway;
}
