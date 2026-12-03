// 3D view of the colored LiDAR cloud (/perception/lidar/colorized_points),
// drawn with Three.js. Each point has x, y, z (metres) and a colour taken from
// the front camera; only points the camera sees are in the file.
//
// Coordinates are the "map" frame, REP-103: x forward, y left, z UP.
// Three.js puts "up" on the y axis by default, so the camera is told that z is
// up (camera.up = 0,0,1) and the grid is turned to lie on the x-y ground.
// The rover marker uses the same local_map pose as the 2D map, so both views agree.
// The 2D map layers (survey area, route, passed path, suspicious points, target,
// trail) are drawn here too, from the same data (scene3d.ts), so 2D and 3D stay in sync.
// Areas are still drawn on the 2D map; the 3D view only shows them.
//
// Mouse: left drag turns, right drag (or two fingers) moves, wheel zooms.
import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { PLYLoader } from "three/addons/loaders/PLYLoader.js";
import { cloudUrl, getCloud, type CloudInfo } from "./api";
import { MISSING } from "./operation";
import { cloudSource } from "./sources";
import SourceTag from "./SourceTag";
import { frameBox, overlayLines, robustBox, type Box3, type Overlay } from "./scene3d";
import type { LocalPose } from "./types";

const POINT_SIZE_M = 0.06;

interface Scene3D {
  renderer: THREE.WebGLRenderer;
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  controls: OrbitControls;
  rover: THREE.Group;
  overlay: THREE.Group; // 2D map layers, rebuilt when they change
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

function clearGroup(group: THREE.Group) {
  for (const child of [...group.children]) {
    group.remove(child);
    const line = child as THREE.Line;
    line.geometry.dispose();
    (line.material as THREE.Material).dispose();
  }
}

// compact (W10, Operasyon page): smaller head, no colour key, and an info box on the
// right like the design's "3B Harita Bilgisi". Values the source does not give say "yok".
export default function CloudView({ pose, overlay, compact = false, scannedM2 = null }: {
  pose: LocalPose | null;
  overlay: Overlay;
  compact?: boolean;
  scannedM2?: number | null;
}) {
  const holder = useRef<HTMLDivElement>(null);
  const three = useRef<Scene3D | null>(null);
  const [info, setInfo] = useState<CloudInfo | null>(null);
  const [file, setFile] = useState("colorized_map.ply");
  const [points, setPoints] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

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
    scene.background = new THREE.Color(0x0a1017);
    const camera = new THREE.PerspectiveCamera(55, 1, 0.05, 500);
    camera.up.set(0, 0, 1); // REP-103: z is up
    camera.position.set(-12, -12, 10);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;

    const grid = new THREE.GridHelper(40, 40, 0x34465a, 0x1d2935);
    grid.rotation.x = Math.PI / 2; // GridHelper lies on x-z; turn it onto the x-y ground
    scene.add(grid);
    scene.add(new THREE.AxesHelper(2)); // x red (forward), y green (left), z blue (up)
    const rover = makeRover();
    scene.add(rover);
    const layers = new THREE.Group();
    scene.add(layers);

    const s3: Scene3D = { renderer, scene, camera, controls, rover, overlay: layers, cloud: null, box: null, moved: false };
    three.current = s3;
    controls.addEventListener("start", () => { s3.moved = true; });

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
      renderer.setAnimationLoop(null);
      observer.disconnect();
      controls.dispose();
      three.current?.cloud?.geometry.dispose();
      clearGroup(layers);
      renderer.dispose();
      el.removeChild(renderer.domElement);
      three.current = null;
    };
  }, []);

  // Load the chosen .ply file and swap it in.
  useEffect(() => {
    if (!info?.available) return;
    let cancelled = false;
    setPoints(null);
    setError(null);
    new PLYLoader()
      .loadAsync(cloudUrl(file))
      .then((geometry) => {
        const s = three.current;
        if (cancelled || !s) return geometry.dispose();
        geometry.computeBoundingSphere();
        if (s.cloud) {
          s.scene.remove(s.cloud);
          s.cloud.geometry.dispose();
        }
        const material = new THREE.PointsMaterial({ size: POINT_SIZE_M, vertexColors: true });
        s.cloud = new THREE.Points(geometry, material);
        s.box = robustBox(geometry.getAttribute("position").array);
        s.scene.add(s.cloud);
        setPoints(geometry.getAttribute("position").count);
        frameCloud(s);
      })
      .catch((e) => !cancelled && setError(`${file} açılamadı: ${e.message ?? e}`));
    return () => {
      cancelled = true;
    };
  }, [info, file]);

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

  const files = compact ? [] : info?.files ?? [];
  return (
    <section className={compact ? "panel map-card cloud-compact" : "panel map-card"}>
      <div className="map-head">
        <h2>
          {compact ? "3B harita" : "3B renkli bulut"} <span>{compact ? "LiDAR + kamera · örnek" : "map · z yukarı"}</span>
          <SourceTag source={cloudSource(info?.simulated)} />
        </h2>
        <div className="cloud-files">
          {files.map((f) => (
            <button key={f.name} className={f.name === file ? "tab on" : "tab"} onClick={() => setFile(f.name)}>
              {f.label}
            </button>
          ))}
          <button className="tab" onClick={() => three.current && frameCloud(three.current)}>Ortala</button>
          <button className="tab" onClick={() => three.current && frameRover(three.current)} disabled={!pose}>Rover</button>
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
      <div className="cloud-wrap" ref={holder} />
      {compact && (
        <dl className="cloud-info">
          <dt>Dosya</dt><dd>{info?.available ? file : "yok"}</dd>
          <dt>Nokta sayısı</dt><dd>{points !== null ? points.toLocaleString("tr-TR") : "-"}</dd>
          <dt>Kapsanan alan</dt><dd>{scannedM2 !== null ? `${scannedM2.toFixed(0)} m²` : "-"}</dd>
          <dt>Çözünürlük</dt><dd className="na">yok</dd>
          <dt>Aktarım</dt><dd className="na">canlı aktarım TBD</dd>
          <button className="ghost" disabled title={MISSING.export3d}>Haritayı dışa aktar</button>
        </dl>
      )}
      </div>
      {compact ? (
        // Operasyon: only a problem gets a line here, so the 3D view keeps its height.
        // "örnek" is already in the head; the full note is on the 3B Harita tab.
        ((info && !info.available) || error) && (
          <small className="cloud-foot">
            {info && !info.available && "3B bulut dosyası yok (GS_CLOUD_DIR). "}
            {error && <span className="error-inline">{error} </span>}
          </small>
        )
      ) : (
      <small className="cloud-foot">
        {info && !info.available && "3B bulut dosyası yok (GS_CLOUD_DIR). "}
        {error && <span className="error-inline">{error} </span>}
        {points !== null && `${points.toLocaleString("tr-TR")} nokta · `}
        örnek dosya {info?.package ?? ""}; canlı 3B aktarım henüz belirlenmedi. Katmanlar 2B haritayla aynı veriden çizilir; örnek bulut başka bir simülasyon sahnesinden olabilir, yerleri örtüşmeyebilir.
        <span className="axes-key"><i className="ax-x" />x ileri <i className="ax-y" />y sol <i className="ax-z" />z yukarı</span>
      </small>
      )}
    </section>
  );
}
