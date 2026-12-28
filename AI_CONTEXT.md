# AI Context — TURAN BARS

Bu dosya proje açıldığında okunacak kısa ve authoritative bağlamdır. **2026-11-04 ürün yönü:** TURAN Robotics (slogan: Engineering the Future of Autonomy), TURAN BARS ve TURAN Ground. `IKA` repo adı; BÖRÜ tarihsel markadır. Güncel üçlü ürün mimarisi [TURAN_PRODUCT_ARCHITECTURE.md](docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md) içindedir. Tasarım hedefi uygulanmış özellik değildir.

**2026-11-07 çalışma yetkisi:** [DECISION_AUTHORITY.md](docs/01_team/DECISION_AUTHORITY.md) her role günlük geliştirme, yerel ortam ve yeşil CI sonrası `develop` teslim yetkisi verir. Oğuzhan'ın kişisel onayı rutin iş ve Ground iç route/araçları için beklenmez. Paylaşılan ROS/MQTT/Gateway sözleşmesi ilgili alan sahiplerinin ADR ve testleriyle değişir; fiziksel güvenlik ve `main` release kapıları ayrıdır.

**Mevcut sözleşme ile hedef ayrımı:** Okul yazılım tesliminin doğrulama kapsamı `SIMULATION_ONLY`; kısmi fiziksel platformun envanter durumu ayrıca `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION` ve `reported_present_unverified` olarak izlenir. RoboSense Airy 96 öne yatay aday LiDAR, Holybro UM982 çift onboard anten aday GNSS, çoklu RGB/panorama ve çıkarılabilir zemin araştırma modülü ürün hedefidir. Bunlar henüz alınmış, monte edilmiş, kalibre edilmiş veya wire contract'a eklenmiş değildir. [Sensör/GNSS](docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md), [Modül](docs/09_modules/module_standard.md), [Ground](docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md), [Doğrulama](docs/11_testing/TURAN_PRODUCT_VALIDATION.md) belgelerini rol işi öncesi oku. Yeni frame/topic/API/schema ancak kabul edilmiş ADR ile eklenir.

## Kimlik ve Başarı Tanımı

- Teknik proje: **İKA**, otonom paletli keşif roverı.
- Güncel ekip/marka: **TURAN Robotics**; ürün **TURAN BARS** (2026-12-28 kararı; önceki ad "TURAN İKA"). Okul teknik dosyasında `İKA` teknik proje adı kullanılabilir.
- Amaç: hazardous/difficult area exploration, core 3D mapping, mine-aware bounded-area survey ve AI-assisted situational awareness.
- Birincil teslim: fiziksel rover. Donanım/sponsorluk başarısızlığında aynı interface'lerle simulation-based contingency.
- Canonical demo: Ground Station harita hedefi -> Gateway -> Nav2 -> otonom sürüş/haritalama -> perception observation -> rapor/telemetri.
- Physical state (2026-10-25): tracked chassis, mounted motors/drivers, battery, Jetson Orin NX 16 GB, FlySky i6 system and ESP32-class parts are `reported_present_unverified`. Exact identities/ratings and acceptance are incomplete; LiDAR, RGB camera set, GNSS/RTK, IMU, ground detector and field network are not present. Mode is `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`; [CURRENT_HARDWARE_STATE.md](docs/03_hardware/CURRENT_HARDWARE_STATE.md) and BOM are authoritative.

## Freeze v0.1 — ADR Olmadan Değişmez

| Alan | Karar |
| --- | --- |
| Linux host | Ubuntu 24.04.4 LTS, amd64 |
| ROS | ROS 2 Humble |
| Container OS | Ubuntu 22.04 Jammy |
| Simulation | Gazebo Fortress |
| ROS middleware | CycloneDDS |
| Build | colcon |
| Languages | Python 3.10, C++17 |
| Description | URDF/Xacro; tek canonical rover |
| Dev | Docker + VS Code Dev Containers; Git/GitHub |
| Rover içi | ROS 2 only |
| Dış sınır | Rover Gateway: MQTT + WebSocket/API |
| Private remote | Tailscale for API/Gateway/SSH; not primary raw DDS |
| Video | WebRTC veya RTSP; MQTT değil; seçim TBD |

