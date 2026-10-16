# Oğuzhan Elmas — MVP Planı

Current MVP: R2
Son güncelleme: 2026-10-09
Çalışma modu: `SIMULATION_ONLY` ([CURRENT_HARDWARE_STATE.md](../../docs/03_hardware/CURRENT_HARDWARE_STATE.md))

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
| R1 | Rover tanımı (Xacro + TF) | DONE | R0 | URDF üretiliyor; `base_link` + 5 sensör frame'i tek ağaçta |
| R2 | Gazebo dünyası, spawn ve `/clock` | NEXT | R1 | Tek rover spawn; tek `/clock` ilerliyor; GUI + headless açılıyor |
| R3 | Simüle sensörler ve bridge | TODO | R2 | LiDAR/IMU/GNSS/kamera canonical topic, tip ve frame ile yayında |
| R4 | Palet sürüşü, odometri ve `rover_vehicle` adapter | TODO | R3 | `/cmd_vel` ile rover hareket ediyor; komut kesilince duruyor |
| R5 | Lokal EKF (`odom -> base_link`) | TODO | R4 | `/localization/odometry`; `odom -> base_link`'in tek yayıncısı EKF |
| R6 | LaserScan + SLAM Toolbox haritası | TODO | R5 | `/mapping/map` + `map -> odom`; smoke test tam geçiyor (`EXP_SLAM_001`) |
| R7 | `rover_vehicle` freshness interlock | TODO | R4, R6 | Bayat `/cmd_vel` veya `/sensors/lidar/scan`'de sıfır hız |
| R8 | Nav2 + teleop komut zinciri kabulü | TODO | R6, R7 | Hedefe gidiş, spin/backup, teleop, bayat girdi testleri (`EXP_NAV_001`) |
| R9 | Gateway ROS tarafı v1 | TODO | R8 | MQTT `navigate`/`stop` → Nav2; telemetri/mission status şema testlerini geçiyor |
| R10 | Ground Station ile ilk uçtan uca sim entegrasyonu | TODO | R9 | Zeynep'in UI/backend'i Gazebo rover'a hedef gönderiyor ve durumu görüyor |
| R11 | Perception bağlantısı | TODO | R9 | Sim kamera → AI node → `/perception/detections` → MQTT → UI |
| R12 | Hata senaryoları ve `sim-v0.1` sürümü | TODO | R10, R11 | Sensör kaybı/bağlantı kopması testleri; `develop` → `main` terfisi |
| H1 | Donanım fazı: gereksinimler ve aday listesi | GATED | Oğuzhan'ın açık kararı | Yalnız Oğuzhan donanım fazını açınca başlar |
| K1 | Ekip GitHub erişimi | IN_PROGRESS | — | Baran daveti kabul; Nisa/Ahmet/Sümeyye/Tuna collaborator durumu kayıtlı |
| K2 | Ekibe ilk görevlerin dağıtılması | TODO | K1 | Zeynep Ground Station; İlker–Baran AI/Perception; Nisa Electrical görevleri kayıtlı |
| K3 | Dönem tarihlerinin roadmap'e işlenmesi | TODO | — | Ara/final tarihleri `roadmap.md`'de; MVP'lere hedef hafta |
| K4 | İki haftalık entegrasyon ritmi | TODO | R9, K2 | İlk ortak test tarihi ve koordinatör `_shared` kaydında |
| K5 | Elektrik/elektronik sorumlusu | DONE | — | Nisa Koyak atandı; `_unassigned/HANDOFF.md` kapatıldı ve electrical workspace açıldı |

## Rover Core MVP'leri

### R0 — Platform, sözleşmeler ve güvenli komut zinciri temeli

