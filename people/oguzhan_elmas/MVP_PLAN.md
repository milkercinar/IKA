# Oğuzhan Elmas — MVP Planı

Current MVP: R2
Son güncelleme: 2026-10-25
Çalışma modu: `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION` ([CURRENT_HARDWARE_STATE.md](../../docs/03_hardware/CURRENT_HARDWARE_STATE.md))

Bu dosya Oğuzhan'ın bütün işlerinin sıralı, küçük ve tek tek test edilebilir MVP'lere bölünmüş halidir. Hangi AI (AI araçları) açılırsa açılsın **nerede kalındığını ve sıradaki işi buradan okur.** Ayrıntılı geçmiş [AI_WORKLOG.md](AI_WORKLOG.md) içindedir; bu dosya ileriye dönük plandır.

## AI Oturum Kuralları

1. Oturum başında `python3 scripts/show_person_history.py oguzhan` çalıştır; çıktıdaki `Current MVP` ve son günlük kaydı kullanıcıya bir cümleyle özetle.
2. Kullanıcı başka bir şey istemedikçe yalnız `Current MVP` üzerinde çalış. R (Rover Core) hattında aynı anda tek MVP `IN_PROGRESS` olur. K (kaptan) maddeleri kod dışıdır; yeri gelince kullanıcıya hatırlat.
3. İşe başlarken MVP'yi `NEXT` → `IN_PROGRESS` yap; branch adı `feature/<alan>-<mvp-id>-<kısa-ad>` olsun (ör. `feature/simulation-r1-description`).
4. Kabul kriterlerini kutu kutu işaretle. Bir kriter gerçekten çalıştırılıp geçmeden `[x]` yapılmaz.
5. Oturum biterken MVP bölümündeki **Son oturum** satırını güncelle (ne yapıldı, ne kaldı, tek sonraki adım) ve kişisel `AI_WORKLOG.md` kaydında MVP ID'sini yaz.
6. Bütün kriterler geçince MVP'yi `DONE` yap, tabloyu güncelle, `Current MVP` satırını sıradakine çevir ve onu `NEXT` yap.
7. Plan değişikliği (MVP ekleme, bölme, sıra değiştirme) yalnız Oğuzhan'ın onayıyla yapılır ve günlüğe yazılır. `GATED` MVP'ler Oğuzhan açıkça açmadan başlatılmaz.

Durumlar: `DONE`, `IN_PROGRESS`, `NEXT`, `TODO`, `BLOCKED`, `GATED`.

## Sıra

