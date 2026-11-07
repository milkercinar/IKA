# Oğuzhan Elmas — Rover Core Onboarding

**Yetki devri (2026-11-07):** [DECISION_AUTHORITY.md](DECISION_AUTHORITY.md) rol sahiplerine günlük karar, kendi planı ve CI-yeşil `develop` teslim yetkisi verir. Captain genel mikro-onay kapısı değildir; Rover Core'u etkileyen ADR'de teknik owner olarak yer alır. `main` release ve fiziksel güvenlik kapıları ayrı kalır.

Role: captain; Autonomous Robotics + Embedded/Hardware Integration.

## TURAN modüler ürün handoff'u (2026-11-04)

Önce [ürün mimarisi](../00_overview/TURAN_PRODUCT_ARCHITECTURE.md), [Airy/UM982/RGB tasarımı](../03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md), [modül standardı](../09_modules/module_standard.md), [Ground gereksinimi](../07_ground_station/TURAN_GROUND_REQUIREMENTS.md) ve [sim kabul matrisi](../11_testing/TURAN_PRODUCT_VALIDATION.md) oku. Bunlar yeni ürün hedefidir; R1-R5 generic sim başarısı Airy/UM982/modül/panorama kanıtı değildir. Yazılım gösterimi `SIMULATION_ONLY`; kısmi fiziksel platform state'i ayrı izlenir.

Oğuzhan sabit otonomi/platform ve tek canonical Xacro/Gazebo sahibi olarak modülsüz navigasyonu korur; zemin modülü `lock/health/calibration/capability` kapısından geçerse `SurveyArea`yı etkinleştirecek mimariyi tasarlar. Modüle göre Nav2 footprint, hız ve keep-out yalnız ölçümlü profille, durarak ve güvenli geçiş testiyle değişir. Nisa'dan güç/CAN/EMI ve E-stop sınırı; Ahmet'ten revizyonlu ön bağlantı, Airy yatay FoV/örtme, GNSS baseline ve as-built; İlker/Baran'dan kamera/renklendirme/veri yükü; Zeynep'ten komut/telemetri ve 3B transfer ihtiyaçlarını alır. Airy 96/UM982 seçimi, ek kamera frame'leri, GNSS heading, modül tel arayüzü ve yeni komutlar için ayrı ADR + parity/test paketi açar; `compatibility/*` dosyasını bu taslak uğruna değiştirmez.

## Mandatory Read Order

1. Root `AI_CONTEXT.md`, `AGENTS.md`, `PROJECT_STATUS.md`.
   Before any hardware statement, read `docs/03_hardware/CURRENT_HARDWARE_STATE.md`.
2. `docs/02_system_architecture/SYSTEM_ARCHITECTURE.md`.
3. Canonical uppercase Interface v1, TF convention and ROS 2 interface contract.
4. `compatibility/versions.yaml`, `host_profiles.yaml`, `runtime_profiles.yaml`, `frames.yaml`, `topic_contract.yaml`, `qos_profiles.yaml`, `hardware_interfaces.yaml`.
5. `docs/08_simulation_gazebo/GAZEBO_ROVER_SPEC.md`.
6. `docs/03_hardware/HARDWARE_SELECTION_AND_BOM.md`, `HARDWARE_TO_CAD_HANDOFF.md` and Digital Twin Fidelity Plan.
7. `workspaces/rover_core/README.md`, `CONTRACT_USAGE.md`, `STATUS.md`, `ACTIVE_TASK.md`, `HANDOFF.md`; for CAD interaction also read `workspaces/mechanical/HANDOFF.md`.
8. `people/registry.yaml`, `people/oguzhan_elmas/PROFILE.md` and the newest entry in `people/oguzhan_elmas/AI_WORKLOG.md`.
9. `docs/00_overview/MINE_AWARE_AREA_SURVEY.md`, `docs/01_team/MINE_SURVEY_ROLE_PLAN.md`, `docs/05_autonomy/AREA_SURVEY_AND_HAZARD_ROUTING.md`, `docs/03_hardware/GROUND_DETECTOR_REQUIREMENTS.md` and `docs/16_safety/MINE_AWARE_SURVEY_SAFETY.md`.