- Durum: DONE
- Özet: Architecture Freeze v0.1; Ubuntu 24.04 host + Jammy/Humble/Fortress `ika-dev-sim` image; ROS contract 1.1.1 / MQTT 1.0.0; on paket iskeleti; `safe_navigation.launch.py` (behavior server dahil tek `/cmd_vel` yayıncısı Collision Monitor); namespace reddi; Humble stale-scan fail-open teşhisi; GitHub akışı, kişi günlükleri ve donanım durumu belgeleri.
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
- Son oturum: 2026-10-09 — Paletli model, CAD-mesh yuvası, 14 test, CI geometri kontrolü, ADR ve `left_track`/`right_track` frame sözleşmesi tamamlandı. Sonraki adım: R2 (Gazebo dünyası + spawn + `/clock`). R2'den önce NVIDIA sürücü uyuşmazlığı için bilgisayar yeniden başlatılmalı.

### R2 — Gazebo dünyası, spawn ve `/clock`

- Durum: NEXT
- Hedef: Rover'ın Fortress'ta tek komutla açılması.
- Kapsam: `rover_simulation/worlds/` içinde birkaç engelli basit test dünyası; `ros_gz_sim` ile spawn; `preserveFixedJoint` ile palet linklerinin SDF'te ayrı kaldığının doğrulanması; `/clock` bridge; `rover_bringup` sim launch'ı; `use_sim_time:=true`.
- Kabul kriterleri:
  - [ ] Tek launch komutuyla dünya + rover açılıyor (headless ve GUI).
  - [ ] Tek rover entity; adı profilden (`ROVER_ID`) geliyor.
  - [ ] Domainde tam bir `/clock` yayıncısı var ve ilerliyor.
  - [ ] Gazebo GUI senin ekranında açılıyor (X11/GPU ilk gerçek test).
- Son oturum: —

### R3 — Simüle sensörler ve bridge

- Durum: TODO
- Hedef: Fiziksel sürücülerin ileride vereceği topic'lerin aynısının simülasyondan gelmesi.
- Kapsam: `gpu_lidar` → `/sensors/lidar/points` (PointCloud2), IMU → `/sensors/imu/data`, NavSat → `/sensors/gnss/fix`, kamera → `/sensors/camera/front/image_raw` + `camera_info`. `frame_id`'ler SDF'te açıkça; QoS `sensor_stream`. Sensör hız/FOV/gürültü değerleri simulation-only config'te.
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

### R6 — LaserScan + SLAM Toolbox haritası

- Durum: TODO
- Hedef: Nav2'nin kullanacağı 2D harita ve sim smoke testinin tamamı.
- Kapsam: `pointcloud_to_laserscan` → `/sensors/lidar/scan`; SLAM Toolbox mapping modu → `/mapping/map` + `map -> odom`; harita kaydetme.
- Kabul kriterleri:
  - [ ] `map -> odom -> base_link` kesintisiz; her edge'in tek yayıncısı var.
  - [ ] Test dünyasında gezinti sonrası tutarlı harita; kayıtlı `EXP_SLAM_001`.
  - [ ] `SIMULATION_SMOKE_TEST.md` tamamen geçiyor; `_shared/HANDOFF.md` smoke test kaydı kapanıyor.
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

### R9 — Gateway ROS tarafı v1

- Durum: TODO
- Hedef: Ground Station'ın Gazebo rover'ı Fake Rover ile aynı sözleşmeden sürebilmesi.
- Kapsam: `rover_gateway` (Python/rclpy + paho-mqtt + jsonschema): `command/navigate` (local_map) → `NavigateToPose`; `command/stop` → iptal; `command/return_home` → yapılandırılmış ev noktası veya açık hata; `telemetry/pose|status|battery` ve `mission/status` yayını; `message_id` dedupe; retained komutları çalıştırmama.
- Kabul kriterleri:
  - [ ] `interfaces/examples` ve negatif vakalar Gateway üzerinden geçiyor.
  - [ ] Yerel broker ile navigate → running → completed akışı gözleniyor.
  - [ ] Aynı `message_id` iki kez çalışmıyor; bayat retained durum reddediliyor.
- Son oturum: —

### R10 — Ground Station ile ilk uçtan uca sim entegrasyonu