| ID | MVP | Durum | Bağımlı | Kabul özeti |
| --- | --- | --- | --- | --- |
| R0 | Platform, sözleşmeler ve güvenli komut zinciri temeli | DONE | — | Freeze v0.1, Humble/Fortress image, ROS 1.1.1, safe Nav2 launch, publisher graph testi |
| R1 | Rover tanımı (Xacro + TF) | DONE | R0 | URDF üretiliyor; `base_link` + LiDAR/IMU/GNSS/camera/ground-detector frames tek ağaçta |
| R2 | Gazebo dünyası, spawn ve `/clock` | NEXT | R1 | Tek rover spawn; tek `/clock` ilerliyor; GUI + headless açılıyor |
| R3 | Simüle sensörler ve bridge | TODO | R2 | LiDAR/IMU/GNSS/kamera + normalized ground detector canonical topic, tip ve frame ile yayında |
| R4 | Palet sürüşü, odometri ve `rover_vehicle` adapter | TODO | R3 | `/cmd_vel` ile rover hareket ediyor; komut kesilince duruyor |
| R5 | Lokal EKF (`odom -> base_link`) | TODO | R4 | `/localization/odometry`; `odom -> base_link`'in tek yayıncısı EKF |
| R6 | Core 3D mapping + Nav map products | TODO | R5 | `/mapping/points`, `/mapping/map`, `/mapping/traversability`; TF/metrics (`EXP_SLAM_001`) |
| R13 | Bounded coverage + survey state | TODO | R6 | `SurveyArea`, coverage lanes/state/progress; no safe/cleared inference (`EXP_SURVEY_001`) |
| R14 | Synthetic anomaly + hazard keep-out/replan | TODO | R3, R13, AI evidence handoff | suspected-hazard zone, autonomous alternate route, unreachable/partial outcome (`EXP_GROUND_001`) |
| R7 | `rover_vehicle` freshness interlock | TODO | R4, R6 | Bayat `/cmd_vel` veya `/sensors/lidar/scan`'de sıfır hız |
| R8 | Nav2 + teleop komut zinciri kabulü | TODO | R6, R7 | Hedefe gidiş, spin/backup, teleop, bayat girdi testleri (`EXP_NAV_001`) |
| R9 | Gateway ROS tarafı v1.3 | TODO | R8, R14 | Navigate + SurveyArea; telemetry/mission/survey/anomaly/route schema parity |
| R10 | Ground Station ile survey uçtan uca sim entegrasyonu | TODO | R9 | UI polygon -> 3D map/coverage/anomaly/replan/route/status görünür |
| R11 | Visual + ground-anomaly perception bağlantısı | TODO | R9 | camera detections and detector anomaly evidence -> MQTT -> UI |
| R12 | Hata senaryoları ve `sim-v0.1` sürümü | TODO | R10, R11 | detector/localization/network faults + safe partial/fail; `develop` → `main` terfisi |
| H1 | Fiziksel pre-integration: as-is evidence ve eksik donanım seçimi | IN_PROGRESS | Oğuzhan'ın açık fiziksel durum bildirimi | Present/unverified inventory, electrical/service interfaces, CAD/mast handoff and absent-hardware gates |
| K1 | Ekip GitHub erişimi | IN_PROGRESS | — | Baran daveti kabul; Nisa/Ahmet/Sümeyye/Tuna collaborator durumu kayıtlı |
| K2 | Ekibe ilk görevlerin dağıtılması | TODO | K1 | Zeynep Ground Station; İlker–Baran AI/Perception; Nisa Electrical görevleri kayıtlı |
| K3 | Takvim yönetimi sınırı | DONE | — | İstisna: root `deadlines.pdf` işaretlenebilir koordinasyon takvimidir; bu MVP planı teknik sıra ve bağımlılık tutar |
| K4 | Entegrasyon koordinasyonu | TODO | R9, K2 | Tarihsiz kabul kriteri ve koordinatör kaydı; takvim dış sistemde |
| K5 | Elektrik/elektronik sorumlusu | DONE | — | Nisa Koyak atandı; `_unassigned/HANDOFF.md` kapatıldı ve electrical workspace açıldı |

## Rover Core MVP'leri

### R0 — Platform, sözleşmeler ve güvenli komut zinciri temeli

- Durum: DONE
- Özet: Architecture Freeze v0.1; Ubuntu 24.04 host + Jammy/Humble/Fortress `ika-dev-sim` image; ROS contract 1.3.0 / MQTT registry 1.1.0 / payload 1.0.0; safe command chain, mine-aware survey, core colorized 3B output, Git flow, person logs and hardware-state gates.
- Kanıt: `workspaces/rover_core/WORKLOG.md`, `workspaces/_shared/WORKLOG.md`, commit `7a1c16a` ve öncesi.

### R1 — Rover tanımı (Xacro + TF)

- Durum: DONE
- Hedef: Tek canonical, açıkça simulation-only **paletli** rover modelinin TF ağacı.
- Kararlar (Oğuzhan, 2026-10-09): Palet Fortress `TrackedVehicle` + `TrackController` ile simüle edilecek (tekerlekli yaklaşım yok). Görünüş kusursuz olmak zorunda değil; Ahmet'in ileride vereceği CAD mesh'i link adları/kökenleri değişmeden oturtulabilmeli. Palet sabit link olduğu için dönen joint ve `joint_state_publisher` yok.
- Kapsam: `ros2_ws/src/rover_description/` içinde Xacro: `base_link` (gövde), `left_track`/`right_track` (sabit, stadyum çarpışma şekli), `lidar_link`, `imu_link`, `gnss_link`, `camera_front_link`, `camera_front_optical_frame`. Bütün ölçü/kütle/montaj değerleri `config/simulation/sandbox_dimensions.yaml`'dan. Görsel geometri primitive veya ileride CAD mesh olarak seçilebilir; çarpışma her zaman sade primitive. `robot_state_publisher` + RViz launch'ı.
- Kapsam dışı: Gazebo plugin'leri, gerçek ölçü/kalibrasyon iddiası.
- Kabul kriterleri:
  - [x] `xacro` URDF üretiyor ve `check_urdf` hata vermiyor.
  - [x] `robot_state_publisher` ile `base_link` altında paletler, 4 sensör frame'i ve optical frame tek ağaçta (`/tf_static` doğrulandı).
  - [x] Bütün ölçü/kütle/montaj değerleri yalnız `sandbox_dimensions.yaml`'dan geliyor; Xacro'da kopya sayı yok.
  - [x] Yasak frame'ler (`camera_left/right/rear/top`) yok.
  - [x] Humble container içinde `colcon build` (10 paket) ve `colcon test` (14 test) geçiyor.
  - [x] RViz görsel kontrolü Oğuzhan tarafından yapıldı.
