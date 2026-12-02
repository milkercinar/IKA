// Asks the backend which Rover Gateway it uses (GET /api/gateway, W10), again
// whenever a link or the rover's runtime_mode changes. Shared by the top bar and
// the panels' source labels (W14), so the screen asks only once.
import { useEffect, useState } from "react";
import { getGateway } from "./api";
import type { GatewayInfo } from "./gateway";

export function useGateway(online: boolean, brokerConnected: boolean | undefined, mode: string | undefined): GatewayInfo | null {
  const [gateway, setGateway] = useState<GatewayInfo | null>(null);
  useEffect(() => {
    if (!online) return;
    getGateway().then(setGateway).catch(() => setGateway(null));
  }, [online, brokerConnected, mode]);
  return gateway;
}