## Environment

- Host: Ubuntu 24.04.4 LTS amd64.
- Runtime: Ubuntu 22.04 Jammy container, ROS 2 Humble, Fortress, CycloneDDS.
- Personal profile: `oguzhan` = domain 41, partition `ika_oguzhan`, rover ID `ika-dev-oguzhan`.
- Never use host Jazzy artifacts as Humble acceptance evidence.

## Owned Boundaries

- `rover_description`, `rover_simulation`, `rover_bringup`, `rover_localization`, `rover_navigation`, `rover_vehicle`.
- ROS side of `rover_gateway`; MQTT/schema changes remain shared-contract work.
- Physical driver adapters and safe hardware bring-up.
- Core 3D mapper integration, 2.5D traversability, bounded coverage planner, `SurveyArea` orchestration, hazard-zone keep-out/replan and survey Gateway ROS side.
- Ground-detector adapter/time/TF/health boundary and synthetic Gazebo detector. İlker/Baran own evidence filtering/clustering; Nisa owns electrical/EMI; Mechanical owns physical mount after BOM gate.
- As-is inventory/evidence and exact BOM coordination for the reported-present tank/drive/battery/Jetson/RC/ESP32 platform; major sensors and safety/charging components remain unselected or absent.
- Cross-team integration of Nisa's keyed-control/contactor/fuse/E-stop/charge-interlock design and Ahmet's external panel/LiDAR-camera/two-GNSS/communication-mast CAD into URDF/Gazebo/as-built records.

## Contract Use

- Sensor/Gazebo/physical adapters publish the exact topics/types/frames in `compatibility/topic_contract.yaml`.
- Local EKF owns `odom -> base_link`; `lio_map_bridge` (GLIM) owns `map -> odom` only in mapping/SLAM-localization modes (ROS 1.4.0). Future GNSS-global mode is mutually exclusive.
- Nav2 `controller_server` and `behavior_server` publish only `/cmd_vel_nav`; authorized teleop publishes `/cmd_vel_teleop`; mux -> smoother -> Collision Monitor alone produces final `/cmd_vel`. Start navigation through `rover_navigation/launch/safe_navigation.launch.py`, never Humble's upstream navigation launch directly. Do not add a ROS namespace argument: canonical topics are global absolute; isolation uses the registered domain/partition profile.
- Humble Collision Monitor ignores stale LiDAR input. Before physical movement, implement and verify `rover_vehicle` fail-safe command and `/sensors/lidar/scan` freshness interlocks; exact timeouts remain TBD until measured.
- Vehicle layer consumes final `/cmd_vel`, enforces watchdog/selected-hardware limits, and publishes exact vehicle status/battery messages. Physical E-stop remains separate.
- Power/charge/interlock health uses existing `/vehicle/status` and `/vehicle/battery`; do not invent public topics. The external key is not a direct software command and physical motion remains blocked until Nisa's electrical acceptance and Rover Core interlocks pass.
- `/perception/lidar/colorized_points` is the ROS 1.3.0+ core minimum output using the front camera. Additional camera frames/topics require ADR; two physical GNSS mounts do not change canonical `gnss_link` before exact receiver topology is accepted.
- Gateway translates Nav2/action/status and ROS telemetry to `compatibility/mqtt_contract.yaml`; it does not invent a second schema.
- Survey chain is exact: `/sensors/ground_detector/reading` -> `/perception/ground_anomalies` -> `/mapping/hazard_zones`; coverage owns `/mapping/survey_state`, planner owns `/navigation/survey_route`, orchestrator owns `/mission/survey_status`. `SurveyArea` is the long-running action.
- `scanned_no_indication` is not safe/cleared and `suspected_hazard` is not a confirmed mine. Valid indication creates a keep-out/replan; continue reachable coverage without per-event approval, never force a no-route crossing.

Fake, Gazebo and physical implementations may replace drivers/adapters only. Topic, type, frame, QoS and Gateway semantics remain identical.

## First Implementation Tasks

