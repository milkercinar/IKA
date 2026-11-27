// Puts the pieces together: live rover state from /ws, mission list from
// /api/missions, and what the map and buttons share (map mode, picked target,
// polygon being drawn, last sent target / survey area).
// The main column switches between the 2D map and the 3D colored cloud
// (both draw the same layers); the event log sits under it.
import { lazy, Suspense, useCallback, useEffect, useMemo, useState } from "react";
import * as api from "./api";
import BagsPanel from "./BagsPanel";
import DetectionPanel from "./DetectionPanel";
import EventPanel from "./EventPanel";
import HardwarePanel from "./HardwarePanel";
import { mergeEvents } from "./events";
import MapView, { type MapMode } from "./MapView";
import MissionPanel from "./MissionPanel";
import StatusPanel from "./StatusPanel";
import SurveyPanel from "./SurveyPanel";
import TopBar from "./TopBar";
import { surveyLayers } from "./survey";
import { isMissionActive, type Mission, type Point } from "./types";
import { useRover } from "./useRover";

// Three.js is large, so the 3D view is downloaded only the first time it is opened.
const CloudView = lazy(() => import("./CloudView"));

const NONE: Point[] = []; // one shared empty list, so memo checks see "no change"

export default function App() {
  const [missions, setMissions] = useState<Mission[]>([]);
  const [mode, setMode] = useState<MapMode>("target");
  const [target, setTarget] = useState<Point | null>(null);
  const [draft, setDraft] = useState<Point[]>([]);
  const [sent, setSent] = useState<{ point: Point; missionId: string } | null>(null);
  const [area, setArea] = useState<{ boundary: Point[]; missionId: string } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [now, setNow] = useState(Date.now());
  const [screen, setScreen] = useState<"2d" | "3d">("2d");

  const refreshMissions = useCallback(() => {
    api.getMissions().then(setMissions).catch(() => {});
  }, []);
  const { view, online, localEvents } = useRover(refreshMissions);
  const events = useMemo(() => mergeEvents(view.events, localEvents), [view.events, localEvents]);

  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  // The sent target is drawn only while its mission is still active.
  const sentMission = sent && missions.find((m) => m.mission_id === sent.missionId);
  const sentTarget = sent && (!sentMission || isMissionActive(sentMission)) ? sent.point : null;

  // Survey layers come from the rover; the passed-over strip only for the survey we sent.
  const layers = useMemo(() => surveyLayers(view.snapshot), [view.snapshot]);
  const passed = area && view.path.missionId === area.missionId ? view.path.points : NONE;
  const pose = view.snapshot?.pose.local_map?.message.data ?? null;

  // The same layers for the 3D view, so 2D and 3D always agree (scene3d.ts).
  // Rebuilt when the rover state or a drawing changes, not on the 1 s clock tick.
  const overlay = useMemo(
    () => ({
      boundary: area?.boundary ?? NONE,
      draft: mode === "area" ? draft : NONE,
      passed,
      route: layers.route,
      trail: view.trail,
      sentTarget,
      picked: mode === "target" ? target : null,
      anomalies: layers.anomalies,
    }),
    [area, mode, draft, passed, layers, view.trail, sentTarget, target],
  );

  // Everything is simulated until the physical rover reports runtime_mode "real".
  const runtimeMode = (view.snapshot?.topics.telemetry_status?.message.data as { runtime_mode?: string } | undefined)
    ?.runtime_mode;
  const simulated = runtimeMode !== "real";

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
        <div className="main-col">
          <div className="view-tabs">
            <button className={screen === "2d" ? "tab on" : "tab"} onClick={() => setScreen("2d")}>2B harita</button>
            <button className={screen === "3d" ? "tab on" : "tab"} onClick={() => setScreen("3d")}>3B bulut</button>
          </div>
          {screen === "2d" ? (
            <MapView
              mode={mode}
              pose={pose}
              trail={view.trail}
              target={mode === "target" ? target : null}
              sentTarget={sentTarget}
              draft={mode === "area" ? draft : []}
              boundary={area?.boundary ?? []}
              passed={passed}
              layers={layers}
              onPick={(p) => (mode === "target" ? setTarget(p) : setDraft((d) => [...d, p]))}
            />
          ) : (
            <Suspense fallback={<section className="panel map-card">3B görünüm yükleniyor…</section>}>
              <CloudView pose={pose} overlay={overlay} />
            </Suspense>
          )}
          <EventPanel events={events} />
        </div>
        <aside className="side">
          <StatusPanel snapshot={view.snapshot} now={now} />
          <DetectionPanel frames={view.detections} now={now} simulated={simulated} />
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
          <HardwarePanel simulated={simulated} />
          <BagsPanel />
        </aside>
      </main>
    </div>
  );
}
