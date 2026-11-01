// Puts the pieces together: live rover state from /ws, mission list from
// /api/missions, and the picked target that the map and buttons share.
import { useCallback, useEffect, useState } from "react";
import * as api from "./api";
import MapView from "./MapView";
import MissionPanel from "./MissionPanel";
import StatusPanel from "./StatusPanel";
import TopBar from "./TopBar";
import { isMissionActive, type Mission, type Point } from "./types";
import { useRover } from "./useRover";

export default function App() {
  const [missions, setMissions] = useState<Mission[]>([]);
  const [target, setTarget] = useState<Point | null>(null);
  const [sent, setSent] = useState<{ point: Point; missionId: string } | null>(null);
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

  // The sent target is drawn only while its mission is still active.
  const sentMission = sent && missions.find((m) => m.mission_id === sent.missionId);
  const sentTarget = sent && (!sentMission || isMissionActive(sentMission)) ? sent.point : null;

  async function run(command: () => Promise<unknown>) {
    setError(null);
    try {
      await command();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  return (
    <div className="app">
      <TopBar snapshot={view.snapshot} online={online} now={now} />
      <main className="layout">
        <MapView
          pose={view.snapshot?.pose.local_map?.message.data ?? null}
          trail={view.trail}
          target={target}
          sentTarget={sentTarget}
          onPick={setTarget}
        />
        <aside className="side">
          <StatusPanel snapshot={view.snapshot} now={now} />
          <MissionPanel
            target={target}
            missions={missions}
            error={error}
            onNavigate={() =>
              target &&
              run(async () => {
                const accepted = await api.navigate(target);
                setSent({ point: target, missionId: accepted.mission_id });
              })
            }
            onStop={(id) => run(() => api.stop(id))}
            onReturnHome={() => run(api.returnHome)}
          />
        </aside>
      </main>
    </div>
  );
}
