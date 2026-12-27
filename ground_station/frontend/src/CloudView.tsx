// 3D view, drawn with Three.js. Two kinds of cloud:
// - "Canlı" (default): the rover's live 3D map, MQTT 1.2.0 mapping_cloud (ADR 2026-12-03),
//   polled from GET /api/map/live (useLiveMap.ts, liveMap.ts). Geometry only, one point
//   per 0.2 m, coloured here by height. A new map every 5 s; older than 15 s = "bayat".
// - a recorded sample file (.ply, the AI team's colorized LiDAR cloud): each point has
//   x, y, z and a colour from the front camera; only points the camera sees are in it.
// If the backend's contract has no mapping_cloud (< 1.2.0) the sample is shown instead.
//
// Coordinates are the "map" frame, REP-103: x forward, y left, z UP.
// Three.js puts "up" on the y axis by default, so the camera is told that z is
// up (camera.up = 0,0,1) and the grid is turned to lie on the x-y ground.
// The rover marker uses the same local_map pose as the 2D map, so both views agree.
// The 2D map layers (survey area, route, passed path, suspicious points, target,
// trail) are drawn here too, from the same data (scene3d.ts), so 2D and 3D stay in sync.
// "Alan çiz" (GS-AREA-3D-001): while it is on, a left click (not a drag) adds a corner of
// the survey area being drawn, the same draft the 2D map draws (App.tsx), so a corner
// can be put on what the 3D map shows. Nothing is sent: the mission still starts only
// from "Görevi Oluştur ve Başlat" in Görev komutları.
//
// Mouse: left drag turns, right drag (or two fingers) moves, wheel zooms.
// "Ölç" (GS-MEASURE-3D-001): while it is on, a left click (not a drag) puts a measuring
// point on the map point under the mouse (measure.ts); the box at the top left shows
// distance or area. Screen only: nothing is sent to the rover or saved.
import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { PLYLoader } from "three/addons/loaders/PLYLoader.js";
import { cloudUrl, getCloud, type CloudInfo } from "./api";
import { ageText, heightColors, LIVE_TEXT, liveState, pointsText, SPARSE_NOTE } from "./liveMap";
import { MODE_TEXT, pickPoint, rayGround, readout, type MeasureMode, type MeasurePoint, type Vec3 } from "./measure";
import { areaText, MISSING } from "./operation";
import { cloudSource, type Source } from "./sources";
import SourceTag from "./SourceTag";
import { useLiveMap } from "./useLiveMap";
import { COLORS, frameBox, overlayLines, robustBox, type Box3, type Overlay } from "./scene3d";
import { cornerFrom3D, drawHint, polygonArea, polygonProblem } from "./survey";
import { readTheme, sceneColors, THEME_EVENT, type Theme } from "./theme";
import type { LocalPose, Point } from "./types";

const POINT_SIZE_M = 0.06;
const LIVE_POINT_SIZE_M = 0.12; // live map: one point per 0.2 m voxel
const LIVE = "live";
const SAMPLE = "colorized_map.ply";
const MEASURE_COLOR = 0xffe14d; // yellow: not used by any 2D map layer
const MEASURE_GROUND = 0x8796a8; // grey: point put on z = 0 (no map point there)
const CLICK_PX = 5; // a press that moves less than this is a click, not a drag

interface Scene3D {
  renderer: THREE.WebGLRenderer;
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  controls: OrbitControls;
  rover: THREE.Group;
  overlay: THREE.Group; // 2D map layers, rebuilt when they change
  measure: THREE.Group; // measuring points, line and area, rebuilt when they change
  corners: THREE.Group; // corner dots of the survey area being drawn ("Alan çiz")
  cloud: THREE.Points | null;
  box: Box3 | null; // percentile box of the cloud (scene3d.ts robustBox)
  moved: boolean; // the operator turned / moved / zoomed the view by hand
}

// Put the camera behind-left of the cloud, looking down at it, just far enough
// that the cloud fills the window (scene3d.ts frameBox; far stray points are ignored).
function frameCloud(s: Scene3D) {
  if (!s.cloud || !s.box) return;
  const f = frameBox(s.box, s.camera.fov, s.camera.aspect);
  s.controls.target.set(...f.target);
  s.camera.position.set(...f.position);
  s.camera.near = f.near;
  s.camera.far = f.far;
  s.camera.updateProjectionMatrix();
  s.controls.update();
  s.moved = false;
}