- Durum: TODO
- Hedef: Kanonik senaryonun ilk çalıştırılması.
- Bağımlılık: Zeynep'in backend + Fake Rover işi hazır olmalı.
- Kapsam: `integration` profili, tek koordinatör; Zeynep'in Mac'i frozen Gateway contract'ına bağlanır; UI'dan hedef → Gazebo'da hareket → durum UI'da.
- Kabul kriterleri:
  - [ ] Fake Rover'dan Gazebo Gateway'e geçişte UI/backend kodu değişmiyor.
  - [ ] Sonuç `_shared/WORKLOG.md` ve `EXP_GCS_001` olarak kayıtlı.
- Son oturum: —

### R11 — Perception bağlantısı

- Durum: TODO
- Hedef: Simüle kameradan tespitin UI'a kadar gelmesi.
- Bağımlılık: İlker/Baran'ın `/perception/detections` üreten node'u.
- Kapsam: Gazebo dünyasına tespit edilecek nesneler; Gateway'de `perception/detections` çevirisi.
- Kabul kriterleri:
  - [ ] Sim kamera görüntüsü AI node'una ulaşıyor.
  - [ ] Tespitler şemaya uygun olarak MQTT'de ve UI'da görünüyor.
- Son oturum: —

### R12 — Hata senaryoları ve `sim-v0.1` sürümü

- Durum: TODO
- Hedef: İlk gösterilebilir simülasyon sürümü.
- Kapsam: Sensör kaybı, MQTT kopması ve yeniden bağlanma, düşük batarya (sim), görev iptali senaryoları; release kontrol listesi; `develop` → `main` terfisi.
- Kabul kriterleri:
  - [ ] Hata senaryolarında sistem güvenli durumda ve anlaşılır hata veriyor.
  - [ ] `GIT_WORKFLOW.md` terfi kontrol listesinin tamamı geçiyor; `main`'e `sim-v0.1` olarak alındı.
- Son oturum: —

### H1 — Donanım fazı: gereksinimler ve aday listesi

- Durum: GATED
- Kapı: Yalnız Oğuzhan "donanım fazını açıyorum" dediğinde başlar ([CURRENT_HARDWARE_STATE.md](../../docs/03_hardware/CURRENT_HARDWARE_STATE.md), [HARDWARE_SELECTION_AND_BOM.md](../../docs/03_hardware/HARDWARE_SELECTION_AND_BOM.md)). O zamana kadar hiçbir AI aday parça seçimi yapmaz veya yapılmış gibi yazmaz.
- Son oturum: —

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
  - [ ] Zeynep: backend + ayrı Fake Rover görevi açıldı (`workspaces/ground_station/ACTIVE_TASK.md`).
  - [ ] İlker/Baran: `dataset_v0.1` ve offline detection baseline iş bölümü kayıtlı.
  - [ ] Nisa: simulation-only electrical requirements/power-budget template görevi açıldı (`workspaces/electrical_electronics/ACTIVE_TASK.md`).
  - [ ] Ahmet/Sümeyye: donanım yokken yapılabilecek generic/konsept mekanik iş kararı.
- Son oturum: —

### K3 — Dönem tarihlerinin roadmap'e işlenmesi

- Durum: TODO
- Yapılacaklar:
  - [ ] Ara ve final teslim tarihleri resmi kaynaktan alındı.
  - [ ] `docs/13_roadmap/roadmap.md`'ye işlendi; R MVP'lerine hedef hafta verildi.
- Son oturum: —

### K4 — İki haftalık entegrasyon ritmi

- Durum: TODO
- Yapılacaklar:
  - [ ] İlk ortak entegrasyon testi tarihi ve koordinatörü `_shared/ACTIVE_TASK.md`'de.
- Son oturum: —

### K5 — Elektrik/elektronik sorumlusu

- Durum: DONE
- Yapılacaklar:
  - [x] Nisa Koyak atandı; `_unassigned/HANDOFF.md` kapatıldı ve `workspaces/electrical_electronics/` açıldı.
- Son oturum: 2026-10-16 — Rol/onboarding/workspace hazır; exact hardware/electrical values hâlâ TBD ve `SIMULATION_ONLY`.
