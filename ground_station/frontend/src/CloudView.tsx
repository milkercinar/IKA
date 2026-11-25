// 3D view of the colored LiDAR cloud (/perception/lidar/colorized_points),
// drawn with Three.js. Each point has x, y, z (metres) and a colour taken from
// the front camera; only points the camera sees are in the file.
//
// Coordinates are the "map" frame, REP-103: x forward, y left, z UP.
// Three.js puts "up" on the y axis by default, so the camera is told that z is
// up (camera.up = 0,0,1) and the grid is turned to lie on the x-y ground.
// The rover marker uses the same local_map pose as the 2D map, so both views agree.
//
// Mouse: left drag turns, right drag (or two fingers) moves, wheel zooms.
import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { PLYLoader } from "three/addons/loaders/PLYLoader.js";
import { cloudUrl, getCloud, type CloudInfo } from "./api";
import type { LocalPose } from "./types";

const POINT_SIZE_M = 0.06;

interface Scene3D {
  renderer: THREE.WebGLRenderer;
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  controls: OrbitControls;
  rover: THREE.Group;
  cloud: THREE.Points | null;
}

// Put the camera behind-left of the cloud's middle, looking down at it.
// A few far, lonely points make the bounding sphere big, so we go a bit closer than it.
function frameCloud(s: Scene3D) {
  if (!s.cloud) return;
  const sphere = s.cloud.geometry.boundingSphere ?? new THREE.Sphere();
  const r = Math.max(sphere.radius, 2);
  s.controls.target.copy(sphere.center);
  s.camera.position.copy(sphere.center).add(new THREE.Vector3(-r * 0.55, -r * 0.5, r * 0.4));
  s.camera.near = r / 200;
  s.camera.far = r * 20;
  s.camera.updateProjectionMatrix();
  s.controls.update();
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

export default function CloudView({ pose }: { pose: LocalPose | null }) {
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

    three.current = { renderer, scene, camera, controls, rover, cloud: null };

    const resize = () => {
      const { clientWidth: w, clientHeight: h } = el;
      renderer.setSize(w, h);
      camera.aspect = w / Math.max(h, 1);
      camera.updateProjectionMatrix();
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

  return (
    <section className="panel map-card">
      <div className="map-head">
        <h2>
          3B renkli bulut <span>map · z yukarı</span>
          {info?.simulated !== false && <span className="sim-tag">simulated</span>}
        </h2>
        <div className="cloud-files">
          {info?.files.map((f) => (
            <button key={f.name} className={f.name === file ? "tab on" : "tab"} onClick={() => setFile(f.name)}>
              {f.label}
            </button>
          ))}
          <button className="tab" onClick={() => three.current && frameCloud(three.current)}>Ortala</button>
        </div>
      </div>
      <div className="cloud-wrap" ref={holder} />
      <small className="cloud-foot">
        {info && !info.available && "3B bulut dosyası yok (GS_CLOUD_DIR). "}
        {error && <span className="error-inline">{error} </span>}
        {points !== null && `${points.toLocaleString("tr-TR")} nokta · `}
        örnek dosya {info?.package ?? ""}; canlı 3B aktarım henüz belirlenmedi
        <span className="axes-key"><i className="ax-x" />x ileri <i className="ax-y" />y sol <i className="ax-z" />z yukarı</span>
      </small>
    </section>
  );
}