- Son oturum: 2026-10-16 — Mine-aware scope ADR ile R1 modeline generic simulation-only `ground_detector_link` eklendi; exact detector/CAD iddiası yok. Güncel validation bu task kapanışında kaydedilecek. Sonraki adım R2 (Gazebo dünyası + spawn + `/clock`), ardından R3 synthetic detector dahil sensors.

### R2 — Gazebo dünyası, spawn ve `/clock`

- Durum: NEXT
- Hedef: Rover'ın Fortress'ta tek komutla açılması.
- Kapsam: `rover_simulation/worlds/` içinde birkaç engelli basit test dünyası; `ros_gz_sim` ile spawn; `preserveFixedJoint` ile palet linklerinin SDF'te ayrı kaldığının doğrulanması; `/clock` bridge; `rover_bringup` sim launch'ı; `use_sim_time:=true`.
- Kabul kriterleri:
  - [ ] Tek launch komutuyla dünya + rover açılıyor (headless ve GUI).
  - [ ] Tek rover entity; adı profilden (`ROVER_ID`) geliyor.
  - [ ] Domainde tam bir `/clock` yayıncısı var ve ilerliyor.
  - [ ] Gazebo GUI senin ekranında açılıyor (X11/GPU ilk gerçek test).
- Son oturum: 2026-10-26 — Zeynep'in `GS-FAKE-001` PR #2'si Oğuzhan isteğiyle ayrı koordinasyon/review görevinde güncel develop'a uyarlanıp test edildi; Ground ürün klasörleri/lock kararı kaydedildi. Rover Core R2 implementation'ı başlatılmadı, R2 hâlâ NEXT. Sonraki tek R2 adımı canonical Fortress world + rover spawn + ilerleyen tek `/clock` kabulünü uygulamak.

### R3 — Simüle sensörler ve bridge

- Durum: TODO
- Hedef: Fiziksel sürücülerin ileride vereceği topic'lerin aynısının simülasyondan gelmesi.
- Kapsam: `gpu_lidar` → `/sensors/lidar/points` (PointCloud2), IMU → `/sensors/imu/data`, NavSat → `/sensors/gnss/fix`, kamera → `/sensors/camera/front/image_raw` + `camera_info`; seeded inert-target synthetic adapter -> `/sensors/ground_detector/reading` + status. `frame_id`'ler açıkça; QoS registry'den. Sensör/detector response değerleri simulation-only config'te.
- Kabul kriterleri:
  - [ ] Her topic `compatibility/topic_contract.yaml`'daki ad, tip ve frame ile yayında (`ros2 topic info -v`, `ros2 topic hz`).
  - [ ] Ortama özel alias topic yok.
  - [ ] `SIMULATION_SMOKE_TEST.md` 4. ve 5. adımları geçiyor.
- Son oturum: —

### R4 — Palet sürüşü, odometri ve `rover_vehicle` adapter