// Put a new cloud in the scene instead of the old one. refit: frame the camera on it
// (a new source was picked); otherwise only while the operator has not moved the view,
// so a growing live map stays in view but a chosen view is kept.
function showCloud(s: Scene3D, geometry: THREE.BufferGeometry | null, size: number, refit: boolean) {
  if (s.cloud) {
    s.scene.remove(s.cloud);
    s.cloud.geometry.dispose();
    (s.cloud.material as THREE.Material).dispose();
    s.cloud = null;
    s.box = null;
  }
  if (!geometry) return;
  geometry.computeBoundingSphere();
  const material = new THREE.PointsMaterial({ size, vertexColors: true, transparent: true });
  s.cloud = new THREE.Points(geometry, material);
  s.box = robustBox(geometry.getAttribute("position").array);
  s.scene.add(s.cloud);
  if (refit || !s.moved) frameCloud(s);
}

function makeRover(): THREE.Group {
  const rover = new THREE.Group();
  const body = new THREE.Mesh(
    new THREE.ConeGeometry(0.35, 0.9, 16),
    new THREE.MeshBasicMaterial({ color: 0x3ea6ff }),
  );
  body.rotation.z = -Math.PI / 2; // the cone points along +x = the rover's forward
  body.position.z = 0.35;
  rover.add(body);
  rover.visible = false;
  return rover;
}

// Look at the rover from behind-left, about 12 m away.
function frameRover(s: Scene3D) {
  if (!s.rover.visible) return;
  const p = s.rover.position;
  s.controls.target.copy(p);
  s.camera.position.copy(p).add(new THREE.Vector3(-8, -6, 7));
  s.camera.near = 0.05;
  s.camera.far = 500;
  s.camera.updateProjectionMatrix();
  s.controls.update();
  s.moved = true; // keep this view when the window changes shape
}

// Which map point is under the mouse? A ray from the camera through the mouse; the map
// point nearest to it (measure.ts pickPoint), else where the ray meets the z = 0 ground.
function pickAt(s: Scene3D, clientX: number, clientY: number): MeasurePoint | null {
  const rect = s.renderer.domElement.getBoundingClientRect();
  if (rect.width === 0 || rect.height === 0) return null;
  const mouse = new THREE.Vector2(
    ((clientX - rect.left) / rect.width) * 2 - 1,
    -((clientY - rect.top) / rect.height) * 2 + 1,
  );
  const caster = new THREE.Raycaster();
  caster.setFromCamera(mouse, s.camera);
  const origin = caster.ray.origin.toArray() as Vec3;
  const dir = caster.ray.direction.toArray() as Vec3;
  if (s.cloud) {
    const hit = pickPoint(s.cloud.geometry.getAttribute("position").array, origin, dir);
    if (hit) return { p: hit, onCloud: true };
  }
  const ground = rayGround(origin, dir);
  return ground ? { p: ground, onCloud: false } : null;
}

// Measuring points -> dots, a line through them (closed for an area) and a light fill.
// Drawn on top of the cloud (depthTest off) so they never hide behind map points.
function drawMeasure(group: THREE.Group, mode: MeasureMode, points: MeasurePoint[]) {
  clearGroup(group);
  if (points.length === 0) return;
  const flat = points.flatMap((m) => m.p);
  const colors = points.flatMap((m) => new THREE.Color(m.onCloud ? MEASURE_COLOR : MEASURE_GROUND).toArray());
  const dotGeometry = new THREE.BufferGeometry();
  dotGeometry.setAttribute("position", new THREE.Float32BufferAttribute(flat, 3));
  dotGeometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
  const dots = new THREE.Points(
    dotGeometry,
    new THREE.PointsMaterial({ size: 9, sizeAttenuation: false, vertexColors: true, depthTest: false }),
  );
  dots.renderOrder = 11;
  group.add(dots);
  if (points.length < 2) return;
  const lineGeometry = new THREE.BufferGeometry();
  lineGeometry.setAttribute("position", new THREE.Float32BufferAttribute(flat, 3));
  const lineMaterial = new THREE.LineBasicMaterial({ color: MEASURE_COLOR, depthTest: false });
  const line = mode === "area" && points.length > 2
    ? new THREE.LineLoop(lineGeometry, lineMaterial)
    : new THREE.Line(lineGeometry, lineMaterial);
  line.renderOrder = 10;
  group.add(line);
  if (mode === "area" && points.length > 2) {
    // Fill seen from above, at the corners' average height (the area is a top-view area).
    const shape = new THREE.Shape(points.map((m) => new THREE.Vector2(m.p[0], m.p[1])));
    const fillGeometry = new THREE.ShapeGeometry(shape);
    fillGeometry.translate(0, 0, points.reduce((sum, m) => sum + m.p[2], 0) / points.length);
    const fill = new THREE.Mesh(
      fillGeometry,
      new THREE.MeshBasicMaterial({ color: MEASURE_COLOR, transparent: true, opacity: 0.15, side: THREE.DoubleSide, depthWrite: false, depthTest: false }),
    );
    fill.renderOrder = 9;
    group.add(fill);
  }
}

