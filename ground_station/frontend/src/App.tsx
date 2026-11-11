// Puts the pieces together: live rover state from /ws, mission list from
// /api/missions, and what the map and buttons share (map mode, picked target,
// polygon being drawn, last sent target / survey area).
import { useCallback, useEffect, useState } from "react";
import * as api from "./api";
import BagsPanel from "./BagsPanel";
import MapView, { type MapMode } from "./MapView";
import MissionPanel from "./MissionPanel";
import StatusPanel from "./StatusPanel";
import SurveyPanel from "./SurveyPanel";
import TopBar from "./TopBar";
import { surveyLayers } from "./survey";
import { isMissionActive, type Mission, type Point } from "./types";
import { useRover } from "./useRover";

export default function App() {
  const [missions, setMissions] = useState<Mission[]>([]);
  const [mode, setMode] = useState<MapMode>("target");
  const [target, setTarget] = useState<Point | null>(null);
  const [draft, setDraft] = useState<Point[]>([]);
  const [sent, setSent] = useState<{ point: Point; missionId: string } | null>(null);
  const [area, setArea] = useState<{ boundary: Point[]; missionId: string } | null>(null);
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

  // Survey layers come from the rover; the passed-over strip only for the survey we sent.
  const layers = surveyLayers(view.snapshot);
  const passed = area && view.path.missionId === area.missionId ? view.path.points : [];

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
          mode={mode}
          pose={view.snapshot?.pose.local_map?.message.data ?? null}
          trail={view.trail}
          target={mode === "target" ? target : null}
          sentTarget={sentTarget}
          draft={mode === "area" ? draft : []}
          boundary={area?.boundary ?? []}
          passed={passed}
          layers={layers}
          onPick={(p) => (mode === "target" ? setTarget(p) : setDraft((d) => [...d, p]))}
        />
        <aside className="side">
          <StatusPanel snapshot={view.snapshot} now={now} />
          <SurveyPanel layers={layers} />
          <MissionPanel
            mode={mode}
            target={target}
            draft={draft}
            missions={missions}
            error={error}
            onMode={setMode}
            onNavigate={() =>
              target &&
              run(async () => {
                const accepted = await api.navigate(target);
                setSent({ point: target, missionId: accepted.mission_id });
              })
            }
            onSurvey={() =>
              run(async () => {
                const accepted = await api.survey(draft);
                setArea({ boundary: draft, missionId: accepted.mission_id });
                setDraft([]);
              })
            }
            onUndo={() => setDraft((d) => d.slice(0, -1))}
            onClear={() => setDraft([])}
            onStop={(id) => run(() => api.stop(id))}
            onReturnHome={() => run(api.returnHome)}
          />
          <BagsPanel />
        </aside>
      </main>
    </div>
  );
}