- Durum: TODO
- Hedef: Final `/cmd_vel`'den rover hareketine giden yol; temel watchdog.
- Kapsam: Gazebo `TrackedVehicle` + `TrackController` (kendi TF'i köprülenmez) → `/sensors/odometry/wheel` (`odom`/`base_link`, TF yayınlamaz). `rover_vehicle` düğümü `/cmd_vel`'i alıp özel sim aktüatör topic'ine verir; komut zaman aşımında sıfır. `/vehicle/status` (DiagnosticArray) ve sim `/vehicle/battery`.
- Kabul kriterleri:
  - [ ] Test amaçlı `/cmd_vel` ile rover ileri/dönüş yapıyor.
  - [ ] `/cmd_vel` kesilince rover duruyor (watchdog, sim değeri).
  - [ ] Palet odometrisi TF yayınlamıyor.
- Son oturum: —

### R5 — Lokal EKF (`odom -> base_link`)

- Durum: TODO
- Hedef: TF sahipliği sözleşmesinin ilk yarısı.
- Kapsam: `rover_localization` içinde `robot_localization` EKF (tekerlek odometrisi + IMU), sim parametreleri; `/localization/odometry`.
- Kabul kriterleri:
  - [ ] `odom -> base_link`'in tek yayıncısı EKF.
  - [ ] `/localization/odometry` frame'leri `odom`/`base_link`.
  - [ ] Rover sürülünce EKF pozu ile Gazebo gerçek pozu makul uyumda (gözlem; eşik `EXP` kaydında tanımlanır).
- Son oturum: —

### R6 — Core 3D mapping + Nav map products

- Durum: TODO
- Hedef: Core 3D map ile Nav2'nin kullanacağı 2D/2.5D ürünleri aynı `map` frame ve tek TF ownership altında üretmek.
- Kapsam: Exact 3D mapper selection task (benchmark/evidence; implementation TBD) -> `/mapping/points`; `pointcloud_to_laserscan` + SLAM Toolbox incremental baseline -> `/mapping/map`; terrain projection -> `/mapping/traversability`; harita kaydetme/versioning.
- Kabul kriterleri:
  - [ ] `map -> odom -> base_link` kesintisiz; her edge'in tek yayıncısı var.
  - [ ] `/mapping/points` core 3D output and `/mapping/traversability` publish with valid frame/time.
  - [ ] Test dünyasında gezinti sonrası 3D/2D products tutarlı; kayıtlı `EXP_SLAM_001`.
  - [ ] `SIMULATION_SMOKE_TEST.md` tamamen geçiyor; `_shared/HANDOFF.md` smoke test kaydı kapanıyor.
- Son oturum: —

### R13 — Bounded coverage + survey state

- Durum: TODO
- Hedef: Ground Station'ın verdiği local-map polygon içindeki ulaşılabilir alanı audit edilebilir policy ile taramak.
- Kapsam: `SurveyArea`, detector swath/overlap/footprint/localization uncertainty config, forward/large-radius lane planning, `/mapping/survey_state`, `/mission/survey_status`; unknown/degraded/unreachable ayrımı.
- Kabul kriterleri:
  - [ ] Self-intersecting/invalid/WGS84 polygon rejected; valid local-map polygon accepted.
  - [ ] Only valid health/pose/height samples create `scanned_no_indication`; terminology tests reject safe/cleared inference.
  - [ ] Pivot/reverse never sweeps unvalidated ground unless policy proves coverage.
  - [ ] Requested/reachable/scanned/degraded/unknown/unreachable area metrics recorded in `EXP_SURVEY_001`.
- Son oturum: —

### R14 — Synthetic anomaly + hazard keep-out/replan

- Durum: TODO
- Hedef: Detector indication'ı haritada suspected-hazard bölgesine dönüştürmek ve kalan reachable coverage'a otonom devam etmek.
- Bağımlılık: R3/R13 and İlker/Baran's contract-valid anomaly evidence node or deterministic baseline.
- Kapsam: `/perception/ground_anomalies` -> `/mapping/hazard_zones` -> Nav2 keep-out, `/navigation/survey_route`, silent event/audit and route revision.
- Kabul kriterleri:
  - [ ] Repeated synthetic observations form stable anomaly ID/uncertainty zone; single event is not called confirmed mine.
  - [ ] Valid alternate path replans without per-event operator approval and never enters keep-out.
  - [ ] No valid path marks subarea unreachable and mission partial/failed; no forced crossing.
  - [ ] `EXP_GROUND_001` and `EXP_NAV_###` record false events/localization/replan/keep-out metrics.
- Son oturum: —

### R7 — `rover_vehicle` freshness interlock

- Durum: TODO
- Hedef: Humble Collision Monitor'ün fail-open açığının yazılımda kapatılması.
- Kapsam: `rover_vehicle` içinde `/cmd_vel` ve `/sensors/lidar/scan` tazelik kontrolü; biri bayatsa sıfır hız ve `/vehicle/status` uyarısı. Zaman aşımı değerleri simulation-only.
- Kabul kriterleri:
  - [ ] LiDAR durdurulunca sıfır olmayan komut aktüatöre gitmiyor.
  - [ ] `/cmd_vel` kesilince aynı davranış.
  - [ ] Tazelik geri gelince kontrollü devam.
  - [ ] `demonstrate_humble_stale_scan_fail_open.sh` senaryosu artık `rover_vehicle` çıkışında durdu olarak gözleniyor.
- Son oturum: —

### R8 — Nav2 + teleop komut zinciri kabulü

- Durum: TODO
- Hedef: `CONTROL_CHAIN_ACCEPTANCE.md`'nin tamamı.
- Kapsam: Proje Nav2 params dosyası (sim footprint `sandbox_dimensions.yaml` ile uyumlu); `safe_navigation.launch.py` + SLAM/EKF birlikte; `teleop_twist_keyboard` → `/cmd_vel_teleop`; `/navigation/status` adapter'ı.
- Kabul kriterleri:
  - [ ] Haritada tek hedefe otonom gidiş; engelden kaçınma (`EXP_NAV_001`).
  - [ ] Spin/backup recovery sırasında doğrudan `/cmd_vel` yayıncısı oluşmuyor (`check_velocity_authority.py --full-chain`).
  - [ ] Teleop mux önceliğiyle devralıyor ve yine smoother + Collision Monitor'den geçiyor.
  - [ ] Bayat girdi testleri R7 ile birlikte geçiyor; `_shared/HANDOFF.md` komut zinciri kaydı kapanıyor.
- Son oturum: —

### R9 — Gateway ROS tarafı v1.2

- Durum: TODO
- Hedef: Ground Station'ın Gazebo rover'ı Fake Rover ile aynı sözleşmeden sürebilmesi.
- Kapsam: Existing navigate/stop/return-home plus `command/survey_area` -> `SurveyArea`; telemetry/mission plus survey status, ground anomalies and candidate route; schema validation/dedupe/stale/retained rules. Raw point cloud/video/detector packets never MQTT.
- Kabul kriterleri:
  - [ ] `interfaces/examples` ve negatif vakalar Gateway üzerinden geçiyor.
  - [ ] Yerel broker ile navigate → running → completed akışı gözleniyor.
  - [ ] Aynı `message_id` iki kez çalışmıyor; bayat retained durum reddediliyor.
- Son oturum: —

### R10 — Ground Station ile survey uçtan uca sim entegrasyonu

- Durum: TODO
- Hedef: Kanonik senaryonun ilk çalıştırılması.
- Bağımlılık: Zeynep'in backend + Fake Rover işi hazır olmalı.
- Kapsam: `integration` profili, tek koordinatör; Zeynep'in Mac'i frozen Gateway contract'ına bağlanır; UI polygon -> Gazebo coverage/3D map -> anomaly/keep-out/replan -> survey state/route/status UI.
- Kabul kriterleri:
  - [ ] Fake Rover'dan Gazebo Gateway'e geçişte UI/backend kodu değişmiyor.
  - [ ] Sonuç `_shared/WORKLOG.md` ve `EXP_GCS_001` olarak kayıtlı.
- Son oturum: —

### R11 — Visual + ground-anomaly perception bağlantısı

- Durum: TODO
- Hedef: Simüle camera detections and ground-detector anomaly evidence reach autonomy/Gateway/UI with separate semantics.
- Bağımlılık: İlker/Baran'ın contract-valid `/perception/detections` ve `/perception/ground_anomalies` outputs.
- Kapsam: Gazebo visual objects + inert virtual ground targets; both Gateway translations; AI cannot command vehicle.
- Kabul kriterleri:
  - [ ] Sim kamera görüntüsü AI node'una ulaşıyor.
  - [ ] Tespitler şemaya uygun olarak MQTT'de ve UI'da görünüyor.
- Son oturum: —

### R12 — Hata senaryoları ve `sim-v0.1` sürümü

- Durum: TODO
- Hedef: İlk gösterilebilir simülasyon sürümü.
- Kapsam: Sensor/detector/localization loss, degraded scan, no valid route, MQTT reconnect, low battery (sim), cancellation; explicit partial/fail and no unsafe claim; release checklist and `develop` -> `main` promotion.
- Kabul kriterleri:
  - [ ] Hata senaryolarında sistem güvenli durumda ve anlaşılır hata veriyor.
  - [ ] `GIT_WORKFLOW.md` terfi kontrol listesinin tamamı geçiyor; `main`'e `sim-v0.1` olarak alındı.
- Son oturum: —

### H1 — Fiziksel pre-integration: as-is evidence ve eksik donanım seçimi

- Durum: IN_PROGRESS
- Kapı/sınır: Oğuzhan partial physical platformu bildirdi. `reported_present_unverified` items için as-is photo/nameplate/measurement/bench evidence toplanabilir; major absent hardware and exact electrical parts still require explicit selection evidence. Physical autonomous motion blocked.
- Yapılacaklar: existing chassis/motor/driver/battery/Jetson/RC/ESP32 inventory; Nisa keyed control-contactor-fuse-E-stop-charge-interlock design; Ahmet/Sümeyye Sultan Çetinkaya external panel, LiDAR-camera, two-GNSS and communication mast parametric/as-is CAD; Oğuzhan BOM/URDF/Gazebo correlation.
- Mine-aware additions: exact detector model/head count/controller/protocol, effective swath/height, health/self-test, EMI review and mount envelope are mandatory.
- Son oturum: 2026-10-25 — State and cross-team architecture documented; no component identity/electrical/CAD/bench acceptance performed.

## Kaptan / Koordinasyon (kod dışı)

### K1 — Ekip GitHub erişimi

- Durum: IN_PROGRESS
- Yapılacaklar:
  - [x] İlker (`milkercinar`) ve Zeynep (`zeynepcakiir`) write collaborator.
  - [ ] Baran (`gfbaran`) daveti kabul etti.
  - [ ] Nisa, Ahmet, Sümeyye ve Tuna Hoca'nın GitHub kullanıcı adları alındı ve davet edildi.
- Son oturum: 2026-10-09 — İlker'in ilk PR'ı (#1) yeni akışla `develop`'a girdi.

### K2 — Ekibe ilk görevlerin dağıtılması

- Durum: TODO
- Yapılacaklar:
  - [ ] Zeynep: backend + ayrı Fake Rover + survey polygon/layers görevi açıldı (`workspaces/ground_station/ACTIVE_TASK.md`).
  - [ ] İlker/Baran: visual `dataset_v0.1` ve `ground_anomaly_dataset_v0.1` görev sahipleri/iş bölümü kayıtlı.
  - [ ] Nisa: simulation-only electrical + detector EMI/interface requirements taskı açıldı.
  - [ ] Ahmet/Sümeyye: generic `not-for-fabrication` single-head mount concept yapılıp yapılmayacağı atanmış.
- Son oturum: —

### K3 — Takvim yönetimi sınırı

- Durum: DONE
- Yapılacaklar:
  - [x] Deadline/takvim bu repository dışında yönetilecek; repo yalnız teknik sıra, bağımlılık ve kabul kriteri tutar.
- Son oturum: 2026-10-25 — Kullanıcı kararı kaydedildi; bu görevde tarih/hafta planı eklenmedi.

### K4 — İki haftalık entegrasyon ritmi

- Durum: TODO
- Yapılacaklar:
  - [ ] Ortak entegrasyon kabul kapsamı ve koordinatörü `_shared/ACTIVE_TASK.md`'de; tarih dış takvimde.
- Son oturum: —

### K5 — Elektrik/elektronik sorumlusu

- Durum: DONE
- Yapılacaklar:
  - [x] Nisa Koyak atandı; `_unassigned/HANDOFF.md` kapatıldı ve `workspaces/electrical_electronics/` açıldı.
- Son oturum: 2026-10-25 — Rol hazır; partial platform reported-present/unverified, exact electrical/service components ve acceptance hâlâ TBD.