Host/container ayrımı zorunludur: Ubuntu 24.04.4 yalnızca geliştirme hostudur; Humble/Fortress build ve testleri Jammy container içinde yapılır. Host ROS Jazzy sonucu target doğrulaması sayılmaz.

## Current Core

- SLAM/mapping, localization, Nav2, obstacle avoidance, vehicle control.
- Core 3D map + Nav2 için 2.5D traversability; bounded coverage planning.
- GNSS/RTK + IMU + wheel/track encoder fusion.
- Tek 4D/3D LiDAR, minimum tek front RGB camera ve donanımı henüz TBD olan tek mantıksal ground-detector head.
- Minimum front-camera projection ile core colorized 3B point cloud; camera FOV dışı noktalar renksiz kalabilir. Ek kamera sayısı/rolleri ADR-gated'dır.
- Normalize detector reading -> clustered `suspected_hazard` -> uncertainty keep-out -> autonomous replan -> Ground Station survey layers.
- Detection/segmentation -> Jetson ONNX/TensorRT -> stable ROS 2 detections.
- Ground Station: map/target, telemetry, camera, mission status, detections, logs/history.
- Fake -> Gazebo -> real parity.

Bugünkü frozen wire contract minimum bir ön kameradır. Çoklu RGB kamera ve panorama yeni **ürün hedefidir**, henüz active ROS frame/topic veya SDP kabul kanıtı değildir. Robot kol ve Drone Dock gelecekteki modül/ürün fikirleridir; mevcut SDP görevi değildir. Minimum front-camera colorized point cloud mevcut core gereksinimidir.

Safety terminology: `scanned_no_indication` güvenli/temiz/mayından arındırılmış demek değildir; `suspected_hazard` doğrulanmış mayın demek değildir. Rover geçişi kanıt değildir. Current tests simulation/replay/inert targets only; real suspected areas require external competent authority and a separate approved plan.

## Team

| Kişi | Rol | Workspace | Kişisel AI geçmişi |
| --- | --- | --- | --- |
| Oğuzhan Elmas | Captain; Autonomous Robotics + Embedded/Hardware Integration | `workspaces/rover_core/` | `people/oguzhan_elmas/AI_WORKLOG.md` |
| Mustafa İlker Çınar | AI / Perception | `workspaces/ai_perception/` | `people/mustafa_ilker_cinar/AI_WORKLOG.md` |
| Baran Azabağaoğlu | AI / Perception | `workspaces/ai_perception/` | `people/baran_azabagaoglu/AI_WORKLOG.md` |
| Zeynep Çakır | Ground Station / Backend / IoT / Remote Communication | `workspaces/ground_station/` | `people/zeynep_cakir/AI_WORKLOG.md` |
| Nisa Koyak | Elektrik / Elektronik | `workspaces/electrical_electronics/` | `people/nisa_koyak/AI_WORKLOG.md` |
| Ahmet Bağcı | Mechanical Lead; CAD, fabrication and as-built ownership | `workspaces/mechanical/` | `people/ahmet_bagci/AI_WORKLOG.md` |
| Sümeyye Sultan Çetinkaya | Mechanical Design & Module Integration under Ahmet | `workspaces/mechanical/` | `people/sumeyye/AI_WORKLOG.md` |
| Tuna Çakar | Advisor | review / `workspaces/_shared/` | `people/tuna_cakar/AI_WORKLOG.md` |

## Current Simulation-Primary Mode and Physical Pre-Integration

Software roles continue with Fake Rover, Gazebo, synthetic/public/team data or recorded replay so outward contracts do not depend on unfinished wiring. The physical platform items listed above may be measured/identified under controlled pre-integration, but `reported_present_unverified` must not be upgraded to selected/verified/operational without evidence. Target dates are not receipt evidence.

The transition sequence is:

