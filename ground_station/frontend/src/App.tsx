// Puts the pieces together: live rover state from /ws, mission list from
// /api/missions, and what the map and buttons share (command tab, picked
// target, polygon being drawn, last sent target / survey area).
// W07: layer switches for 2D and 3D, the camera directions of detected
// objects, and the memory of every suspicious point (hazards.ts).
// W08: live front-camera video under the detection boxes (useVideo.ts).
// W10: the TURAN Ground layout. Six tabs in the top bar; "Operasyon" is the
// one-screen operator view (rover, camera, map + commands, 3D, status, layers,
// alerts). The other tabs show the same panels larger. All state lives here,
// so switching tabs never loses a drawing or a selection.
// W08: "Sesli İstek" command tab. A spoken/typed request becomes a draft
// (backend, sends nothing); its target/area is previewed on the map and 3D;
// only "Onayla ve gönder" sends it, once.
// W14: every panel says where its data comes from (Fake / Gazebo / physical /
// sample file), so a screenshot or recording of the demo is never ambiguous.
import { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from "react";
import * as api from "./api";
import BagsPanel from "./BagsPanel";
import DetectionPanel from "./DetectionPanel";
import { cameraOverlay, detectionView } from "./detections";
import EventPanel from "./EventPanel";
import HardwarePanel from "./HardwarePanel";
import { ModulesInfo, SettingsInfo } from "./InfoPages";
import LayerToggles, { ALL_LAYERS, type LayerKey, type VisibleLayers } from "./LayerToggles";
import { mergeEvents } from "./events";
import MapView, { type MapMode } from "./MapView";
import { gnssView, satelliteChip } from "./gnss";
import MissionCommands, { type CommandTab } from "./MissionCommands";
import MissionList from "./MissionList";
import MissionStatus from "./MissionStatus";
import { missionSummary, TABS, type TabKey } from "./operation";
import QuickCommands, { ModuleCard } from "./QuickCommands";
import ReportPanel from "./ReportPanel";
import RoverCard from "./RoverCard";
import { cameraSource, liveMapSource, roverSource } from "./sources";
import SurveyPanel from "./SurveyPanel";
import TopBar from "./TopBar";
import { polygonProblem, surveyLayers } from "./survey";
import type { TrackedHazard } from "./hazards";
import { isMissionActive, type Mission, type Point } from "./types";
import { useGateway } from "./useGateway";
import { useRover } from "./useRover";
import { useVideo } from "./useVideo";
import { draftPreview, type Draft } from "./voice";

// Three.js is large, so the 3D view is downloaded only the first time it is opened.
const CloudView = lazy(() => import("./CloudView"));

const NONE: Point[] = []; // one shared empty list, so memo checks see "no change"
const NO_HAZARDS: TrackedHazard[] = [];
const TAB_KEY = "gs.tab"; // the last open tab, remembered per browser only

function savedTab(): TabKey {
  try {
    const t = localStorage.getItem(TAB_KEY);
    return TABS.some((x) => x.key === t) ? (t as TabKey) : "ops";
  } catch {
    return "ops";
  }
}

export default function App() {
  const [tab, setTab] = useState<TabKey>(savedTab);
  const [missions, setMissions] = useState<Mission[]>([]);
  const [cmdTab, setCmdTab] = useState<CommandTab>("goto");
  const [target, setTarget] = useState<Point | null>(null);
  const [draft, setDraft] = useState<Point[]>([]);
  const [sent, setSent] = useState<{ point: Point; missionId: string } | null>(null);
  const [area, setArea] = useState<{ boundary: Point[]; missionId: string } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [now, setNow] = useState(Date.now());
  const [visible, setVisible] = useState<VisibleLayers>(ALL_LAYERS);
  const [selectedHazard, setSelectedHazard] = useState<string | null>(null);
  const [voiceDraft, setVoiceDraft] = useState<Draft | null>(null);
  const [voiceBusy, setVoiceBusy] = useState(false);

  // A map click draws a polygon corner only on the "Bölge Taraması" tab.
  const mode: MapMode = cmdTab === "survey" ? "area" : "target";
  // On the voice tab the map shows the draft (not yet decided) instead of clicks.
  const voiceTab = cmdTab === "voice";
  const preview = draftPreview(voiceDraft && voiceDraft.decision === null ? voiceDraft : null);
  const mapTarget = voiceTab ? preview.target : mode === "target" ? target : null;
  const mapDraft = voiceTab ? preview.area : mode === "area" ? draft : NONE;

  const openTab = (t: TabKey) => {
    setTab(t);
    try {
      localStorage.setItem(TAB_KEY, t);
    } catch {
      // private window: the tab is simply not remembered
    }
  };

  const refreshMissions = useCallback(() => {
    api.getMissions().then(setMissions).catch(() => {});
  }, []);
  const { view, online, localEvents } = useRover(refreshMissions);
  const events = useMemo(() => mergeEvents(view.events, localEvents), [view.events, localEvents]);
  const video = useVideo(online);

  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  const active = missions.find(isMissionActive) ?? null;

  // The sent target is drawn only while its mission is still active.
  const sentMission = sent && missions.find((m) => m.mission_id === sent.missionId);
  const sentTarget = sent && (!sentMission || isMissionActive(sentMission)) ? sent.point : null;

  // Survey layers come from the rover; the passed-over strip only for the survey we sent.
  const layers = useMemo(() => surveyLayers(view.snapshot), [view.snapshot]);
  const passed = area && view.path.missionId === area.missionId ? view.path.points : NONE;
  const pose = view.snapshot?.pose.local_map?.message.data ?? null;
  // W06 fix guard + W12 RTK-over-map (MQTT 1.3.0 proposal); unchanged behaviour without it.
  const gnss = useMemo(() => gnssView(view.snapshot), [view.snapshot]);

  // Every point of the current survey (also the dropped ones); only the survey shown in the panel.
  const hazards = view.hazards.missionId === layers.missionId ? view.hazards.items : NO_HAZARDS;
  // Camera field of view + object directions. The 1 s clock only matters when the
  // stream state changes (e.g. it stops), so the memo follows that state, not every tick.
  const detState = detectionView(view.detections, now).state;
  const camera = useMemo(
    () => cameraOverlay(detectionView(view.detections, Date.now()), pose),
    [view.detections, pose, detState],
  );

  // A layer switched off is simply not passed on: hidden in 2D and 3D alike, never deleted.
  const shown = {
    trail: visible.trail ? view.trail : NONE,
    boundary: visible.area ? area?.boundary ?? NONE : NONE,
    passed: visible.passed ? passed : NONE,
    layers: visible.route ? layers : { ...layers, route: NONE },
    hazards: visible.hazards ? hazards : NO_HAZARDS,
    camera: visible.camera ? camera : null,
  };
  const toggle = (key: LayerKey) => setVisible((v) => ({ ...v, [key]: !v[key] }));

  // The same layers for the 3D view, so 2D and 3D always agree (scene3d.ts).
  // Rebuilt when the rover state or a drawing changes, not on the 1 s clock tick.
  const overlay = useMemo(
    () => ({
      boundary: shown.boundary,
      draft: mapDraft,
      passed: shown.passed,
      route: shown.layers.route,
      trail: shown.trail,
      sentTarget,
      picked: mapTarget,
      hazards: shown.hazards,
      selectedHazard,
      camera: shown.camera,
    }),
    [shown.boundary, mapDraft, shown.passed, shown.layers.route, shown.trail, sentTarget, mapTarget, shown.hazards, selectedHazard, shown.camera],
  );

  // Everything is simulated until the physical rover reports runtime_mode "real".
  const runtimeMode = (view.snapshot?.topics.telemetry_status?.message.data as { runtime_mode?: string } | undefined)
    ?.runtime_mode;
  const simulated = runtimeMode !== "real";
  const gateway = useGateway(online, view.snapshot?.broker_connected, runtimeMode);
  const source = roverSource(runtimeMode, gateway?.kind);
  const camSource = cameraSource(gateway?.kind, runtimeMode);
  const mapSource = liveMapSource(runtimeMode, gateway?.kind);

  async function run(command: () => Promise<unknown>) {
    setError(null);
    try {
      await command();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  // W09: a mission-starting command (navigate, survey, return home) is sent once
  // per press. A second press while the first request is still on its way does
  // nothing (the ref catches two clicks in the same moment), and the buttons are
  // greyed out meanwhile. Stop is never locked.
  const starting = useRef(false);
  const [sending, setSending] = useState(false);
  async function runStart(command: () => Promise<unknown>) {
    if (starting.current) return;
    starting.current = true;
    setSending(true);
    try {
      await run(command);
    } finally {
      starting.current = false;
      setSending(false);
    }
  }

  const navigate = () =>
    target &&
    runStart(async () => {
      const accepted = await api.navigate(target);
      setSent({ point: target, missionId: accepted.mission_id });
    });
  const survey = () =>
    runStart(async () => {
      const accepted = await api.survey(draft);
      setArea({ boundary: draft, missionId: accepted.mission_id });
      setDraft([]);
    });
  const stop = (id: string) => run(() => api.stop(id));
  const returnHome = () => runStart(api.returnHome);

  const voiceStep = (step: () => Promise<void>) => {
    setVoiceBusy(true);
    run(step).finally(() => setVoiceBusy(false));
  };
  const createDraft = (text: string, source: "voice" | "typed") =>
    voiceStep(async () => setVoiceDraft(await api.createDraft(text, source)));
  const approveDraft = () =>
    voiceDraft &&
    voiceStep(async () => {
      const d = voiceDraft;
      const accepted = await api.approveDraft(d.draft_id);
      setVoiceDraft({ ...d, decision: "approved" });
      const p = draftPreview(d);
      if (d.action === "navigate_to" && p.target) setSent({ point: p.target, missionId: accepted.mission_id });
      if (d.action === "survey_area") setArea({ boundary: p.area, missionId: accepted.mission_id });
      refreshMissions();
    });
  const rejectDraft = () =>
    voiceDraft &&
    voiceStep(async () => {
      await api.rejectDraft(voiceDraft.draft_id);
      setVoiceDraft({ ...voiceDraft, decision: "rejected" });
    });

  // "Görevi Başlat" sends what the command tab is set up for.
  const surveyReady = mode === "area" && polygonProblem(draft) === null;
  const startReady = surveyReady || (mode === "target" && target !== null);

  const mapTools = (
    <>
      <button className={mode === "target" ? "tool on" : "tool"} title="Hedef seç (Noktasal Git)" onClick={() => setCmdTab("goto")}>◎</button>
      <button className={mode === "area" ? "tool on" : "tool"} title="Alan çiz (Bölge Taraması)" onClick={() => setCmdTab("survey")}>⬠</button>
      <button className="tool" title="Son köşeyi geri al" onClick={() => setDraft((d) => d.slice(0, -1))} disabled={draft.length === 0}>↶</button>
      <button className="tool" title="Çizimi ve seçili hedefi temizle" onClick={() => { setDraft([]); setTarget(null); }} disabled={draft.length === 0 && !target}>✕</button>
    </>
  );

  const map = (
    <MapView
      mode={mode}
      pose={pose}
      trail={shown.trail}
      target={mapTarget}
      sentTarget={sentTarget}
      draft={mapDraft}
      boundary={shown.boundary}
      passed={shown.passed}
      layers={shown.layers}
      hazards={shown.hazards}
      selectedHazard={selectedHazard}
      camera={shown.camera}
      tools={mapTools}
      rtk={gnss.overlap}
      satellite={satelliteChip(gnss)}
      onPick={(p) => (voiceTab ? undefined : mode === "target" ? setTarget(p) : setDraft((d) => [...d, p]))}
    />
  );

  const commands = (
    <MissionCommands
      tab={cmdTab}
      mode={mode}
      target={target}
      draft={draft}
      error={error}
      sending={sending}
      onTab={setCmdTab}
      onNavigate={navigate}
      onSurvey={survey}
      onUndo={() => setDraft((d) => d.slice(0, -1))}
      onClear={() => setDraft([])}
      onReturnHome={returnHome}
      voice={{ draft: voiceDraft, busy: voiceBusy, now, onCreate: createDraft, onApprove: approveDraft, onReject: rejectDraft }}
    />
  );

  const newest = missions[0] ?? null; // /api/missions lists the newest first
  const lastFailed = !active && newest?.state === "failed" ? newest : null;
  const status = <MissionStatus active={active} layers={layers} lastFailed={lastFailed} />;
  const layerList = <LayerToggles visible={visible} onToggle={toggle} />;
  const surveyPanel = <SurveyPanel layers={layers} hazards={hazards} selected={selectedHazard} onSelect={setSelectedHazard} />;
  const loading = <section className="panel map-card">3B görünüm yükleniyor…</section>;
  const scanned = missionSummary(layers.status)?.scanned ?? null;
  // "Alan çiz" in the 3D view adds corners to the same draft as a 2D map click; it switches
  // the command tab to "Bölge Taraması" so the drawn area is the one that will be sent.
  const areaDraw = {
    corners: mode === "area" ? draft : NONE,
    onAdd: (p: Point) => {
      setCmdTab("survey");
      setDraft((d) => [...d, p]);
    },
    onUndo: () => setDraft((d) => d.slice(0, -1)),
    onClear: () => setDraft([]),
  };

  return (
    <div className="app">
      <TopBar snapshot={view.snapshot} online={online} now={now} tab={tab} onTab={openTab} gateway={gateway} source={source} />

      {tab === "ops" && (
        <main className="ops">
          <div className="col a-left">
            <RoverCard snapshot={view.snapshot} now={now} online={online} missionRunning={active !== null} source={source} />
            <ModuleCard />
            <QuickCommands
              startLabel={surveyReady ? "alan taraması (survey_area)" : "noktaya git (navigate)"}
              canStart={startReady && !sending}
              canGo={target !== null && !sending}
              sending={sending}
              activeId={active?.mission_id ?? null}
              onStart={surveyReady ? survey : navigate}
              onGo={navigate}
              onStop={stop}
              onReturnHome={returnHome}
            />
          </div>
          <div className="a-camera">
            <DetectionPanel frames={view.detections} now={now} source={source} camera={camSource} video={video} />
          </div>
          <div className="a-map">{map}</div>
          <div className="a-cmd">{commands}</div>
          <div className="a-cloud">
            <Suspense fallback={loading}>
              <CloudView pose={pose} overlay={overlay} compact scannedM2={scanned} liveSource={mapSource} draw={areaDraw} />
            </Suspense>
          </div>
          <div className="col a-right">
            {status}
            {layerList}
            <EventPanel events={events} compact onAll={() => openTab("data")} />
          </div>
        </main>
      )}

      {tab === "plan" && (
        <main className="page">
          <div className="page-main">{map}</div>
          <aside className="side">
            {commands}
            {status}
            {surveyPanel}
            <MissionList missions={missions} />
          </aside>
        </main>
      )}

      {tab === "map3d" && (
        <main className="page">
          <div className="page-main">
            <Suspense fallback={loading}>
              <CloudView pose={pose} overlay={overlay} liveSource={mapSource} draw={areaDraw} />
            </Suspense>
          </div>
          <aside className="side">
            {commands}
            {layerList}
            {status}
            {surveyPanel}
          </aside>
        </main>
      )}

      {tab === "modules" && (
        <main className="page">
          <div className="page-main"><ModulesInfo /></div>
          <aside className="side"><HardwarePanel simulated={simulated} /></aside>
        </main>
      )}

      {tab === "data" && (
        <main className="page">
          <div className="page-main"><EventPanel events={events} /></div>
          <aside className="side">
            <ReportPanel missions={missions} />
            <MissionList missions={missions} />
            <BagsPanel />
          </aside>
        </main>
      )}

      {tab === "settings" && (
        <main className="page">
          <div className="page-main"><SettingsInfo snapshot={view.snapshot} online={online} gateway={gateway} source={source} camera={camSource} /></div>
        </main>
      )}
    </div>
  );
}