// Corners of the area being drawn: orange dots on top (the line itself is the overlay's
// "draft" layer, same as on the 2D map).
function drawCorners(group: THREE.Group, corners: Point[]) {
  clearGroup(group);
  if (corners.length === 0) return;
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(corners.flatMap((c) => [c.x, c.y, 0.08]), 3));
  const dots = new THREE.Points(
    geometry,
    new THREE.PointsMaterial({ color: COLORS.draft, size: 9, sizeAttenuation: false, depthTest: false }),
  );
  dots.renderOrder = 12;
  group.add(dots);
}

// The survey area being drawn: it lives in App (shared with the 2D map), this view only adds corners.
export interface AreaDraw {
  corners: Point[];
  onAdd: (p: Point) => void;
  onUndo: () => void;
  onClear: () => void;
}

function clearGroup(group: THREE.Group) {
  for (const child of [...group.children]) {
    group.remove(child);
    const item = child as THREE.Line | THREE.Points | THREE.Mesh;
    item.geometry.dispose();
    (item.material as THREE.Material).dispose();
  }
}

// compact (W10, Operasyon page): smaller head, no colour key, and an info box on the
// right like the design's "3B Harita Bilgisi". Values the source does not give say "yok".
export default function CloudView({ pose, overlay, compact = false, scannedM2 = null, liveSource, draw }: {
  pose: LocalPose | null;
  overlay: Overlay;
  draw?: AreaDraw; // given: the "Alan çiz" button is shown
  compact?: boolean;
  scannedM2?: number | null;
  liveSource?: Source; // label of the live map (rover data: FAKE / GAZEBO / FİZİKSEL)
}) {
  const holder = useRef<HTMLDivElement>(null);
  const three = useRef<Scene3D | null>(null);
  const [info, setInfo] = useState<CloudInfo | null>(null);
  const [picked, setPicked] = useState<string | null>(null); // null = automatic
  const [points, setPoints] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const live = useLiveMap();
  // Live map by default; the sample file when the contract has no live map topic.
  const file = picked ?? (live.info && !live.info.in_contract ? SAMPLE : LIVE);
  const isLive = file === LIVE;
  const state = liveState(live.info, live.error);
  const shownVersion = useRef<string | null>(null); // which live map is in the scene
  const [measureMode, setMeasureMode] = useState<MeasureMode | null>(null); // null = tool off
  const [measurePoints, setMeasurePoints] = useState<MeasurePoint[]>([]);
  const measuring = useRef(false); // read by the click handler set up once below
  measuring.current = measureMode !== null;
  const [drawing, setDrawing] = useState(false); // "Alan çiz" on
  const addCorner = useRef<((p: Point) => void) | null>(null); // read by the click handler
  addCorner.current = drawing && draw ? draw.onAdd : null;

  useEffect(() => {
    getCloud().then(setInfo).catch((e) => setError(String(e.message ?? e)));
  }, []);

  // Build the 3D scene once, take it down when the view closes.
  useEffect(() => {
    const el = holder.current!;
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(window.devicePixelRatio);
    el.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    // Background and grid follow the TURAN theme (theme.ts); rebuilt when it changes.
    const look = sceneColors(readTheme());
    scene.background = new THREE.Color(look.background);
    const camera = new THREE.PerspectiveCamera(55, 1, 0.05, 500);
    camera.up.set(0, 0, 1); // REP-103: z is up
    camera.position.set(-12, -12, 10);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;

    let grid = new THREE.GridHelper(40, 40, look.gridMajor, look.grid);
    grid.rotation.x = Math.PI / 2; // GridHelper lies on x-z; turn it onto the x-y ground
    scene.add(grid);
    const onTheme = (e: Event) => {
      const c = sceneColors((e as CustomEvent<Theme>).detail);
      scene.background = new THREE.Color(c.background);
      scene.remove(grid);
      grid.geometry.dispose();
      (grid.material as THREE.Material).dispose();
      grid = new THREE.GridHelper(40, 40, c.gridMajor, c.grid);
      grid.rotation.x = Math.PI / 2;
      scene.add(grid);
    };
    window.addEventListener(THEME_EVENT, onTheme);
    scene.add(new THREE.AxesHelper(2)); // x red (forward), y green (left), z blue (up)
    const rover = makeRover();
    scene.add(rover);
    const layers = new THREE.Group();
    scene.add(layers);
    const measureGroup = new THREE.Group();
    scene.add(measureGroup);
    const cornerGroup = new THREE.Group();
    scene.add(cornerGroup);

    const s3: Scene3D = { renderer, scene, camera, controls, rover, overlay: layers, measure: measureGroup, corners: cornerGroup, cloud: null, box: null, moved: false };
    three.current = s3;
    controls.addEventListener("start", () => { s3.moved = true; });

    // Measuring or drawing: a left click that did not move (a drag still turns the view).
    let down: { x: number; y: number } | null = null;
    const onDown = (e: PointerEvent) => { down = e.button === 0 ? { x: e.clientX, y: e.clientY } : null; };
    const onUp = (e: PointerEvent) => {
      const start = down;
      down = null;
      const add = addCorner.current;
      if ((!measuring.current && !add) || !start || e.button !== 0) return;
      if (Math.hypot(e.clientX - start.x, e.clientY - start.y) > CLICK_PX) return;
      const hit = pickAt(s3, e.clientX, e.clientY);
      if (!hit) return;
      if (add) add(cornerFrom3D(hit.p));
      else setMeasurePoints((ps) => [...ps, hit]);
    };
    renderer.domElement.addEventListener("pointerdown", onDown);
    renderer.domElement.addEventListener("pointerup", onUp);

    const resize = () => {
      const { clientWidth: w, clientHeight: h } = el;
      if (w === 0 || h === 0) return; // hidden or not laid out yet
      renderer.setSize(w, h);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      // The window changed shape: fit the cloud again, unless the operator moved the view.
      if (!s3.moved) frameCloud(s3);
    };
    const observer = new ResizeObserver(resize);
    observer.observe(el);
    resize();
    renderer.setAnimationLoop(() => {
      controls.update();
      renderer.render(scene, camera);
    });

    return () => {
      window.removeEventListener(THEME_EVENT, onTheme);
      renderer.setAnimationLoop(null);
      renderer.domElement.removeEventListener("pointerdown", onDown);
      renderer.domElement.removeEventListener("pointerup", onUp);
      observer.disconnect();
      controls.dispose();
      three.current?.cloud?.geometry.dispose();
      clearGroup(layers);
      clearGroup(measureGroup);
      clearGroup(cornerGroup);
      renderer.dispose();
      el.removeChild(renderer.domElement);
      three.current = null;
    };
  }, []);

  // Load the chosen .ply file and swap it in.
  useEffect(() => {
    if (isLive || !info?.available) return;
    let cancelled = false;
    setPoints(null);
    setError(null);
    shownVersion.current = null;
    new PLYLoader()
      .loadAsync(cloudUrl(file))
      .then((geometry) => {
        const s = three.current;
        if (cancelled || !s) return geometry.dispose();
        showCloud(s, geometry, POINT_SIZE_M, true);
        setPoints(geometry.getAttribute("position").count);
      })
      .catch((e) => !cancelled && setError(`${file} açılamadı: ${e.message ?? e}`));
    return () => {
      cancelled = true;
    };
  }, [info, file, isLive]);

  // Live map: put each new map in the scene (a new one every ~5 s).
  useEffect(() => {
    const s = three.current;
    if (!isLive || !s) return;
    setError(null);
    if (!live.positions || !live.version) {
      if (shownVersion.current === null) showCloud(s, null, LIVE_POINT_SIZE_M, false); // nothing yet
      return;
    }
    if (shownVersion.current === live.version) return;
    const first = shownVersion.current === null; // first live map, or just switched to live
    const positions = live.positions;
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    const box = robustBox(positions);
    geometry.setAttribute("color", new THREE.BufferAttribute(heightColors(positions, box?.min[2] ?? 0, box?.max[2] ?? 1), 3));
    showCloud(s, geometry, LIVE_POINT_SIZE_M, first);
    shownVersion.current = live.version;
    setPoints(positions.length / 3);
  }, [isLive, live.version, live.positions]);

  // A stale live map stays on screen, but faded, so nobody takes it for "now".
  useEffect(() => {
    const material = three.current?.cloud?.material as THREE.PointsMaterial | undefined;
    if (!material) return;
    material.opacity = isLive && state === "stale" ? 0.35 : 1;
    material.needsUpdate = true;
  }, [isLive, state, live.version, points]);

  const pick = (name: string) => {
    if (name !== file) shownVersion.current = null; // the next cloud is framed afresh
    setPicked(name);
  };

  // Rover marker follows the local_map pose.
  useEffect(() => {
    const rover = three.current?.rover;
    if (!rover) return;
    rover.visible = pose !== null;
    if (pose) {
      rover.position.set(pose.pose.x_m, pose.pose.y_m, pose.pose.z_m);
      rover.rotation.z = pose.pose.yaw_rad;
    }
  }, [pose]);

  // 2D map layers -> 3D lines. Rebuilt on every change (a few hundred points at most).
  useEffect(() => {
    const group = three.current?.overlay;
    if (!group) return;
    clearGroup(group);
    for (const l of overlayLines(overlay)) {
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute("position", new THREE.Float32BufferAttribute(l.positions, 3));
      const material = l.dashed
        ? new THREE.LineDashedMaterial({ color: l.color, dashSize: 0.4, gapSize: 0.25 })
        : new THREE.LineBasicMaterial({ color: l.color });
      const line = new THREE.Line(geometry, material);
      if (l.dashed) line.computeLineDistances(); // dashes need the length along the line
      line.name = l.key;
      group.add(line);
    }
  }, [overlay]);

  // Measuring points / line / area in the scene; a cross cursor while the tool is on.
  useEffect(() => {
    const s = three.current;
    if (!s) return;
    drawMeasure(s.measure, measureMode ?? "distance", measureMode ? measurePoints : []);
    s.renderer.domElement.style.cursor = measureMode || drawing ? "crosshair" : "";
  }, [measureMode, measurePoints, drawing]);

  // Corner dots while drawing (the corners stay in App when the tool is closed).
  const corners = draw?.corners;
  useEffect(() => {
    const s = three.current;
    if (s) drawCorners(s.corners, drawing && corners ? corners : []);
  }, [drawing, corners]);

  const toggleMeasure = () => {
    setMeasureMode((m) => (m ? null : "distance"));
    setMeasurePoints([]); // turning the tool off (or on) starts clean
    setDrawing(false); // one click tool at a time
  };
  const toggleDraw = () => {
    setDrawing((d) => !d);
    setMeasureMode(null);
    setMeasurePoints([]);
  };
  const measureText = measureMode ? readout(measureMode, measurePoints) : null;

  // Compact (Operasyon): "Canlı" / "Örnek". Full (3B Harita tab): "Canlı" + every sample file.
  const files = compact
    ? info?.available ? [{ name: SAMPLE, label: "örnek" }] : []
    : info?.files ?? [];
  const liveInfo = live.info;
  const chip = isLive && (
    <span className={`live-chip live-${state}`} title={state === "stale" ? `Harita ${liveInfo?.stale_after_s ?? 15} sn'den eski` : LIVE_TEXT[state]}>
      {LIVE_TEXT[state]}
      {(state === "live" || state === "stale") && ` · ${ageText(liveInfo?.age_s)}`}
    </span>
  );
  const liveProblem =
    state === "no_contract" ? "Backend'in MQTT sözleşmesinde mapping_cloud yok (1.2.0 gerekli); örnek dosyaya geçebilirsin."
    : state === "waiting" ? "Canlı harita bekleniyor: rover 5 sn'de bir gönderir (Fake Rover açık mı?)."
    : state === "stale" ? `Harita ${ageText(liveInfo?.age_s)} önce üretildi (sınır ${liveInfo?.stale_after_s ?? 15} sn): rover yeni harita göndermiyor.`
    : state === "error" ? `Canlı harita alınamadı: ${live.error}`
    : null;
  return (
    <section className={compact ? "panel map-card cloud-compact" : "panel map-card"}>
      <div className="map-head">
        <h2>
          {compact ? "3B harita" : isLive ? "3B canlı harita" : "3B renkli bulut"}{" "}
          <span>{isLive ? (compact ? "LiDAR · canlı" : "map · z yukarı · yüksekliğe göre renk") : compact ? "LiDAR + kamera · örnek" : "map · z yukarı"}</span>
          <SourceTag source={isLive && liveSource ? liveSource : cloudSource(info?.simulated)} />
          {chip}
        </h2>
        <div className="cloud-files">
          <button className={isLive ? "tab on" : "tab"} onClick={() => pick(LIVE)} title="Rover'ın canlı 3B haritası (MQTT mapping/cloud)">
            Canlı
          </button>
          {files.map((f) => (
            <button key={f.name} className={f.name === file ? "tab on" : "tab"} onClick={() => pick(f.name)}>
              {f.label}
            </button>
          ))}
          <button className="tab" onClick={() => three.current && frameCloud(three.current)}>Ortala</button>
          <button className="tab" onClick={() => three.current && frameRover(three.current)} disabled={!pose}>Rover</button>
          <button
            className={measureMode ? "tab on" : "tab"}
            onClick={toggleMeasure}
            title="Haritada mesafe ve alan ölç: noktalara tıkla (yalnız ekranda, rovera bir şey gitmez)"
          >
            Ölç
          </button>
          {draw && (
            <button
              className={drawing ? "tab on draw-on" : "tab"}
              onClick={toggleDraw}
              title="Tarama alanının köşelerini 3B haritada seç (2B haritadaki çizimle aynı; göndermez)"
            >
              Alan çiz
            </button>
          )}
        </div>
      </div>
      {!compact && (
        <div className="legend legend-3d">
          <span><i className="lg-rover" />rover</span>
          <span><i className="lg-sent" />hedef</span>
          <span><i className="lg-area" />tarama alanı</span>
          <span><i className="lg-passed" />geçilen yol</span>
          <span><i className="lg-route" />plan rota</span>
          <span><i className="lg-hazard" />şüpheli</span>
          <span><i className="lg-uncertain" />belirsiz</span>
          <span><i className="lg-dropped" />listeden çıkan</span>
          <span><i className="lg-ray" />kamera yönü</span>
        </div>
      )}
      <div className="cloud-body">
      <div className="cloud-stage">
        <div className="cloud-wrap" ref={holder} />
        {measureMode && measureText && (
          <div className="measure-box" role="region" aria-label="3B ölçüm">
            <div className="measure-modes">
              {(["distance", "area"] as const).map((m) => (
                <button key={m} className={measureMode === m ? "tab on" : "tab"} onClick={() => setMeasureMode(m)}>
                  {MODE_TEXT[m]}
                </button>
              ))}
            </div>
            {measureText.rows.length > 0 && (
              <dl>
                {measureText.rows.map((r) => (
                  <div key={r.label}><dt>{r.label}</dt><dd>{r.value}</dd></div>
                ))}
              </dl>
            )}
            <small>{measureText.hint}</small>
            <div className="measure-actions">
              <button className="ghost" disabled={measurePoints.length === 0} onClick={() => setMeasurePoints((ps) => ps.slice(0, -1))}>
                Geri al
              </button>
              <button className="ghost" disabled={measurePoints.length === 0} onClick={() => setMeasurePoints([])}>
                Temizle
              </button>
              <button className="ghost" onClick={toggleMeasure}>Kapat</button>
            </div>
          </div>
        )}
        {drawing && draw && (
          <div className="measure-box draw-box" role="region" aria-label="3B alan çizimi">
            <strong>Tarama alanı çizimi</strong>
            <dl>
              <div><dt>Köşe</dt><dd>{draw.corners.length}</dd></div>
              <div><dt>Alan</dt><dd>{draw.corners.length >= 3 ? areaText(polygonArea(draw.corners)) : "-"}</dd></div>
            </dl>
            <small className={draw.corners.length > 0 && polygonProblem(draw.corners) ? "error-inline" : undefined}>
              {drawHint(draw.corners)}
            </small>
            <div className="measure-actions">
              <button className="ghost" disabled={draw.corners.length === 0} onClick={draw.onUndo}>Geri al</button>
              <button className="ghost" disabled={draw.corners.length === 0} onClick={draw.onClear}>Temizle</button>
              <button className="ghost" onClick={toggleDraw}>Kapat</button>
            </div>
          </div>
        )}
      </div>
      {compact && (
        <dl className="cloud-info">
          {isLive ? (
            <>
              <dt>Kaynak</dt><dd>canlı harita</dd>
              <dt>Nokta sayısı</dt><dd>{pointsText(liveInfo)}</dd>
              <dt>Harita yaşı</dt>
              <dd className={state === "stale" ? "na" : undefined}>
                {liveInfo?.available ? `${ageText(liveInfo.age_s)}${state === "stale" ? " (bayat)" : ""}` : "-"}
              </dd>
              <dt>Kapsanan alan</dt><dd>{scannedM2 !== null ? `${scannedM2.toFixed(0)} m²` : "-"}</dd>
              <dt>Çözünürlük</dt><dd>{liveInfo?.voxel_size_m !== undefined ? `${liveInfo.voxel_size_m} m voksel` : "-"}</dd>
              <dt>Aktarım</dt><dd>MQTT · 5 sn'de bir</dd>
            </>
          ) : (
            <>
              <dt>Dosya</dt><dd>{info?.available ? file : "yok"}</dd>
              <dt>Nokta sayısı</dt><dd>{points !== null ? points.toLocaleString("tr-TR") : "-"}</dd>
              <dt>Kapsanan alan</dt><dd>{scannedM2 !== null ? `${scannedM2.toFixed(0)} m²` : "-"}</dd>
              <dt>Çözünürlük</dt><dd className="na">yok</dd>
              <dt>Aktarım</dt><dd className="na">kayıtlı örnek dosya</dd>
            </>
          )}
          <button className="ghost" disabled title={MISSING.export3d}>Haritayı dışa aktar</button>
        </dl>
      )}
      </div>
      {compact ? (
        // Operasyon: only a problem gets a line here, so the 3D view keeps its height.
        // The full notes are on the 3B Harita tab.
        ((isLive && liveProblem) || (!isLive && info && !info.available) || error) && (
          <small className="cloud-foot">
            {isLive && liveProblem && <span className={state === "live" ? undefined : "error-inline"}>{liveProblem} </span>}
            {!isLive && info && !info.available && "3B bulut dosyası yok (GS_CLOUD_DIR). "}
            {error && <span className="error-inline">{error} </span>}
          </small>
        )
      ) : isLive ? (
      <small className="cloud-foot">
        {liveProblem && <span className="error-inline">{liveProblem} </span>}
        {liveInfo?.available && `${pointsText(liveInfo)} nokta · ${liveInfo.voxel_size_m} m voksel · harita yaşı ${ageText(liveInfo.age_s)} · `}
        {SPARSE_NOTE} Katmanlar 2B haritayla aynı veriden çizilir.
        <span className="axes-key"><i className="ax-x" />x ileri <i className="ax-y" />y sol <i className="ax-z" />z yukarı</span>
      </small>
      ) : (
      <small className="cloud-foot">
        {info && !info.available && "3B bulut dosyası yok (GS_CLOUD_DIR). "}
        {error && <span className="error-inline">{error} </span>}
        {points !== null && `${points.toLocaleString("tr-TR")} nokta · `}
        örnek dosya {info?.package ?? ""} (kayıtlı, canlı değil; canlı harita için "Canlı"). Katmanlar 2B haritayla aynı veriden çizilir; örnek bulut başka bir simülasyon sahnesinden olabilir, yerleri örtüşmeyebilir.
        <span className="axes-key"><i className="ax-x" />x ileri <i className="ax-y" />y sol <i className="ax-z" />z yukarı</span>
      </small>
      )}
    </section>
  );
}