1. Oğuzhan records as-is inventory/photos/nameplates/measurements for the reported-present platform; Nisa reviews electrical interfaces before energization.
2. Accepted manufacturer/part-number BOM revisions and datasheet/CAD packages are handed to Ahmet, with parametric/TBD envelopes for absent hardware.
3. Ahmet leads canonical manufacturable CAD; Sümeyye Sultan Çetinkaya and future mechanical members work under him.
4. Oğuzhan imports reviewed CAD exports into Xacro/URDF/Gazebo and adds per-component plugins/adapters/fault models.
5. Mechanical fabrication and software/simulation proceed in parallel after BOM freeze, exchanging revisioned handoffs.
6. Received/as-built measurements update BOM, CAD and the digital twin; CAD appearance alone is never claimed as real behavior.

Electrical/electronics owner is Nisa Koyak. Required topology is battery/service disconnect -> correctly rated main fuse -> main contactor -> protected branches. The external metal keyed switch commands the low-current control path; it is not assumed to carry traction current. A physical E-stop independently removes propulsion energy. The protected/polarized external charge port requires charger/BMS compatibility and propulsion-disable interlock while charging. Exact ratings, parts, wire sizes and pinouts remain `TBD` until evidence and Nisa's review.

Mechanical interfaces include a rigid/repeatable LiDAR-camera calibration mast, two onboard GNSS/RTK antenna mast positions, and a separate communication mast/feed-through. These physical provisions do not authorize extra ROS frames/topics. Exact antenna topology, camera count and transforms remain TBD/ADR-gated.

## Canonical Package Boundaries

`rover_description`, `rover_simulation`, `rover_bringup`, `rover_interfaces`, `rover_mock`, `rover_gateway`, `rover_localization`, `rover_navigation`, `rover_perception`, `rover_vehicle`.

Custom messages are last resort. Prefer `sensor_msgs`, `geometry_msgs`, `nav_msgs`, `vision_msgs`, `std_msgs`; navigation uses Nav2 actions.

## Canonical Frames and Topics

REP-103: +X forward, +Y left, +Z up. TF: `map -> odom -> base_link`, sensor children `lidar_link`, `imu_link`, `gnss_link`, `camera_front_link`, `camera_front_optical_frame`. Structural static track links `left_track`, `right_track` exist for the Gazebo tracked base (not sensor frames).

Canonical topic registry is `compatibility/topic_contract.yaml`. Key names:

```text
/sensors/lidar/points
/sensors/lidar/scan
/sensors/ground_detector/reading
/sensors/ground_detector/status
/sensors/imu/data
/sensors/gnss/fix
/sensors/odometry/wheel
/sensors/camera/front/image_raw
/sensors/camera/front/camera_info
/localization/pose
/localization/odometry
/mapping/map
/mapping/points
/mapping/traversability
/mapping/survey_state
/mapping/hazard_zones
/cmd_vel_nav
/cmd_vel_teleop
/cmd_vel_selected
/cmd_vel_smoothed
/cmd_vel
/navigation/status
/navigation/survey_route
/mission/survey_status
/vehicle/status
/vehicle/battery
/perception/detections
/perception/ground_anomalies
/perception/scene_report
```

Core mapping includes `/mapping/points` 3D output and `/perception/lidar/colorized_points` minimum front-camera colorized output; `/mapping/map` and `/mapping/traversability` are Nav2-facing 2D/2.5D products. The 3D mapper is GLIM 1.2.2 LiDAR-inertial mapping (ADR 2026-11-04, ROS 1.4.0; sim evidence `EXP_SLAM_003`), with Jetson and field performance still to be measured. ROS contract `1.4.0` (2026-11-04) gives `map -> odom` to `lio_map_bridge` (GLIM LiDAR-inertial mapping), names the `/localization/pose` and `/mapping/points` producers, makes `/sensors/lidar/scan` a level `base_link` slice and declares the private `/glim_ros` namespace; ROS `1.3.0` preserved command/survey interfaces and promoted the existing colorized topic to core; MQTT registry remains `1.1.0`, payload schemas `1.0.0`. Only Collision Monitor publishes final `/cmd_vel`; Humble stale-sensor behavior still requires the independent `rover_vehicle` freshness gate.

