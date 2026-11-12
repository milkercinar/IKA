# Project Status

## 2026-11-07 — ekip karar yetkisi ve Ground entegrasyon engelleri

Oğuzhan, günlük rol kararları ve CI-yeşil `develop` teslimleri için kişisel onay şartını kaldırdı. [Yetki matrisi](docs/01_team/DECISION_AUTHORITY.md) Ground iç API/Fake/salt okunur sim köprüsü, ortak ADR ve release/fiziksel kapıları ayırır. İki ROS Python betiğinin Git execute bit'i bu görevde düzeltildi. ROS 1.4.0, MQTT 1.1.0, schema 1.0.0 değişmedi. `GS-SURVEY-UI-001` PR #23 `4721810` ile `origin/develop` üzerindedir; `GS-SIM-BRIDGE-001` Zeynep'in ayrı feature işidir, bu görev onun test/merge kabulü değildir. Host'ta `nvidia-container-cli` mevcut ancak 2026-11-07 bu oturumda `nvidia-smi` sürücüye erişemedi; GPU hızlanması tekrar ölçülmelidir. Fiziksel hareket/satın alma/gerçek saha yetkisi verilmedi.

Son güncelleme: 2026-11-04 (TURAN ürün yönü dokümanları `4c67692` ile `origin/develop` üzerinde; kod/physical kabulü değildir)

## TURAN ürün hedefi ile bugünkü uygulama ayrımı

TURAN Robotics/TURAN İKA/TURAN Ground modüler ürün yönü 2026-11-04'te belgelendi: sabit paletli platform, sabit otonomi/sensörler ve çıkarılabilir ön görev modülü. İlk modül hedefi zemin araştırmasıdır. RoboSense Airy 96 öne yatay montaj ve Holybro UM982 iki onboard anten **aday**; çoklu RGB kamera/panorama ve modül tanıma **hedef**tir. Okul yazılım gösterimi `SIMULATION_ONLY` doğrulama kapsamındadır. Kısmi fiziksel envanter durumu ayrı olarak `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`/`reported_present_unverified` kalır. Yeni mimari taslağı uygulama, satın alma, CAD veya fiziksel kabul değildir. [Ürün mimarisi](docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md) ve [doğrulama matrisi](docs/11_testing/TURAN_PRODUCT_VALIDATION.md).

