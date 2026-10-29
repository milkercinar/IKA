// Puts the pieces together: live rover state from /ws, mission list from
// /api/missions, and the picked target that the map and buttons share.
import { useCallback, useEffect, useState } from "react";
import * as api from "./api";
import MapView from "./MapView";
import MissionPanel from "./MissionPanel";
import StatusPanel from "./StatusPanel";
import type { Mission, Point } from "./types";
import { useRover } from "./useRover";

export default function App() {
  const [missions, setMissions] = useState<Mission[]>([]);
  const [target, setTarget] = useState<Point | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [now, setNow] = useState(Date.now());

  const refreshMissions = useCallback(() => {
    api.getMissions().then(setMissions).catch(() => {});
  }, []);
  const { view, online } = useRover(refreshMissions);

  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  async function run(command: () => Promise<unknown>) {
    setError(null);
    try {
      await command();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  return (
    <main>
      <header>
        <h1>IKA Ground Station</h1>
        <span>sözleşme {view.snapshot?.contract_version ?? "-"}</span>
      </header>
      <div className="layout">
        <MapView
          pose={view.snapshot?.pose.local_map?.message.data ?? null}
          trail={view.trail}
          target={target}
          onPick={setTarget}
        />
        <div className="side">
          <MissionPanel
            target={target}
            missions={missions}
            error={error}
            onNavigate={() => target && run(() => api.navigate(target))}
            onStop={(id) => run(() => api.stop(id))}
            onReturnHome={() => run(api.returnHome)}
          />
          <StatusPanel snapshot={view.snapshot} online={online} now={now} />
        </div>
      </div>
    </main>
  );
}
