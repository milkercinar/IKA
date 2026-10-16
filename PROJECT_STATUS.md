# Project Status

Son güncelleme: 2026-10-16

## Durum

Architecture Freeze v0.1, ROS contract 1.2.0, MQTT registry 1.1.0 ve payload schema 1.0.0 dokümante edildi. Mine-aware bounded-area survey ve 3B mapping current core'a alındı. **Fiziksel rover/dedektör donanımı, canonical exact donanım seçimi, sipariş veya teslim kaydı yoktur; aktif çalışma modu `SIMULATION_ONLY`dır.** Oğuzhan donanımın geldiğini açıkça bildirip canonical hardware-state/BOM dosyalarını güncelleyene kadar bütün roller Fake/Gazebo/replay ile ilerler. Mimari belgelerdeki component kategorileri envanter değildir. Jammy/Humble/Fortress sim image build, önceki 10-package scaffold build, headless empty-world ve canonical ROS velocity publisher graph testleri geçti; yeni survey custom interfaces ve ground-detector frame Humble container'da build/test edildi, schema/repository/contract/workflow/hardware-state kontrolleri geçti. Canonical survey runtime, 3B mapper, physical detector/CAD/hardware testleri henüz çalıştırılmadı.

## Frozen / Tamamlanan Tasarım

- Humble + Jammy + Fortress + CycloneDDS + colcon + Python 3.10/C++17.
- Linux host standardı Ubuntu 24.04.4 LTS amd64; Humble runtime Jammy container olarak ayrıldı.
- Tek rover digital twin ve Fake/Gazebo/Physical contract parity.
- Rover içi ROS 2; dış sınır Gateway MQTT/API/WebSocket; video WebRTC/RTSP.
- Canonical TF/topic contracts; ROS contract 1.2.0, MQTT registry 1.1.0 and independently versioned payload schema 1.0.0.
- `/cmd_vel`, navigation status and vehicle status message types exact; MQTT QoS/retain/stale rules machine-readable.
- Twelve executable JSON Schemas, thirteen valid examples and four negative contract cases validated.
- Role-specific onboarding + `CONTRACT_USAGE.md` files and mandatory end-of-session memory loop.
- Canonical person registry and separate per-person AI activity logs for Oğuzhan, İlker, Baran, Zeynep, Nisa, Ahmet, Sümeyye and Tuna; all AI tools must read/write the actual owner's newest-first history, and CI requires a personal log change in every PR.
- 2026-10-16 active role map: İlker + Baran jointly own AI/Perception; Zeynep solely owns Ground Station; Nisa owns Electrical/Electronics. Muhammed Ali is not a project member. Shared technical workspaces never merge personal AI histories.
- Separate, ROS-independent Fake Rover provider architecture designed for no-change Gazebo/physical migration.
- Per-person environment templates and fail-fast runtime tuple validation; no implicit default person/profile.
- No-hardware baseline, exact BOM selection gates, Ahmet-owned CAD handoff and mechanical workspace.
- `CURRENT_HARDWARE_STATE.md` authoritative gate: requirements/categories are not inventory; no hardware claim until Oğuzhan explicitly records arrival; current work is Fake/Gazebo/replay only.
- Mode-specific TF ownership, core 3D map, Nav2-facing 2D/2.5D products and raw 4D/3D point-cloud preservation.
- Mine-aware survey terminology/policy: one logical detector head, normalized reading, suspected-hazard event, survey-state grid, keep-out/replan and no safe/cleared inference from no-indication/traversal.
- `SurveyArea` ROS action plus MQTT survey command/status/anomaly/route schemas; Fake/Gazebo/future Physical parity.
- Custom Humble launch enforcing Nav2 controller+behaviors/local-teleop -> mux -> smoother -> Collision Monitor -> final `/cmd_vel`; live graph confirms Collision Monitor is the only final publisher.
- Python/rclpy Gateway v1 baseline with required local-map pose and WGS84 activation gate.
- Tek LiDAR + IMU + GNSS + odometry + front RGB camera + requirement-only single logical ground detector current sensor seti; no physical model exists.
- macOS Ground Station ve Tailscale/Remote SSH entegrasyon yolu.
- AI safety boundary ve dataset/experiment standardı.
- RGB–LiDAR fusion optional advanced olarak ayrıldı.
- `ika-dev-sim` target image build; Humble package resolution; ten-package target colcon scaffold build; Fortress 6.18.0 headless empty-world smoke test.
- Rover Core X11 display/socket path, simulation/control acceptance split and CI-enforced ROS command-authority contract.
- Global absolute ROS-topic policy; developer isolation through registered ROS domain/Gazebo partition profiles. Humble stale-LiDAR fail-open behavior is explicit and physical motion is gated on future `rover_vehicle` command/LiDAR freshness interlocks.
- Shared CycloneDDS config explicitly reserves 32 automatic participant indices so the multi-process Nav2 graph and acceptance checker can coexist; raw DDS remains private to rover/development networks.
- Team Git baseline is `origin/develop`: every completed role/AI task must be merged and pushed there. `main` is release-only and advances from `develop` only after the declared release acceptance passes.
- Devcontainers advertise GPU as optional; no-GPU hosts remain supported. L1 temporary rover envelope values are centralized in `config/simulation/sandbox_dimensions.yaml` and remain simulation-only.