The ordered, testable plan of all of Oğuzhan's work (Rover Core R-MVPs and captain K-items) is [people/oguzhan_elmas/MVP_PLAN.md](../../people/oguzhan_elmas/MVP_PLAN.md). It is authoritative for order and acceptance; the list below is the background summary. Run `python3 scripts/show_person_history.py oguzhan` to see the current MVP.

Root [deadlines.pdf](../../deadlines.pdf) sets W01-W14 Otonom target weeks and G01-G12 shared gates. The MVP plan contains the exact crosswalk and acceptance criteria. **R1-R5 2026-10-29 kayıtlarında tamamlandı; sıradaki R6 3B haritalamadır.** Sonraki sıra `R6 → R7 → R8 → R13 → R14 → R9 → R15 → R10 → R11 → R12`; güncel MVP kaydını her oturumda ayrıca oku. R7/R8 safety/Nav2 acceptance precedes moving survey missions. The software target is 31 December 2026; H1 is a separate evidence track, while H2-H4 January physical steps remain gated on actual receipts, CAD and Nisa's electrical approval. Target weeks never mark an MVP complete by themselves.


1. Copy `compatibility/env/oguzhan.env.example` to `.env` and run `bash compatibility/validate_runtime_env.sh .env`.
2. Check `PROJECT_STATUS.md` and Rover Core `STATUS.md`: the Humble/Fortress sim image and ten package scaffolds passed on 2026-10-07. Rebuild only after relevant Docker/dependency changes; do not repeat work just because a new chat starts.
3. Build the clearly labeled L1 tracked rover (Fortress TrackedVehicle) and canonical `/clock`/TF/sensor flow. It remains simulation-only evidence until reviewed CAD/as-built correlation; no unmeasured physical limit/calibration claim is allowed.
4. Use GLIM LiDAR-inertial 3D mapping (ROS 1.4.0) and its 2D/2.5D projections for Nav2. Complete `rover_vehicle` freshness and Nav2/teleop command-chain acceptance before moving survey missions; then add coverage, anomaly keep-out/replan and Gateway/Fake parity entirely in simulation.
5. Validate Nav2/teleop safety separately with `ros2 run rover_navigation check_velocity_authority.py --full-chain` while the canonical simulation stack is running.
6. Integrate AI's minimum front-camera RGB-LiDAR colorization as core R15, and run simulation-mode `EXP_SLAM_###`, `EXP_SURVEY_###`, `EXP_GROUND_###`, `EXP_NAV_###` and `EXP_FUSION_###`; record the actual mode and hardware state rather than `none` by default.
7. In separate gated physical tasks, identify reported-present parts, receive Nisa/Ahmet handoffs, replace only evidence-backed placeholders, then correlate against as-built hardware.

## Forbidden

Do not choose sensor models, calibration, covariance, motor protocol/limits or electrical values without real data. Do not describe hardware as selected/ordered/in transit/received until Oğuzhan changes canonical state. Do not rename topics/frames, publish a second command path, drive motors outside safety, or expose DDS remotely.

## Git Delivery

On a clean new chat run `bash scripts/sync_develop.sh`, then create the Rover Core feature branch from updated `develop`. After tests and memory records, integrate/push the result to `origin/develop` so every teammate/AI can load it. As captain, Oğuzhan may promote `develop` to `main` only as a separate release after the declared integration/acceptance suite passes; normal Rover Core work never goes directly to `main`.

## Mandatory End-of-Task Record

Before the AI chat ends: update `ACTIVE_TASK.md` checkpoint/result, `STATUS.md`, append `WORKLOG.md`, create/update `HANDOFF.md` for dependencies, and update `PROJECT_STATUS.md`/`DECISIONS.md` when cross-cutting. Then prepend a detailed record to `people/oguzhan_elmas/AI_WORKLOG.md` using the template in `people/_template/`; state the AI tool separately from Oğuzhan as human owner. Record changed files, exact tests, unrun tests, host/container, branch/commit/share state, unresolved TBDs and one concrete next step. This personal entry is mandatory even when the technical workspace log was also updated.