## Gateway Contract

Canonical namespace pattern is `rover/{rover_id}/...` with schema `1.0.0`; production examples use rover ID `01`, while development uses the selected runtime profile:
Exact MQTT path/QoS/retain/schema mapping is `compatibility/mqtt_contract.yaml`; payload authority is `interfaces/schemas/`.

- telemetry: `pose`, `status`, `battery`
- perception: `detections`
- mission: `status`
- commands: `navigate`, `stop`, `return_home`

Local coordinates (`map`, x/y/z) and global WGS84 (`latitude/longitude/altitude`) are explicitly labeled and never mixed. UI -> backend JSON -> MQTT -> Gateway -> Nav2 action; status/telemetry reverse the path.

## Ground Station — Zeynep

Zeynep is the sole Ground Station owner. Her daily path is native macOS: frontend, FastAPI, MQTT, WebSocket, DB, map and Fake Rover. Frontend/backend does not import ROS; shared Ubuntu/Linux runs ROS 2/Gazebo and exposes only Gateway/API/MQTT. Tailscale connects private Gateway/API/SSH. Zeynep uses Remote SSH when full ROS/build access is needed; ARM64 Humble `ros-base` on Mac remains optional and is not the main Gazebo path.

## AI Order and Safety

1. Detection/segmentation.
2. Jetson deployment/optimization.
3. Stable `/perception/detections` output.
4. Optional VLM/LLM/agentic layer.

`vLLM` is inference-serving infrastructure, not a model. LLM/VLM never drives motors or bypasses Nav2/safety.

## Required Agent Loop

Start every session with the read-only `bash scripts/check_dev_setup.sh` (fix any `FAIL` per `docs/04_software/TEAM_MACHINE_SETUP.md`). On a clean new session run `bash scripts/sync_develop.sh` so the checkout matches `origin/develop`; never discard a dirty worktree or an active feature task. Read `AGENTS.md`, `docs/03_hardware/CURRENT_HARDWARE_STATE.md` and `docs/04_software/GIT_WORKFLOW.md`; resolve the real human owner through `people/registry.yaml`; read that person's `PROFILE.md`/`AI_WORKLOG.md` and, if registered, `MVP_PLAN.md` (`python3 scripts/show_person_history.py <person>` shows the current MVP; work only on it and update it at the end), role onboarding and `workspaces/<area>/CONTRACT_USAGE.md`; check `PROJECT_STATUS.md`; obey freeze/contracts; open a feature/workspace task; implement/test. Before ending, update technical `ACTIVE_TASK.md`/`STATUS.md`/`WORKLOG.md`/needed `HANDOFF.md` plus the human owner's personal `AI_WORKLOG.md` with detailed evidence. Completed shared work is merged/pushed to `origin/develop` and its commit is recorded. `main` is updated only by an authorized release promotion after release-scope acceptance. Ask for missing hardware model/calibration instead of guessing.

Canonical docs:

- `docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`
- `docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md` (güncel ürün yönü)
- `docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md`
- `docs/04_software/DEVELOPMENT_ENVIRONMENT.md`
- `docs/04_software/GIT_WORKFLOW.md`
- `docs/04_software/TEAM_MACHINE_SETUP.md`
- `docs/03_hardware/CURRENT_HARDWARE_STATE.md`
- `people/README.md` and `people/registry.yaml`
- `docs/08_simulation_gazebo/GAZEBO_ROVER_SPEC.md`
- `docs/11_testing/TEST_AND_EXPERIMENT_STANDARD.md`

## Current TBDs

Exact model/revision/rating and acceptance evidence for reported-present chassis/drive/battery/RC/compute parts; all absent sensor/detector/network selections; detector head count/protocol/effective swath/height/performance; motor driver/encoder protocol; JetPack release; camera count/intrinsics/extrinsics; GNSS receiver/dual-antenna role; Jetson/field validation of the GLIM 3D map and its 2D/2.5D projections; DB/map/video/3D-stream choices; network broker/auth; key switch/contactor/fuse/charge-port/E-stop parts and exact electrical values. Never invent.