## Şimdi Başlatılabilir İlk İşler

1. Oğuzhan: mevcut R2/R3 digital twin akışına generic `ground_detector_link`, sentetik detector adapter ve core 3B mapping tasarımını eklemek; sonra coverage/keep-out/replan MVP'leri.
2. İlker/Baran: görev sahibini ayrı belirleyerek normalized reading -> anomaly clustering için sentetik dataset/metric baseline; visual detection hattını paralel korumak.
3. Zeynep: single `RoverTransport` + separate `rover_mock`; survey polygon/status/anomaly/route Fake senaryoları ve katmanlı UI.
4. Nisa: unknown-input detector power/interface/EMI requirement matrix; exact değerler TBD.
5. Ahmet/Sümeyye: yalnız generic parametric single-head mount concept (`not-for-fabrication`); canonical CAD accepted BOM'u bekler.
6. Ortak: schema-valid broker-backed Fake Rover survey; ardından Gazebo 3B map + anomaly + replanning entegrasyonu.

Her kişi başlamadan önce kendi `compatibility/env/<kisi>.env.example` dosyasını `.env` yapıp runtime profile validator'ını çalıştırır. Deneylerde hardware alanı şimdilik `none`, mode ise `Fake` veya `Gazebo` olarak yazılır.

## Entegrasyon Milestone'u

Her 1–2 haftada canonical mine-aware survey senaryosu test edilir: UI local-map polygon -> survey command -> 3B map + coverage -> synthetic/normalized detector indication -> suspected-hazard keep-out -> autonomous replan -> candidate route/status/anomaly report UI. Sonuç “cleared/safe area” olarak adlandırılmaz.

## Blockers / TBD

- Mission payload/dimensions/speed/runtime/environment/budget and term dates.
- All physical hardware selections: chassis, motors/encoders/drivers, battery/power/safety, compute, LiDAR, ground detector/head count/protocol, RGB camera, GNSS/RTK, IMU and network.
- Power/E-stop architecture, exact electrical values and physical acceptance evidence; owner Nisa'dır fakat hardware inputs hâlâ TBD'dir.
- Jetson board image/JetPack/CUDA/TensorRT matrisi.
- Exact point-cloud-to-scan projection, core 3D mapping stack, 2.5D traversability implementation and map-stream transport.
- Detector effective swath/height/speed/soil/EMI response, normalization/calibration, mount geometry and survey policy thresholds.
- WebRTC vs RTSP; SQLite vs PostgreSQL; MapLibre vs Leaflet.
- Motor protocol/limits, network security/auth and broker deployment.
- `rover_vehicle` command/LiDAR freshness interlock implementation and measured timeout/stop acceptance; physical motion remains blocked.
- GitHub branch protection is active and API-verified (2026-10-09): `main` needs PR + green `validate`; `develop` needs green `validate`; default branch is `develop`. Baran's collaborator invitation is still pending; Nisa, Ahmet, Sümeyye and advisor GitHub access is TBD. Every member sets up once with `docs/04_software/TEAM_MACHINE_SETUP.md` and starts each session with the read-only `bash scripts/check_dev_setup.sh`.
- Gerçek calibration ölçümleri.

Bu değerler gelmeden model/driver/calibration sayıları uydurulmaz.