**Güncel `develop` kanıtı:** R1-R5 simülasyon ve elle kontrol araçları 2026-10-29 kayıtlarında mevcuttur. R6 2026-11-04'te başladı: sim gövdesi Oğuzhan'ın as-is ölçüleri (1300 × 772 × 486 mm), sim LiDAR Airy 96 aday datasheet profili (öne yatay), sim imajında GLIM 1.2.2; dünya ağaçlık-kayalık toprak açıklık. GLIM entegre edildi (ROS contract 1.4.0): `lio_map_bridge` `map -> odom`, `/localization/pose` ve `/mapping/points` üretir; 2026-11-07'de `map_projection` `/mapping/map` ve `/mapping/traversability`'yi ekledi ve **R6 tamamlandı** (`EXP_SLAM_001`, smoke testinin altı maddesi otomatik). Aynı gün **R7** `rover_vehicle` komut/LiDAR tazelik kilidi simülasyonda tamamlandı (gerçek Humble Collision Monitor fail-open'ına karşı test, canlı Gazebo kesme/geri gelme ölçümü); sıradaki R8. Ground backend v0.1, frontend v0.2 ve Fake Rover v0.2 survey provider'ı `develop` üzerindedir; Fake v0.2 PR #10 merge commit'i `c998a41`dir. Eski 2026-11-01 `IN_REVIEW` kayıtları merge öncesi kesittir. Survey backend/UI, Gazebo geçişi ve full parity tamamlanmadı. Bu dokümantasyon oturumunda runtime çalıştırılmadı; modül/CAN/panorama/RTK/3B map stream tamamlanmış sayılmaz. Aşağıdaki eski tarihli uygulama paragrafları tarihsel kesitlerdir; kod kanıtı için ilgili workspace STATUS ve Git'e bakılır.

**Yeniden üretilmesi gereken eski artefakt:** `IKA_Proje_Teknik_Dosyasi.pdf` (26.10.2026) ve okul proposal'ı TURAN modüler ürün/panorama/Airy/UM982 yönünden önce yazıldı; güncel teknik karar kaynağı olarak kullanılmaz. PDF'ler bu yalnızca Markdown dokümantasyon görevinde değiştirilmedi. `deadlines.pdf` koordinasyon takvimidir, ürün uygulama veya donanım kabul kanıtı değildir.

## Durum

Architecture Freeze v0.1, ROS contract 1.4.0, MQTT registry 1.1.0 ve payload schema 1.0.0 dokümante edildi. Mine-aware bounded-area survey, 3B mapping ve minimum front-camera RGB–LiDAR colorized point cloud current core'dur. **Paletli platform, monte motor/sürücüler, batarya, Jetson Orin NX 16 GB, FlySky i6 sistemi ve ESP32 sınıfı parçalar `reported_present_unverified`; major sensors/detector/network absent; mod `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`dır.** Exact identity/rating/working-state kabulü yoktur. Yazılım Fake/Gazebo parity ile ilerler; physical motion, electrical/vehicle safety acceptance geçene kadar blocked'dır. Jammy/Humble/Fortress image, scaffold, headless world, command graph ve contract kontrolleri daha önce geçti; canonical survey runtime, 3B/colorized mapper, physical detector/CAD/electrical/hardware acceptance henüz çalıştırılmadı.

## Frozen / Tamamlanan Tasarım

- Humble + Jammy + Fortress + CycloneDDS + colcon + Python 3.10/C++17.
- Linux host standardı Ubuntu 24.04.4 LTS amd64; Humble runtime Jammy container olarak ayrıldı.
- Tek rover digital twin ve Fake/Gazebo/Physical contract parity.
- Rover içi ROS 2; dış sınır Gateway MQTT/API/WebSocket; video WebRTC/RTSP.
- Canonical TF/topic contracts; ROS contract 1.4.0 (GLIM `map -> odom`, 2026-11-04), MQTT registry 1.1.0 and independently versioned payload schema 1.0.0.
- `/cmd_vel`, navigation status and vehicle status message types exact; MQTT QoS/retain/stale rules machine-readable.
- Twelve executable JSON Schemas, thirteen valid examples and four negative contract cases validated.
- Role-specific onboarding + `CONTRACT_USAGE.md` files and mandatory end-of-session memory loop.
- Canonical person registry and separate per-person AI activity logs for Oğuzhan, İlker, Baran, Zeynep, Nisa, Ahmet, Sümeyye Sultan Çetinkaya and Tuna; all AI tools must read/write the actual owner's newest-first history, and CI requires a personal log change in every PR.
- 2026-10-16 active role map: İlker + Baran jointly own AI/Perception; Zeynep solely owns Ground Station; Nisa owns Electrical/Electronics. Muhammed Ali is not a project member. Shared technical workspaces never merge personal AI histories.
- Separate, ROS-independent Fake Rover provider architecture designed for no-change Gazebo/physical migration.
- Per-person environment templates and fail-fast runtime tuple validation; no implicit default person/profile.
- Partial physical-platform baseline, exact identification/selection/verification gates, Ahmet-owned CAD handoff and mechanical workspace.
- `CURRENT_HARDWARE_STATE.md` authoritative gate: owner-reported presence is not verification; target delivery dates are not receipt evidence; Fake/Gazebo remains the software baseline.
- External operator/electrical requirements: keyed control, main contactor, coordinated main/branch fusing, independent physical E-stop, protected external charge port and propulsion-disable-while-charging interlock.
- Physical interface requirements: rigid LiDAR-camera calibration mast, two GNSS/RTK antenna mast positions and separate communication mast/feed-through.
- Mode-specific TF ownership, core 3D map, Nav2-facing 2D/2.5D products and raw 4D/3D point-cloud preservation.
- Mine-aware survey terminology/policy: one logical detector head, normalized reading, suspected-hazard event, survey-state grid, keep-out/replan and no safe/cleared inference from no-indication/traversal.
- `SurveyArea` ROS action plus MQTT survey command/status/anomaly/route schemas; Fake/Gazebo/future Physical parity.
- Custom Humble launch enforcing Nav2 controller+behaviors/local-teleop -> mux -> smoother -> Collision Monitor -> final `/cmd_vel`; live graph confirms Collision Monitor is the only final publisher.
- Python/rclpy Gateway v1 baseline with required local-map pose and WGS84 activation gate.
- Tek LiDAR + IMU + GNSS + odometry + minimum front RGB camera + requirement-only single logical ground detector current sensor seti; physical sensor models do not yet exist in inventory.
- macOS Ground Station ve Tailscale/Remote SSH entegrasyon yolu.
- AI safety boundary ve dataset/experiment standardı.
- Minimum front-camera RGB–LiDAR colorization core; ek kamera coverage ve semantic enrichment advanced/ADR-gated.
- `ika-dev-sim` target image build; Humble package resolution; ten-package target colcon scaffold build; Fortress 6.18.0 headless empty-world smoke test.
- Rover Core X11 display/socket path, simulation/control acceptance split and CI-enforced ROS command-authority contract.
- Global absolute ROS-topic policy; developer isolation through registered ROS domain/Gazebo partition profiles. Humble stale-LiDAR fail-open behavior is explicit; the `rover_vehicle` command/LiDAR freshness interlock closes it in simulation (R7) and physical motion stays gated on bench acceptance.
- Shared CycloneDDS config explicitly reserves 32 automatic participant indices so the multi-process Nav2 graph and acceptance checker can coexist; raw DDS remains private to rover/development networks.
- Team Git baseline is `origin/develop`: every completed role/AI task must be merged and pushed there. `main` is release-only and advances from `develop` only after the declared release acceptance passes.
- Devcontainers advertise GPU as optional; no-GPU hosts remain supported. L1 temporary rover envelope values are centralized in `config/simulation/sandbox_dimensions.yaml` and remain simulation-only.

## Şimdi Başlatılabilir İlk İşler

1. Oğuzhan: R2 Fortress world/spawn/`/clock`, R3 simüle LiDAR/IMU/GNSS/kamera + sentetik zemin dedektörü, R4 gerçek palet fiziği + `rover_vehicle` watchdog ve R5 lokal EKF (`odom -> base_link` tek yayıncı, `/localization/odometry`) DONE (2026-10-28, `ros2 launch rover_bringup sim.launch.py`; sim image DART 6.13 build içerir, yeniden build gerekir); sıradaki **R6** 3B/2D/2.5D mapping, R7-R8 güvenli sürüş/Nav2 kabulü, R13-R14 survey/hazard, R9 Gateway, R15 ön RGB-LiDAR renkli bulut ve R10-R12 tam entegrasyon/sim sürümü. 2026-11-04'te TURAN ürün dilimleri T1-T5 (Airy aday FoV, modül durumu, görev komutları, GNSS heading/RTK, 3B parça aktarımı) R12 sonrasına ayrı ADR-gated hat olarak eklendi. Fiziksel H hattı koşullu ve paraleldir.
2. İlker/Baran: görev sahibini ayrı belirleyerek normalized reading -> anomaly clustering için sentetik dataset/metric baseline; visual detection hattını paralel korumak.
3. Zeynep: single `RoverTransport` + separate `rover_mock`; survey polygon/status/anomaly/route Fake senaryoları ve katmanlı UI.
4. Nisa: as-is battery/driver/Jetson/RC electrical identification; keyed control-contactor-fuse-E-stop-charge-interlock schematic and acceptance plan; exact values evidence-gated.
5. Ahmet/Sümeyye Sultan Çetinkaya: existing tank as-is measurement/CAD, external service panel, LiDAR-camera mast, two GNSS mast positions, communication mast and parametric detector mount; absent hardware interfaces `TBD/not-for-fabrication`.
6. Ortak: schema-valid broker-backed Fake Rover survey; ardından Gazebo 3B map + anomaly + replanning entegrasyonu.

Her kişi başlamadan önce kendi `compatibility/env/<kisi>.env.example` dosyasını `.env` yapıp runtime profile validator'ını çalıştırır. Fake/Gazebo deneyleri ilgili mode ile; fiziksel çalışma ise exact `reported_present_unverified/verified` bileşen durumu ve acceptance evidence ile kaydedilir.

## Entegrasyon Milestone'u

Her 1–2 haftada canonical mine-aware survey senaryosu test edilir: UI local-map polygon -> survey command -> 3B map + coverage -> synthetic/normalized detector indication -> suspected-hazard keep-out -> autonomous replan -> candidate route/status/anomaly report UI. Sonuç “cleared/safe area” olarak adlandırılmaz.

## Blockers / TBD

- Mission payload/dimensions/speed/runtime/environment/budget and term dates.
- Exact identities/ratings/acceptance for reported-present chassis, motors/drivers, battery, FlySky receiver and Jetson carrier/storage/cooling; encoder presence/protocol.
- LiDAR, ground detector/head count/protocol, RGB camera count/models, GNSS/RTK receiver topology, IMU and field-network selections/receipt.
- Key switch, contactor, fuses, E-stop, charge port/charger/BMS/interlock, wire/connectors and physical electrical acceptance evidence; owner Nisa, values TBD.
- Jetson board image/JetPack/CUDA/TensorRT matrisi.
- Jetson/field validation of GLIM 3D mapping and scan projection (sim choice done, ADR 2026-11-04), 2.5D traversability implementation and map-stream transport.
- Detector effective swath/height/speed/soil/EMI response, normalization/calibration, mount geometry and survey policy thresholds.
- WebRTC vs RTSP; SQLite vs PostgreSQL; MapLibre vs Leaflet.
- Motor protocol/limits, network security/auth and broker deployment.
- `rover_vehicle` command/LiDAR freshness interlock: implemented and accepted in simulation (R7, 2026-11-07); physical timeout values and bench stop acceptance remain open; physical motion remains blocked.
- GitHub branch protection is active and API-verified (2026-10-09): `main` needs PR + green `validate`; `develop` needs green `validate`; default branch is `develop`. Baran's collaborator invitation is still pending; Nisa, Ahmet, Sümeyye Sultan Çetinkaya and advisor GitHub access is TBD. Every member sets up once with `docs/04_software/TEAM_MACHINE_SETUP.md` and starts each session with the read-only `bash scripts/check_dev_setup.sh`.
- LiDAR-camera mast extrinsics, two-GNSS baseline/role and all real calibration measurements.

Bu değerler gelmeden model/driver/calibration sayıları uydurulmaz.

## Paylaşılabilir Proje Teknik Dosyası

[IKA_Proje_Teknik_Dosyasi.pdf](IKA_Proje_Teknik_Dosyasi.pdf) (v0.2, 26.10.2026), 25.10.2026 current hardware-state kanıtına dayanan tek dosyalık dış okuyucu özetidir; TURAN ürün yönünden önce yazıldığı için yukarıdaki notta belirtildiği gibi yeniden üretilene kadar güncel karar kaynağı değildir. Özellikle Ahmet/Sümeyye'nin as-is ölçüm, CAD, modül montajı/imalat ve as-built teslimini; Nisa'nın güç, sigorta, kontaktör, E-stop, dış şarj, kablo/EMI ve fiziksel kabul kapılarını öne alır. ROS/Gateway/Ground/AI iletişim akışı da sistem bağlamı olarak yer alır. Belge seçilmiş veya teslim alınmış parça, elektriksel güvenlik kabulü veya fiziksel performans kanıtı değildir; canonical state/contract değiştiğinde yeniden üretilmelidir.

## Ground Station ürün düzeni ve Fake Rover v0.1 incelemesi

Oğuzhan'ın 26.10.2026 isteğiyle Zeynep'in `GS-FAKE-001` PR #2 Fake Rover v0.1 commitleri güncel `develop` ile shared entegrasyon görevinde incelenip `1a14dc2` commit'iyle `origin/develop`a alındı; PR GitHub'da MERGED ve feature/develop CI başarılı. Ground Station ürün kodu `ground_station/backend/` (FastAPI, tek RoverTransport, MQTT/WebSocket) ve `ground_station/frontend/` (React/equivalent UI) altında gelişir; ayrı Fake Rover `ros2_ws/src/rover_mock/standalone/` kalır. Python uygulaması başına `pyproject.toml` ve committed `uv.lock` aynı klasördedir; `.venv`/`.env` commit edilmez. V0.1 yalnız navigate/stop/return-home ile beş dış MQTT topic'ini uygular; survey/anomaly/route, backend/UI, broker-backed bu oturum testi ve Gazebo/Physical parity tamamlanmış değildir. Bu düzen ROS/MQTT/TF wire contract'ını değiştirmez. [Ürün yerleşimi](ground_station/README.md) ve [Zeynep handoff](workspaces/ground_station/HANDOFF.md) sonraki görevi tarif eder.

## Haftalık Takvim Artefaktı

Oğuzhan'ın 2026-10-25 isteğiyle [deadlines.pdf](deadlines.pdf) ayrı bir işaretlenebilir koordinasyon artefaktı olarak eklendi: 26 Ekim 2026 - 31 Ocak 2027, Otonom/AI/Ground/Elektrik/Mekanik sayfaları ve 12 ortak kesişme kapısı. Yazılım/simülasyon hedefi 31 Aralık 2026, fiziksel entegrasyon hedefi 31 Ocak 2027'dir. Büyük sensörlerin Aralık başında gelişi yalnız plan varsayımıdır; kabul edilmiş/teslim alınmış donanım olarak okunmaz. PDF kutuları iş/kanıt tamamlandıkça işaretlenir; teknik kaynak gerçekliği `CURRENT_HARDWARE_STATE.md`, workspace ve deney kayıtlarıdır. 2026-10-28'de [Oğuzhan MVP planı](people/oguzhan_elmas/MVP_PLAN.md) PDF Otonom W01-W14/G01-G12 hedeflerine eşlendi: R2 ilk iş, R7/R8 survey hareketinden önce, R15 front RGB-LiDAR core çıktısı, H2-H4 Ocak fiziksel işleri koşullu. Bu planlama bir Gazebo/runtime kabulü veya PDF kutularının tamamlandığı anlamına gelmez; frozen contract değişmedi.
