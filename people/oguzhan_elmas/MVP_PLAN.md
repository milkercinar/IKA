# Oğuzhan Elmas — MVP Planı

Current MVP: R18
Son güncelleme: 2026-11-30
Çalışma modu: `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION` ([CURRENT_HARDWARE_STATE.md](../../docs/03_hardware/CURRENT_HARDWARE_STATE.md))

Bu dosya Oğuzhan'ın bütün işlerinin sıralı, küçük ve tek tek test edilebilir MVP'lere bölünmüş halidir. Hangi AI (AI araçları) açılırsa açılsın **nerede kalındığını ve sıradaki işi buradan okur.** Ayrıntılı geçmiş [AI_WORKLOG.md](AI_WORKLOG.md) içindedir; bu dosya ileriye dönük plandır.

## `deadlines.pdf` ile ilişki ve çalışma sırası

Root [deadlines.pdf](../../deadlines.pdf) Otonom W01-W14 ve ortak G01-G12 kontrol kapıları için **hedef takvimdir**; kutu ancak ölçüm/test/dosya kanıtıyla işaretlenir. Bu plan, o hedeflere giden teknik bağımlılık ve kabul sırasıdır. Takvim tarihi bir MVP'yi `DONE` yapmaz; gecikme varsa gerçek durum/engel kaydedilir, bitmemiş MVP atlanmaz. Yazılım/simülasyon için hedef **31 Aralık 2026** (W10 içi), koşullu fiziksel teslim için **31 Ocak 2027**'dir. Büyük sensörlerin Aralık başında gelişi varsayımdır, envanter kanıtı değildir.

**Şu anki Rover Core işi R13:** R1-R5 2026-10-28/29'da, R6 (GLIM 3B harita + 2D/2.5D projeksiyon, `EXP_SLAM_001`) ve R7 (`rover_vehicle` tazelik kilidi) 2026-11-07'de, R8 (Nav2 + teleop komut zinciri, `EXP_NAV_001`) 2026-11-11'de Gazebo'da tamamlandı. Kalan zorunlu sıra `R13 → R14 → R9 → R15 → R10 → R11 → R12 → R16`'dır (R16 zorlu arazi, sahip kararı 2026-11-24; dilimleri R12 sonrası ana iş olarak hemen başlar). R7/R8 güvenli hareket ve Nav2 kabulü, SurveyArea'nın sahte/Gazebo görevinin otonom yürütülmesinden önce gelir. AI/Ground teslimleri kendi branch'lerinde paralel ilerler; Oğuzhan'ın MVP kabulü ilgili handoff kanıtı gelince tamamlanır. H hattı yalnız fiziksel kanıt/güvenlik kapılarıyla paraleldir; R hattını bloke etmez.

## TURAN ürün yönü (2026-11-04) ile ilişki

[TURAN ürün mimarisi](../../docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md) sabit paletli platform + sabit algılama/otonomi + çıkarılabilir ön görev modülü hedefini, [sensör/GNSS tasarımı](../../docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md) Airy 96 ve UM982 adaylarını, [doğrulama matrisi](../../docs/11_testing/TURAN_PRODUCT_VALIDATION.md) bunların sim deneylerini tanımlar. Bu plan buna göre şöyle güncellendi (2026-11-04, Oğuzhan'ın "MVP rotamı güncelle" talebiyle):

- **R sırası değişmez.** Okul yazılım kabulü `SIMULATION_ONLY` ve 31 Aralık hedefi R12'dir; matris de mevcut R6, R7/R8 ve survey sırasının korunmasını ister.
- **R6 gerçek tanka hizalanır (Oğuzhan kararı, 2026-11-04):** C yolu (LiDAR-inertial, GLIM); sim LiDAR Airy 96 aday datasheet profili ve öne yatay montaj, gövde zarfı Oğuzhan'ın as-is ölçüleri. T1'in çekirdeği böylece R6'ya taşındı; T1 datasheet/CAD sonrası doğrulama dilimi olarak kalır.
- **Yeni T hattı (TURAN ürün dilimleri):** T1 Airy aday FoV fixture'ı, T2 modül durum/profil sözleşmesi, T3 genişletilmiş görev komutları, T4 GNSS heading/RTK/georeference, T5 3B harita parça aktarımı. Her biri önce ADR + contract/schema/parity paketi ister; mevcut ROS 1.3.0 / MQTT 1.1.0 / payload 1.0.0 bu plan değişikliğiyle değişmez. T hattı R12'ye kadar R sırasını geciktirmez; bir T maddesinin öne çekilmesi Oğuzhan'ın açık onayıyla yapılır.
- **H1 genişler:** Airy 96/UM982 aday kayıtlarının BOM `candidate` alanlarıyla açılması ve düşük seviye MCU (ESP32/STM32) rolünün netleşmesi H1 kanıt işidir.
- **Güncelleme (Oğuzhan kararı, 2026-11-28):** yarım küre çoklu RGB renklendirme (kamera düzeni, kayıt sonrası renklendirme, kalibrasyon aracı) **Rover Core** işidir (R17). İlker renkli 3B harita üzerinde görüntü tanıma yapar (girdi). Panorama/3B görüntüleme UI'ı Zeynep'te kalır. Önceki kayıt: "Çoklu RGB/panorama ve renk yükü İlker/Baran ... Oğuzhan'ın payı T5 ve R15 arayüz kapılarıdır." Tasarım: [HEMISPHERE_RGB_COLORIZATION.md](../../docs/15_research/HEMISPHERE_RGB_COLORIZATION.md).

| Otonom PDF haftası / ortak kapı | Hedeflenen teknik çıktı | MVP bağlantısı ve kapı |
| --- | --- | --- |
| W01 (26 Eki-01 Kas), G01 | Canonical sim spawn, `/clock` ve TF duman kaydı; mevcut tankın as-is envanterinde bilinmeyenler | R2; H1 yalnız kanıt toplama |
| W02 (02-08 Kas) | Canonical sensör bridge ve palet sürüş/odometri adapter başlangıcı | R3 → R4 |
| W03 (09-15 Kas), G02 | EKF/TF tek yayıncı; 3B mapper + 2D/2.5D türetim seçimi ADR | R5 → R6 karar kapısı; seçimi ölçmeden gerçek donanım iddiası yok |
| W04 (16-22 Kas) | 3B map/Nav ürünleri ve güvenli hareket/Nav2 zinciri | R6 → R7 → R8; R8 motion kabulü olmadan survey sürüşü yok |
| W05 (23-29 Kas), G03 | Alan kapsama durumu, sentetik tehlike keep-out/replan; ilk entegre kesit | R13 → R14; G03'te eksik Gateway/UI varsa açık partial kaydı |
| W06 (30 Kas-06 Ara), G04 | Gateway ROS çevirisiyle 3B harita/tehlike/rota/durum senaryosu; gelmiş donanımın kanıt kontrolü | R9 ve R10 başlangıcı; H1 teslim varsa revizyon, yoksa sim |
| W07 (07-13 Ara), G05 | AI ile ön RGB-LiDAR kalibrasyon arayüzü ve renkli bulut; sentetik survey regresyonu | R15, R14/R10 regresyonu; fiziksel kalibrasyon iddiası yok |
| W08 (14-20 Ara), G06 | Gazebo alan seçimi → 3B harita → tehlike → alternatif rota + fault/manual/stop provası | R10 → R11 → R12 senaryo başlangıcı |
| W09 (21-27 Ara), G07 | GCS/Gateway tam sim provası, EXP_SLAM/EXP_NAV, sürüm adayı | R12; G07 yalnız test/metrik/repro demo kanıtıyla |
| W10 (28 Ara-03 Oca), G08 **31 Ara** | Simülasyon demo, test, parametre ve koşullu fiziksel geçiş paketi | R12 yazılım kabulü 31 Aralık'a kadar hedef; `main` yalnız ayrı release terfisiyle |
| W11-W14 (04-31 Oca), G09-G12 | Elektrik kabulü → Jetson/driver bench → gelmiş sensörlerin kalibrasyonu → inert saha/as-built veya belgeli sim yedeği | H2 → H3 → H4; hepsi `GATED`, exact teslim ve Nisa güvenlik kabulü şart |

**Uygulama kuralı:** Her MVP'nin tek sonraki adımı, sahibi, test komutu/ölçümü ve kanıt bağlantısı `ACTIVE_TASK`/`WORKLOG` ile kaydedilir. Otonom PDF kutusu, ilgili MVP kriteri veya ayrı kanıt gerçekten geçmeden işaretlenmez. 2026-11-04 (W02) itibarıyla R2-R5 `DONE` kayıtlıdır ve W01-W03 Otonom hedeflerinin teknik kısmı karşılanmıştır; PDF kutuları Oğuzhan tarafından ayrıca işaretlenir. Sıradaki takvim kapısı W03 R6 karar ADR'sidir.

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
| R0 | Platform, sözleşmeler ve güvenli komut zinciri temeli | DONE | — | Freeze v0.1, Humble/Fortress image, güncel ROS 1.3.0, safe Nav2 launch, publisher graph testi |
| R1 | Rover tanımı (Xacro + TF) | DONE | R0 | URDF üretiliyor; `base_link` + LiDAR/IMU/GNSS/camera/ground-detector frames tek ağaçta |
| R2 | Gazebo dünyası, spawn ve `/clock` | DONE | R1 | Tek rover spawn; tek `/clock` ilerliyor; GUI + headless açılıyor |
| R3 | Simüle sensörler ve bridge | DONE | R2 | LiDAR/IMU/GNSS/kamera + normalized ground detector canonical topic, tip ve frame ile yayında |
| R4 | Palet sürüşü, odometri ve `rover_vehicle` adapter | DONE | R3 | `/cmd_vel` ile rover hareket ediyor; komut kesilince duruyor |
| R5 | Lokal EKF (`odom -> base_link`) | DONE | R4 | `/localization/odometry`; `odom -> base_link`'in tek yayıncısı EKF |
| R6 | Core 3D mapping + Nav map products | DONE | R5 | 3D stack/2.5D derivation ADR; `/mapping/points`, `/mapping/map`, `/mapping/traversability`; `EXP_SLAM_001` |
| R7 | `rover_vehicle` freshness interlock | DONE | R4, R6 | Bayat `/cmd_vel` veya `/sensors/lidar/scan`'de sıfır hız |
| R8 | Nav2 + teleop komut zinciri kabulü | DONE | R6, R7 | Hedefe gidiş, spin/backup, teleop, bayat girdi testleri (`EXP_NAV_001`) |
| R13 | Bounded coverage + survey state | IN_PROGRESS | R6, R8 | `SurveyArea`, coverage lanes/state/progress; no safe/cleared inference (`EXP_SURVEY_001`) |
| R14 | Synthetic anomaly + hazard keep-out/replan | BLOCKED | R3, R8, R13, AI evidence handoff | suspected-hazard zone, autonomous alternate route, unreachable/partial outcome (`EXP_GROUND_001`); dilim 1 sim kabulü 2026-11-23, kalan madde 4 B4'e bağlı |
| R9 | Gateway ROS tarafı v1.3 | DONE | R8, R14 | Navigate + SurveyArea; telemetry/mission/survey/anomaly/route schema parity |
| R15 | Ön RGB-LiDAR renkli 3B bulut entegrasyonu | TODO | R3, R6, AI kalibrasyon/çıktı handoff | `/perception/lidar/colorized_points`, sim kalibrasyon ve `EXP_FUSION_001` |
| R10 | Ground Station ile survey uçtan uca sim entegrasyonu | TODO | R9, R15, Zeynep handoff | UI polygon -> 3D map/coverage/anomaly/replan/route/status görünür |
| R11 | Visual + ground-anomaly perception bağlantısı | TODO | R9, AI handoff | camera detections and detector anomaly evidence -> MQTT -> UI |
| R12 | Hata senaryoları ve `sim-v0.1` sürümü | TODO | R10, R11 | detector/localization/network faults + safe partial/fail; yazılım kabulü ve ayrı release kararı |
| R16 | Zorlu arazi: eğim, merdiven, negatif engeller (sim) | TODO | R6, R8, R13 | Fiziksel eğimli/merdivenli test dünyası; çukur/uçurum/merdiven boşluğuna giriş 0; eğim gir-çık; merdiven çık-in; devrilme bekçisi (`EXP_TERRAIN_*`) |
| R18 | Sağlamlık kampanyası ve gerçekçi zemin: çok koşulu ölçüm, çakıl/ot/pürüz/kaygan zemin, dejenerasyon bekçisi (sim) | NEXT | R16 (`sim-v0.3`) | Her parkur ≥10 koşuda ≥9 geçme, ortalama/p95/en kötü hata; Z1–Z6 zemin parkurları; nesnesiz düzlükte kaçış yok; otta "safe/clear" yok; iki dünya tohumunda aynı sonuç ([plan](../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md)) |
| R17 | Yarım küre çoklu RGB renklendirme: gerçek renkli 3B harita (sim önce) | TODO | R6, R15, R16, R18, T5; mekanik kamera montajı | Sim'de çoklu kamera düzeni; kayıt sonrası renklendirici (görünürlük, en iyi kamera, renk tutarlılığı); ayrı kalibrasyon aracı (iç, otomatik ilk tahmin, elle ayar, doğrulama; platform başına dosya); simde boz-düzelt ve renk doğruluğu ölçümü; çoklu kamera konuları ADR ile ([tasarım](../../docs/15_research/HEMISPHERE_RGB_COLORIZATION.md)) |
| T1 | Airy 96 aday LiDAR geometrisi sim fixture'ı | TODO | R6, R7, H1 Airy aday kaydı | Datasheet revizyonlu aday profil; ön-yatay yarımküre, kör alan/modül örtmesi raporu; generic varsayılan korunur |
| T2 | Modül durum/kimlik/profil sözleşmesi + sim tak/çıkar | TODO | R8, R13, Nisa/Ahmet modül girdisi | ADR + ROS/MQTT contract; modülsüz temel navigasyon, modülsüz survey disabled, profil geçişi duruşla |
| T3 | Genişletilmiş görev komutları tel sözleşmesi | TODO | R9, Zeynep UI ihtiyacı | Pause/resume/cancel, set home, no-go için ADR + schema/example + Fake/Gazebo parity |
| T4 | GNSS heading/RTK ve georeference politikası (sim) | TODO | R6, H1 UM982 aday kaydı | Heading ve RTK fix kalitesi ayrı; WGS84 etkinleştirme kapısı; ek frame ancak ADR ile |
| T5 | 3B harita parça aktarımı (MQTT dışı) | TODO | R6, R9, R15, Zeynep | Sürümlü/checksum'lı parça, devam ettirme, kontrol trafiğine öncelik; `EXP_GCS` ölçümü |
| H1 | Fiziksel pre-integration: as-is evidence ve eksik donanım seçimi | IN_PROGRESS | Oğuzhan'ın açık fiziksel durum bildirimi | Present/unverified inventory, electrical/service interfaces, CAD/mast handoff and absent-hardware gates |
| H2 | Fiziksel güç ve sürücü bench kabulü | GATED | H1, Nisa elektrik güvenlik kabulü | Jetson/ROS ve gerçek sürücü/encoder adapter'ı; otonom hareket kapısı açık kanıtla |
| H3 | Gelmiş sensörler, kalibrasyon ve fiziksel Gateway | GATED | H2, exact receipt/BOM/CAD | Gerçek frame/time/calibration; önce bench, sonra kontrollü alan |
| H4 | İnert saha, as-built ve fiziksel teslim | GATED | H3, kontrollü saha kabulü | `EXP_*`, as-built; fiziksel kapı geçmezse belgeli sim yedeği |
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

- Durum: DONE
- Takvim hedefi: W01 (26 Ekim-01 Kas), G01'in simülasyon dilimi; gecikirse gerçek sonuç kaydedilir.
- Hedef: Rover'ın Fortress'ta tek komutla açılması.
- Kapsam: `rover_simulation/worlds/` içinde birkaç engelli basit test dünyası; `ros_gz_sim` ile spawn; `preserveFixedJoint` ile palet linklerinin SDF'te ayrı kaldığının doğrulanması; `/clock` bridge; `rover_bringup` sim launch'ı; `use_sim_time:=true`.
- Kabul kriterleri:
  - [x] Tek launch komutuyla dünya + rover açılıyor (headless ve GUI): `ros2 launch rover_bringup sim.launch.py [headless:=true]`.
  - [x] Tek rover entity; adı profilden (`ROVER_ID`) geliyor (launch test + GUI'de `ika-dev-oguzhan`).
  - [x] Domainde tam bir `/clock` yayıncısı var ve ilerliyor (launch test).
  - [x] R1 TF ağacı sim zamanı ile tutarlı (`/tf_static` 8 kenar, `use_sim_time=True`); launch/image/world/profile/commit ve smoke bulguları `WORKLOG`da.
  - [x] Gazebo GUI Oğuzhan'ın ekranında açıldı; NVIDIA PRIME offload ile GPU çizimi (`nvidia-smi`: `ign gazebo gui`), Oğuzhan onayladı.
- Son oturum: 2026-10-28 — R2 tamamlandı: `ika_survey_field` dünyası, `/clock` köprüsü, `rover_bringup/sim.launch.py`, 5 kontrollü headless launch_testing duman testi (3 koşu da yeşil), GUI NVIDIA ile onaylandı. Fortress'ın yalnız `IGN_PARTITION` okuduğu bulundu; launch `GZ_PARTITION`'ı aktarıyor ve izolasyon doğrulandı. `odom -> base_link` bilinçli olarak yok (R5 EKF). Fiziksel H1 işi Oğuzhan kararıyla yapılmadı (simülasyondan devam). Sonraki adım: R3 sensör plugin'leri + bridge; sensör linkleri SDF'te `base_link`'e birleştiği için `frame_id`'ler açıkça verilecek.

### R3 — Simüle sensörler ve bridge

- Durum: DONE
- Takvim hedefi: W02 (02-08 Kas); W01'de arayüz listesi hazırlanır.
- Hedef: Fiziksel sürücülerin ileride vereceği topic'lerin aynısının simülasyondan gelmesi.
- Kapsam: `gpu_lidar` → `/sensors/lidar/points` (PointCloud2), IMU → `/sensors/imu/data`, NavSat → `/sensors/gnss/fix`, kamera → `/sensors/camera/front/image_raw` + `camera_info`; seeded inert-target synthetic adapter -> `/sensors/ground_detector/reading` + status. `frame_id`'ler açıkça; QoS registry'den. Sensör/detector response değerleri simulation-only config'te.
- Kabul kriterleri:
  - [x] Her topic `compatibility/topic_contract.yaml`'daki ad, tip, frame ve QoS ile yayında: LiDAR points, IMU, GNSS, ön kamera image/info, dedektör reading/status (`test_sim_sensors.py`; elle `ros2 topic info -v`/`hz` ile de görüldü: LiDAR ~9 Hz, kamera ~13.5 Hz yazılımsal render).
  - [x] Ortama özel alias topic yok (yayın yapılan her topic sözleşmede, altyapıda veya `/sim/*` test kanalında).
  - [x] `SIMULATION_SMOKE_TEST.md` 4. ve 5. adımları geçiyor (scan R6'da, tekerlek odometrisi R4'te).
- Son oturum: 2026-10-28 — R3 tamamlandı: Gazebo LiDAR/IMU/GNSS/kamera + köprü (QoS sözleşmeden türetiliyor), sentetik zemin dedektörü (seed'li zararsız hedef senaryosu, gürültü/kaçırma/sahte sinyal/degrade enjeksiyonu, poz yoksa FAULT), görsel hedef işaretçileri, 37/37 test iki koşuda yeşil. Bulgular: köprü varsayılan RELIABLE (override eklendi); Fortress NavSat gürültüsünü derece uyguluyor (Xacro metre→derece). ADR: `/sim/*` test-only ground truth. Sonraki adım: R4 TrackedVehicle/TrackController sürüşü + palet odometrisi + `rover_vehicle` watchdog.

### R4 — Palet sürüşü, odometri ve `rover_vehicle` adapter

- Durum: DONE
- Takvim hedefi: W02 (02-08 Kas); güvenli hız zinciri W04'te R7/R8 ile kabul edilir.
- Hedef: Final `/cmd_vel`'den rover hareketine giden yol; temel watchdog.
- Kapsam: Gazebo `TrackedVehicle` + `TrackController` (kendi TF'i köprülenmez) → `/sensors/odometry/wheel` (`odom`/`base_link`, TF yayınlamaz). `rover_vehicle` düğümü `/cmd_vel`'i alıp özel sim aktüatör topic'ine verir; komut zaman aşımında sıfır. `/vehicle/status` (DiagnosticArray) ve sim `/vehicle/battery`.
- Kabul kriterleri:
  - [x] Test amaçlı `/cmd_vel` ile rover ileri/dönüş yapıyor — gerçek palet fiziğiyle (0.5 m/s → +2.56 m; +angular.z sola dönüş), `test_sim_drive.py`.
  - [x] `/cmd_vel` kesilince rover duruyor (watchdog 0.5 s sim değeri; Gazebo `max_command_age` ikinci katman).
  - [x] Palet odometrisi TF yayınlamıyor (`/sensors/odometry/wheel` `odom`/`base_link` + kovaryans; `/tf`'te odom→base_link yok).
- Son oturum: 2026-10-28 — R4 tamamlandı. Fortress palet sistemi stok Jammy DART 6.12 ile çalışmıyordu (resmi örnek de); Oğuzhan'ın isteğiyle upstream DART 6.13.2 + ign-physics 5.4.0 dartsim eklentisi `Dockerfile.sim`'de derleniyor (ADR), yön işareti `track_orientation` ile düzeltildi; palet çarpışma adları sürtünme için düzeltildi. `rover_vehicle` (watchdog, limit, odometri relay, status/battery) + `vehicle_model.yaml`. Yeni image 3e939f1'de 51/51 test iki koşuda yeşil. Sonraki adım: R5 `robot_localization` EKF; `/sim/ground_truth/odometry` yalnız test karşılaştırması için.

### R5 — Lokal EKF (`odom -> base_link`)

- Durum: DONE
- Takvim hedefi: W03 (09-15 Kas).
- Hedef: TF sahipliği sözleşmesinin ilk yarısı.
- Kapsam: `rover_localization` içinde `robot_localization` EKF (tekerlek odometrisi + IMU), sim parametreleri; `/localization/odometry`.
- Kabul kriterleri:
  - [x] `odom -> base_link`'in tek yayıncısı EKF (`/tf` yayıncıları yalnız `local_ekf` + `robot_state_publisher`; sürüş tarafı TF yayınlamıyor), `test_sim_localization.py`.
  - [x] `/localization/odometry` frame'leri `odom`/`base_link`, RELIABLE, tek yayıncı `local_ekf`, sim zamanı.
  - [x] Rover sürülünce EKF pozu ile Gazebo gerçek pozu uyumlu: `EXP_SLAM_002` (`workspaces/rover_core/experiments/`), önceden sabit eşik 0.25 m / 0.10 rad; ölçülen 0.007 m / 0.0001 rad (L1, fiziksel iddia değil).
- Son oturum: 2026-10-28 — R5 tamamlandı. Önce Oğuzhan GUI'de teleop ile rover'ı sürdü (gnome-terminal tuşları teleop'a iletmiyordu; VS Code terminalinde `docker exec -it` ile çalıştı). `rover_localization`: `local_ekf` (robot_localization 3.5.4, 3D mod, palet odometrisi gövde hızları + IMU roll/pitch/açısal hızlar; mutlak IMU yaw ve integre odometri pozu kullanılmıyor) → `/localization/odometry` + tek `odom -> base_link`. Fortress IMU kovaryansını sıfır verdiği için IMU `/sim/sensors/imu/raw`'a köprülendi; `sim_imu_adapter.py` sözleşme `/sensors/imu/data`'yı `sensor_models.yaml` kovaryansıyla yayınlıyor (ADR). Sonraki adım: R6 — 3B haritalama yığını seçimi ADR'si (benchmark/kanıt) ve `map -> odom` sahibi.

### R6 — Core 3D mapping + Nav map products

- Durum: DONE
- Takvim hedefi: W03'te stack/projeksiyon ADR kararı; W04'te çalışan 3B/2D/2.5D ürünleri.
- Hedef: Core 3D map ile Nav2'nin kullanacağı 2D/2.5D ürünleri aynı `map` frame ve tek TF ownership altında üretmek.
- Kapsam (2026-11-04 güncel): GLIM 1.2.2 LiDAR-inertial 3B harita + `lio_map_bridge` (`map -> odom`, `/localization/pose`, `/mapping/points`; ROS 1.4.0) -> `pointcloud_to_laserscan` seviye `base_link` taraması -> 3B haritadan `/mapping/map` ve `/mapping/traversability` projeksiyonu -> harita kaydetme/sürümleme. SLAM Toolbox canonical değil.
- TURAN notu (2026-11-04, Oğuzhan kararıyla güncellendi): R6 C yolunu (GLIM LiDAR-inertial) izler; sim LiDAR Airy 96 aday profili ve öne yatay montajdır, gövde zarfı as-is ölçülerdir (ilk dilim ADR'si). Seçim öne yatay yarımkürede bozulmamalı: arka kör alan, `/sensors/lidar/scan` projeksiyonunun anlamı ve R7 tazelik kaynağı ADR'de açıkça ele alınır.
- Kabul kriterleri:
  - [x] 3B mapper, point-cloud-to-scan ve 2.5D traversability seçimi test dünyası/hesaplama kanıtıyla ADR'de; gerçek sensör parametresi gibi sunulmuyor. (ADR "R6 LiDAR-Inertial Haritalama" + "R6 2D/2.5D Harita Projeksiyonu", `EXP_SLAM_003`, CPU/bellek ölçümü; eşikler sim yer tutucusu.)
  - [x] ADR, Airy 96 öne yatay aday geometrisine uyarlanabilirliği ve contract'taki `/localization/pose` (frame `map`) üreticisini açıkça bağlıyor. (Sim LiDAR Airy aday profili; üretici `lio_map_bridge`, ROS 1.4.0.)
  - [x] `map -> odom -> base_link` kesintisiz; her edge'in tek yayıncısı var. (`test_sim_mapping.py` test_1 + `test_sim_localization.py` test_2, 2026-11-04.)
  - [x] `/mapping/points` core 3D output and `/mapping/traversability` publish with valid frame/time. (`test_sim_mapping.py` test_4/test_5.)
  - [x] Test dünyasında gezinti sonrası 3D/2D products tutarlı; kayıtlı `EXP_SLAM_001`. (Harita pozu 0.011 m; 2D doluluk kesinliği 0.956; test_6.)
  - [x] `SIMULATION_SMOKE_TEST.md` tamamen geçiyor; `_shared/HANDOFF.md` smoke test kaydı kapanıyor. (Altı madde otomatik; handoff 2026-11-07 CLOSED.)
- Son oturum: 2026-11-04 — İlk dilim (`R6-REAL-TANK-SLICE1-026`): Oğuzhan'ın as-is ölçüleri (1300 × 772 × 486 mm) modele, sim LiDAR Airy 96 aday datasheet profili ve öne yatay montaj, `Dockerfile.sim`'e sabit sürümlü GLIM 1.2.2 (ADR). Tam suit koşuldu (tek etiket testi düzeltildi). GLIM fizibilite denemesi: LiDAR-IMU dönüşümü doğru; kusursuz düz sim zemininde sensöre sabit tarama deseni dönüşü bastırıyor (zemin kırpılınca 9.5 m karışık rotada 0.057 m / 0.5°, EKF 0.33 m). Kabul değil, teşhis. Kalan: gerçekçi arazi dünyası; R6 haritalama ADR'si (GLIM TF yalıtımı, `map -> odom` sahibi, `/sensors/lidar/scan` frame'i, ROS 1.4.0); GLIM entegrasyonu ve `EXP_SLAM_001`. İkinci dilim (`R6-TERRAIN-SLICE2-027`): görsel mikro-rölyef + 12 kaya, tam suit 68/68; `EXP_SLAM_003` (13 deneme) gösterdi ki yatık montajda zemin noktaları dönüşü bastırıyor, zemin bandı çıkarılınca GLIM 0.031 m / 0.95° (EKF 0.341 m). Üçüncü dilim (`R6-WOODED-WORLD-028`): Oğuzhan'ın isteğiyle ağaçlık-kayalık toprak açıklık (162 ağaç, 90 çalı, 140 kaya), tam suit 70/70; GLIM bu ortamda 4 mm / 0°. Dördüncü dilim (`R6-LIO-INTEGRATION-029`): GLIM entegre (ADR + ROS contract 1.4.0): `lio_map_bridge` tek `map -> odom` yayıncısı, `/localization/pose`, `/mapping/points`, seviye `base_link` taraması; `EXP_SLAM_001` LIO dilimi 0.013 m / 0.001 rad (eşik 0.20 m / 0.07 rad). Kalan: `/mapping/map` + `/mapping/traversability` projeksiyonu, harita kaydetme ve tam `EXP_SLAM_001`. Beşinci dilim (`R6-MAP-PROJECTION-030`, 2026-11-07): `map_projection` (`/mapping/map`, `/mapping/traversability`); Oğuzhan'ın RViz görüntüsündeki dikey levha LiDAR öz-dönüşüydü (montaj gövde ön kenarının gerisinde) → LiDAR x 0.68, kamera mast üstü, öz-dönüş regresyon testi; tam suit 94/94 (2 atlanan, İlker'in model dosyası gerektiren testleri). R6 DONE. Harita kaydetme/sürümleme R13'e taşındı. Ardından denetim (`R6-MAP-AUDIT-031`): 3B harita canlı değildi (GLIM global haritası seyrek) → canlı voksel `/mapping/points`; geçici yanlış doluluklar kalıcıydı → tarama-sayısı kanıtı, 20 m menzil; inert işaretler orijindeydi → düzeltildi; Humble rclpy kapanış yarışı → giderildi; test 15 m kesinlik ve 10 m duyarlılık eşikleriyle güçlendi. Tek sonraki adım: R7 `rover_vehicle` tazelik kilidi.

### R7 — `rover_vehicle` freshness interlock

- Durum: DONE
- Takvim hedefi: W04 (16-22 Kas); R8'den ve hareketli survey'den önce. 2026-11-07'de erken tamamlandı.
- Hedef: Humble Collision Monitor'ün fail-open açığının yazılımda kapatılması.
- Kapsam: `rover_vehicle` içinde `/cmd_vel` ve `/sensors/lidar/scan` tazelik kontrolü; biri bayatsa sıfır hız ve `/vehicle/status` uyarısı. Zaman aşımı değerleri simulation-only.
- Kabul kriterleri:
  - [x] LiDAR durdurulunca sıfır olmayan komut aktüatöre gitmiyor. (`test_freshness_interlock.py` faz C: 0.19 s'de durma, sim eşiği 0.3 s; canlı Gazebo'da `pointcloud_to_laserscan` öldürülünce 0.22 s'de aktüatör 0, araç hızı 0, durum WARN.)
  - [x] `/cmd_vel` kesilince aynı davranış. (Faz D: 0.45 s, eşik 0.5 s; R4 `test_sim_drive.py` bekçi testi.)
  - [x] Tazelik geri gelince kontrollü devam. (Faz B: ilk adım ≤ ivme × periyot, monoton rampa; canlı Gazebo'da 0.58 s'de rampalı devam.)
  - [x] `demonstrate_humble_stale_scan_fail_open.sh` senaryosu artık `rover_vehicle` çıkışında durdu olarak gözleniyor. (Faz A: eski damgalı taramada gerçek Humble Collision Monitor 0.2 m/s geçirirken aktüatör 0.)
- Son oturum: 2026-11-07 — `R7-FRESHNESS-INTERLOCK-032`: tarama tazeliği başlık damgasından (eski damgayı da yakalar), durdurma anında, devam ivme sınırlı; ADR "R7 `rover_vehicle` Komut/LiDAR Tazelik Kilidi". Canlı sürüşte tarama yaşı ortanca 40 ms / en fazla 64 ms, 150 örnekte 0 yanlış durma. Tam suit, `develop`'ta da var olan bir R6 kusurunu yakaladı: öne yatık LiDAR ön dedektör işaretini taramada aracın ~0.7 m önünde kalıcı engel olarak görüyordu → `lidar_self_filter` (gövde + ön modül kutusu, özel `/lidar_self_filter/points`); filtreli zincirde tarama yaşı en fazla 100 ms (headless, gerçek zaman oranı 0.35), filtre kesilince de durma. Fiziksel değerler TBD, fiziksel hareket kapısı kapalı. Tek sonraki adım: R8 Nav2 + teleop komut zinciri kabulü.

### R8 — Nav2 + teleop komut zinciri kabulü

- Durum: DONE
- Takvim hedefi: W04 (16-22 Kas), R13/R14 otonom yürütmeden önce. 2026-11-11 simülasyonda erken tamamlandı.
- Hedef: `CONTROL_CHAIN_ACCEPTANCE.md`'nin tamamı.
- Kapsam: Proje Nav2 params dosyası (sim footprint `sandbox_dimensions.yaml` ile uyumlu); `safe_navigation.launch.py` + SLAM/EKF birlikte; `teleop_twist_keyboard` → `/cmd_vel_teleop`; `/navigation/status` adapter'ı.
- Kabul kriterleri:
  - [x] Haritada tek hedefe otonom gidiş; engelden kaçınma (`EXP_NAV_001`).
  - [x] Spin/backup recovery sırasında doğrudan `/cmd_vel` yayıncısı oluşmuyor (`check_velocity_authority.py --full-chain`).
  - [x] Teleop mux önceliğiyle devralıyor ve yine smoother + Collision Monitor'den geçiyor.
  - [x] Bayat girdi testleri R7 ile birlikte geçiyor; `_shared/HANDOFF.md` komut zinciri kaydı kapanıyor.
- Son oturum: 2026-11-11 — `R8-NAV2-CHAIN-034`: proje Nav2 parametreleri `config/nav2_simulation.yaml` (Regulated Pure Pursuit, NavFn, global `/mapping/traversability`, lokal tarama, inf temizlemez, `assisted_teleop` yok); `sim.launch.py navigation:=true`; `/navigation/status` aktarıcısı; ayak izi gövde + ön modül, Collision Monitor bölgesi öz-filtre kutusunun dışına taşındı (eski bölge kutunun içindeydi, hiç tetiklenemezdi), ince son çare bandı (Humble bölgesi yönden bağımsız, dönüş/geri gitmeyi de durdurur); ADR "R8 Nav2 Proje Parametreleri". `test_sim_navigation`: (10, 3.5) hedefi SUCCEEDED, kutuya en az 1.18 m, hata 0.37-0.38 m; spin 1.57-1.59 rad, backup 0.29-0.30 m; teleop önceliği, `/cmd_vel` ≤ 0.80 rad/s, Nav2 devam; direkt `/cmd_vel` yayıncısı 0. Tam suit 124 test, 0 hata. Fiziksel değerler TBD, fiziksel hareket kapısı kapalı. Tek sonraki adım: R13 bounded coverage + survey state.

### R13 — Bounded coverage + survey state

- Durum: IN_PROGRESS
- Takvim hedefi: W05 (23-29 Kas), G03 ilk entegrasyon kesiti; Nav2 hareket kabulü R8'e bağlı.
- Hedef: Ground Station'ın verdiği local-map polygon içindeki ulaşılabilir alanı audit edilebilir policy ile taramak.
- Kapsam: `SurveyArea`, detector swath/overlap/footprint/localization uncertainty config, forward/large-radius lane planning, `/mapping/survey_state`, `/mission/survey_status`; unknown/degraded/unreachable ayrımı. R6'dan taşınan: haritayı (`/mapping/points` + 2D/2.5D ızgaralar) görev başına sürüm/zaman/frame bilgisiyle kaydetme ve geri yükleme. (2026-11-23: `mission_map_recorder`/`mission_map_player`, ADR "R13 Görev Başına Harita Arşivi"; Gazebo EXP_HAZARD_001 R9 regresyonu 3/3 arşiv denetimiyle; arşive yeniden konumlanma açık.)
- Kabul kriterleri:
  - [x] Self-intersecting/invalid/WGS84 polygon rejected; valid local-map polygon accepted. (dilim 1: `test_coverage.py`, `test_sim_survey` test_1)
  - [x] Only valid health/pose/height samples create `scanned_no_indication`; terminology tests reject safe/cleared inference. (dilim 1: geçerlilik + terminoloji testleri; yükseklik pozdan türetiliyor, okumada alan yok)
  - [ ] Pivot/reverse never sweeps unvalidated ground unless policy proves coverage. (Kısmi: geri gitme her zaman denetleniyor (dilim 2b); boşluk turu dönüşleri yalnız taranmış zeminde (dilim 2c); dedektör geçersizken araç tutuluyor; şerit parçası uçlarındaki dönüşler ölçülüyor, en çok 0.16 m² / tarama — dilim 2d: şerit uçlarını dönüş yarıçapı kadar poligon dışına uzatmak)
  - [x] Requested/reachable/scanned/degraded/unknown/unreachable area metrics recorded in `EXP_SURVEY_001`. (dilim 1 nominal; dilim 2b engelli EXP_SURVEY_003 3 tekrar × 3 düzen; dilim 2c bozulmuş dedektör EXP_SURVEY_004 3 tekrar)
- Son oturum: 2026-11-23 — `R9-GATEWAY-044` içinde R13 harita arşivi Gazebo'da doğrulandı (tarama sonu arşiv, 5 katman, sağlamalar, kanıt ızgarası son yayınla aynı; 3/3). Açık: arşive yeniden konumlanma, Ground Station'a arşiv aktarımı (R10/T5), Pivot kriterinin sahip incelemesi, büyük kutu süresi.
- Önceki oturum: 2026-11-22 — `R13-SURVEY-SLICE2D-042` (dilim 2a `R13-SURVEY-SLICE2A-038`, 2b `R13-SURVEY-SLICE2B-040`, 2c `R13-SURVEY-SLICE2C-041`): engelli alanda kilitlenmesiz ve `completed` tarama (boşluk kapatma turu, taranmış izde geri çekilen kapalı döngü yoklamalar, Nav2/araç paletli uyumu), bozulmuş dedektörde yeniden tarama ve araç tutma, şerit ucu dönüşleri poligon dışında (kabul 3: poligon içinde gövde girişleri yalnız Nav2 geçişlerinde, ≤ 0.12 m²). Açık: sınır dışı dönüş zemini için sahip incelemesi, Nav2 geçişleri, harita kaydet/geri yükle, süre verimliliği. Tek sonraki adım: R14 dilim 1 Gazebo kabulü.
- Önceki oturum: 2026-11-11 — `R13-SURVEY-SLICE1-037`: `rover_survey` SurveyArea (`survey_area`), boustrophedon şeritler, kanıt ızgarası, durum/rota, Gateway tarama köprüsü (ADR "R13 Dilim 1"). Gazebo 4 × 3 m alan `completed` 12/12 m²; canlı UI yolu `partial` (%2.7 kalıntı). Açık: kabul 3 (şerit uçlarında yerinde dönüş taranmamış zemini süpürmemeli), bozulmuş/erişilemez senaryo metrikleri, harita kaydet/geri yükle. Tek sonraki adım: R13 dilim 2.

### R14 — Synthetic anomaly + hazard keep-out/replan

- Durum: BLOCKED
- Durum notu: dilim 1 simülasyonda kabul edildi (2026-11-23); kalan madde 4 AI anomali düğümü B4 ve gerçek EXP_GROUND_001 bağlantısını bekliyor (Baran). R hattında tek `IN_PROGRESS` kuralı için `BLOCKED` (2026-11-23 düzeltme: önceki kayıt durum hücresine açıklama eklemişti ve doğrulayıcı satırı atlıyordu).
- Takvim hedefi: W05 ilk keep-out/replan, W07 sentetik survey regresyonu; G03 partial olabilir.
- Hedef: Detector indication'ı haritada suspected-hazard bölgesine dönüştürmek ve kalan reachable coverage'a otonom devam etmek.
- Bağımlılık: R3/R8/R13 ve İlker/Baran'ın contract-valid anomaly evidence node'u veya açıkça etiketli deterministic baseline.
- Kapsam: `/perception/ground_anomalies` -> `/mapping/hazard_zones` -> Nav2 keep-out, `/navigation/survey_route`, silent event/audit and route revision.
- Kabul kriterleri:
  - [x] Repeated synthetic observations form stable anomaly ID/uncertainty zone; single event is not called confirmed mine. (EXP_HAZARD_001 deneme 7: tek kararlı anomali, n 11–17, hata 0.12–0.16 m, `SUSPECTED_HAZARD`; Rover Core'un etiketli geçici üreticisiyle, B4 değil)
  - [x] Valid alternate path replans without per-event operator approval and never enters keep-out. (`hazard_replan`, keep-out içinde gövde 0.00 m², EXP_HAZARD_001 ve EXP_SURVEY_003 kabul 3, 3/3)
  - [x] No valid path marks subarea unreachable and mission partial/failed; no forced crossing. (kanonik madde 7: `only through keep-out` alanı erişilemez, tarama gerekçeli `partial`)
  - [ ] `EXP_GROUND_001` and `EXP_NAV_###` record false events/localization/replan/keep-out metrics. (Kısmi: replan/keep-out/konum hatası EXP_HAZARD_001'de; yanlış olay metrikleri ve EXP_GROUND_001 bağlantısı Baran'ın B4 düğümüyle)
- Son oturum: 2026-11-23 — `R14-HAZARD-SLICE1-043`: belirti → `/perception/ground_anomalies` (etiketli geçici üretici) → `rover_hazard` bölge + şişirilmiş Nav2 keep-out maskesi → hedef iptali, kendi izinden/yaklaşma zemininden geri çekilme, onaysız yeniden planlama; madde 7 sınıflaması; dönüş noktası denetimi ve şerit sürdürme; sonda planlanan çizgide; boşlukta dedektör beklemesi. Üç kabul zinciri (r14k, r14m geçmedi; r14q 9/9 geçti). Açık: sahip incelemeleri (yaklaşma zemini, kendi iz, sürdürülen şerit ucu poligon içinde), büyük kutu süresi, B4. Tek sonraki adım: R9 Gateway (harita arşivi ve survey/anomali köprüsü).

### R9 — Gateway ROS tarafı v1.3

- Durum: DONE
- Durum notu: 2026-11-23 bütün kriterler simülasyonda geçti; gerçek broker kimlik/TLS ve yeniden bağlanma R12 kapsamında.
- Takvim hedefi: W06 (30 Kas-06 Ara); G04 için Gazebo dış sınırı.
- Hedef: Ground Station'ın Gazebo rover'ı Fake Rover ile aynı sözleşmeden sürebilmesi.
- Kapsam: Existing navigate/stop/return-home plus `command/survey_area` -> `SurveyArea`; telemetry/mission plus survey status, ground anomalies and candidate route; schema validation/dedupe/stale/retained rules. Raw point cloud/video/detector packets never MQTT.
- Kabul kriterleri:
  - [x] `interfaces/examples` ve negatif vakalar Gateway üzerinden geçiyor. (telemetri: `test_telemetry.py`; komut örneklerinin hepsi ve zorunlu negatif vakalar alımdan: `test_commands.py`, 2026-11-22 `2683f6c`)
  - [x] Yerel broker ile navigate → running → completed akışı gözleniyor. (2026-11-11 komut dilimi: canlı GUI sim + mosquitto + `gs-backend`; stop → cancelled, return_home dahil. 2026-11-23 survey_area için otomatik: `test_sim_gateway_survey.py` EXP_GATEWAY_001 3/3, geçersiz mesaj 0.)
  - [x] Aynı `message_id` iki kez çalışmıyor; bayat retained durum reddediliyor. (komut dedupe ve retained komut reddi `test_commands.py`'de; SurveyArea yolunda aynı `message_id` Gazebo'da tek `accepted`, EXP_GATEWAY_001 3/3)
- Son oturum: 2026-11-23 — `R9-GATEWAY-044`: `/perception/ground_anomalies` → MQTT `perception/ground_anomalies` (yalnız etkin tarama, tam liste, ≤ 1 Hz, retained değil, şema denetimli); komut örnekleri ve negatif vakalar alımdan; Gazebo + Gateway + broker uçtan uca test EXP_GATEWAY_001 3/3 (geçersiz 0, tek `accepted`, `completed`, anomali hatası 0.13–0.17 m, retained kuralları). R13 harita arşivi aynı dalda Gazebo'da 3/3. MQTT 1.1.0 / payload 1.0.0 değişmedi. Açık (R12): broker yeniden başlayınca retained durumu yeniden gönderme, kimlik/TLS. Tek sonraki adım: R15 renkli bulut açılış argümanı.
- Önceki oturum: 2026-11-08 — Plan değişikliği (Oğuzhan, "tamam başla"): 13 Kasım sunumu için yalnız **telemetri dilimi** (`GATEWAY-TELEMETRY-033`) R8'in önüne çekildi; sim/bag → MQTT pose/status/battery → Zeynep'in backend/UI'ı (ADR "Gateway Telemetri Dilimi"). Komut köprüsü, dedupe ve survey kısmı R9'da kalır; R sırası ve Current MVP R8 değişmez. 2026-11-11 — Oğuzhan'ın isteğiyle **komut dilimi** de öne çekildi (`GATEWAY-COMMANDS-035`, ADR "Gateway Komut Dilimi"): navigate/stop/return_home → Nav2, `mission/status`, `autonomous`; `survey_area` R13'e kadar `failed SURVEY_NOT_AVAILABLE`. R9'da kalan: SurveyArea, survey_status/route/anomaly köprüsü. R sırası ve Current MVP R13 değişmez.

### R15 — Ön RGB-LiDAR renkli 3B bulut entegrasyonu

- Durum: TODO
- Takvim hedefi: W07 (07-13 Ara), G05; AI'nin sim kalibrasyon/renklendirme handoff'u ile.
- Hedef: Minimum tek ön RGB kamera ile görünen LiDAR noktalarını renkleyip canonical core 3B çıktıyı Ground Station görüntüleme hattına devretmek.
- Kapsam: AI/Perception'ın intrinsic/extrinsic/zaman eşleşmesi fixture'ını Rover Core TF ve sim LiDAR/kamera akışıyla doğrulama; `/perception/lidar/colorized_points` tip/frame/QoS'u ve 3B görüntüleme aktarım sınırını koruma. Noktalar kamera FOV dışında renksiz kalabilir; gerçek kamera/LiDAR kalibrasyonu claim edilmez.
- Kabul kriterleri:
  - [x] Sim kalibrasyon dosya revizyonu, TF ve timestamp eşleşmesi kayıtlı; sözleşme dışı frame/topic yok. (EXP_COLOR_001 3/3: `colorizer_node.yaml` değişmeden, sim TF/kamera bilgisi; damgaların %100'ü bir tarama damgasına eşit; tek yayıncı, `map`, sözleşme alanları)
  - [x] Colorized point cloud canonical topic'te yayınlanıyor; görünür/görünmez noktalar ve reprojection hatası `EXP_FUSION_001` ile ölçülüyor. (İlker EXP_FUSION_001–003; kanonik açılış `sim.launch.py colorized_points:=true`, EXP_COLOR_001 kutu geometrisi/rengi durma ve dönüşte)
  - [ ] Zeynep'e 3B veri biçimi/örnek/perf handoff'u verildi; UI/Gateway bunu ayrı katmanda tüketebilir. (Kısmi: İlker'in `ai/samples/ground_station_v0.1` PLY örneği ve handoff'u 2026-11-25; Zeynep'in geri bildirimi ve 3B aktarım sınırı (T5) açık)
- Son oturum: 2026-11-23 — `R15-COLOR-BRINGUP-045`: `sim.launch.py colorized_points:=true` İlker'in renklendiricisini kanonik simde açar (varsayılan kapalı, CPU). EXP_COLOR_001 deneme 1 entegrasyon kusuru buldu (`--symlink-install` ile düğüm modülünü bulamıyor); açılışta kapsamlı `PYTHONPATH` ile çözüldü, kalıcı düzeltme İlker'e devredildi. Deneme 2 3/3: damga eşleşmesi 1.000, görüşte 1.0000, kutu noktaları kutu üstünde ve kahverengi (durma ve dönüş). Durum `TODO` kalır (R hattında tek `IN_PROGRESS`: R13). Açık: madde 3 (Zeynep), tespit düğümü açılışı (Oğuzhan'ın ONNX/model kararı). Tek sonraki adım: R12 broker yeniden bağlanma ve retained tazeliği.

### R10 — Ground Station ile survey uçtan uca sim entegrasyonu

- Durum: TODO
- Takvim hedefi: W06 ilk Gateway kesiti, W07 renkli 3B/tehlike ortak örneği, W08 tam Gazebo provası.
- Hedef: Kanonik senaryonun ilk çalıştırılması.
- Bağımlılık: Zeynep'in backend + Fake Rover işi hazır olmalı.
- Kapsam: `integration` profili, tek koordinatör; Zeynep'in Mac'i frozen Gateway contract'ına bağlanır; UI polygon -> Gazebo coverage/3D map -> anomaly/keep-out/replan -> survey state/route/status UI.
- Kabul kriterleri:
  - [ ] Fake Rover'dan Gazebo Gateway'e geçişte UI/backend kodu değişmiyor.
  - [ ] Sonuç `_shared/WORKLOG.md` ve `EXP_GCS_001` olarak kayıtlı.
- Son oturum: —

### R11 — Visual + ground-anomaly perception bağlantısı

- Durum: TODO
- Takvim hedefi: W07-W08; İlker/Baran handoff'u ile.
- Hedef: Simüle camera detections and ground-detector anomaly evidence reach autonomy/Gateway/UI with separate semantics.
- Bağımlılık: İlker/Baran'ın contract-valid `/perception/detections` ve `/perception/ground_anomalies` outputs.
- Kapsam: Gazebo visual objects + inert virtual ground targets; both Gateway translations; AI cannot command vehicle.
- Kabul kriterleri:
  - [ ] Sim kamera görüntüsü AI node'una ulaşıyor.
  - [ ] Tespitler şemaya uygun olarak MQTT'de ve UI'da görünüyor. (Kısmi 2026-11-24: Gateway bağlantısı EXP_GATEWAY_004 3/3 yedek dedektörle, MQTT'de şemaya uygun; gerçek dedektörle ölçüm ve UI İlker/Zeynep'te.)
- Karar (2026-11-24, ADR "R11/R15 Algılama ..."):
  - model dosyaları `ai-models-v1` pre-release ile (İlker yükler);
  - algılama sim imajında (`onnxruntime` 1.23.2 CPU);
  - `sim.launch.py detections:=true` (model ya da runtime yoksa sim açılır, neden günlükte);
  - çeviri fonksiyonu İlker'in PR'ı, Gateway bağlantısı ve uçtan uca test Rover Core'da;
  - sürüm meta verisi `/perception_detector` parametrelerinden.
- Son oturum: 2026-11-24 — `R11-PERCEPTION-BRINGUP-053`: `detections` / `detections_model` argümanları, `Dockerfile.sim` onnxruntime katmanı, `test_sim_detections.py` (iki durumu da sınar), `GIT_WORKFLOW` ön sürüm kuralı, `xhost` düzeltmesi, İlker'in HANDOFF kayıtlarına Rover Core yanıtı. Durum `TODO` kalır (R hattında tek `IN_PROGRESS` R13). Tek sonraki adım: İlker'in çeviri fonksiyonu PR'ı ve `ai-models-v1` yüklemesi.
- Son oturum: 2026-11-24 — `R11-GATEWAY-DETECTIONS-059`: İlker'in çeviri fonksiyonu (PR #36) alındı. Gateway `/perception/detections` + `camera_info` boyutu + `/perception_detector` sürüm parametreleri (5 s'de bir yeniden okunur), en çok 5/s, retained değil, `telemetry.launch.py detections:=true` (varsayılan). Birim 53 test 3/3; Gazebo + broker EXP_GATEWAY_004 3/3 (yedek dedektör; 300 mesaj, 5.00 Hz, geçersiz 0). Durum `TODO` kalır (gerçek dedektörle ölçüm ve UI). Tek sonraki adım: İlker'in W08 yol ölçümü (PR #38) gerçek dedektörle.

### R12 — Hata senaryoları ve `sim-v0.1` sürümü

- Durum: TODO
- Takvim hedefi: W08 fault provası; W09/G07 sürüm adayı; **31 Aralık W10/G08 yazılım bitişi**.
- Hedef: İlk gösterilebilir simülasyon sürümü.
- Kapsam: Sensor/detector/localization loss, degraded scan, no valid route, MQTT reconnect, low battery (sim), cancellation; explicit partial/fail and no unsafe claim; release checklist. `develop` -> `main` terfisi ayrı yetkili release adımıdır.
- Kabul kriterleri:
  - [ ] Hata senaryolarında sistem güvenli durumda ve anlaşılır hata veriyor. (Kısmi, simülasyon: bozulmuş dedektör EXP_SURVEY_004; geçerli rota yok / bölge arkası madde 7 EXP_HAZARD_001; MQTT broker kesintisi EXP_GATEWAY_002 3/3; operatör durdurması EXP_GATEWAY_003 3/3; lokalizasyon kaybı (GLIM düzeltmesi kesilir) EXP_SURVEY_005 3/3; LiDAR kaybı EXP_SURVEY_006 3/3; dedektör sessizliği (okuma gelmez) EXP_SURVEY_007 3/3. Düşük batarya (sahip kararı 2026-11-24, simülasyon eşikleri %20 uyarı / %10 kritik): uyarıda yeni tarama `BATTERY_LOW` ile reddedilir, kritikte tarama `partial` durur ve araç kendi izinden başlangıca döner, EXP_SURVEY_008 3/3. Açık: kamera kaybı (tarama kararına girmez), Fake Rover batarya eşitliği (Zeynep), gerçek paket eşikleri TBD)
  - [ ] Repro demo/test/parametre ve açık sınırlar `develop` üzerinde 31 Aralık kabulü için kayıtlı; release checklist sonucu ve `main` terfisi ayrı kayıtta. (Taslak: [SIM_V0_1_RELEASE_CHECKLIST.md](../../docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md) ve `scripts/run_sim_acceptance.sh`; aday commit ve sonuç kaydı henüz yok.)
- Son oturum: 2026-11-23 — `R12-GATEWAY-RECONNECT-046` (ilk R12 dilimi, R sırasından öne alınmış hata senaryosu işi; durum `TODO` kalır, R hattında tek `IN_PROGRESS` R13): Gateway son görevin retained durumunu 10 s'de bir yeniler (backend 30 s'den eskiyi reddeder), broker yeniden bağlanınca durum/tarama/rota/anomali listesini hemen gönderir, tarama sırasında anomali listesini 10 s'de bir yineler, paho beklemesi ≤ 5 s; durdurulan/değiştirilen taramanın durumu `cancelled` biter. EXP_GATEWAY_002 3/3 (R12 öncesi Gateway karşılaştırması geçmedi), EXP_GATEWAY_003 3/3. İkinci dilim `R12-LOCALIZATION-LOSS-047`: tarama örneği son kabul edilen GLIM düzeltmesinden 2.0 s'den eskiyse geçersiz (köprü tutulan `map → odom`'u taze damgayla yayınladığı için eski denetim hiç tetiklenmiyordu); araç yerinde bekler, 60 s sonra `partial` ve "map pose not current (localization lost)" ile biter. EXP_SURVEY_005 3/3, faults/hazard/survey regresyonu geçti, normal koşuda en büyük yaş 0.10 s. Üçüncü dilim `R12-SENSOR-LOSS-048`: simülasyona özel LiDAR arıza kapısı (`lidar_fault_gate:=true`, varsayılan kapalı) ile LiDAR kaybı EXP_SURVEY_006 3/3 (tazelik kilidi durdurur, tarama "localization not current" ile bekler, LiDAR dönünce `completed`; tamamen kesikte `partial`); kod incelemesinde bulunan dedektör sessizliği açığı kapatıldı (`detector_watch.silence_s` 1.0 s sim, "no detector readings (detector silent)") EXP_SURVEY_007 3/3; faults/hazard/survey regresyonu geçti, normal koşuda "detector silent" 0. `sim-v0.1` kontrol listesi taslağı ve kabul betiği eklendi. LiDAR dönüşü sonrası en büyük poz hatası (0.188 m) ek analizde kayıptan değil, harita çerçevesinin açılıştaki küçük dönüklüğünden (0.0015–0.029 rad × başlangıca uzaklık) geldi (EXP_SURVEY_006). Kabul betiği duman paketiyle konteynerde 8/8 (ilk koşuda bulunan `set -u` kusuru düzeltildi). `R12-ACCEPTANCE-049`: ilk tam kabul koşusu EXP_RELEASE_001 16/16 PASSED (`e2c1ca1`); düşük batarya seçenekleri "Proposed" ADR'de (öneri B, uygulanmadı). `R12-GCS-E2E-050`: Zeynep'in backend'i Gazebo Gateway'e karşı tarayıcısız EXP_GCS_001 3/3 (tarama, belirti, olay kaydı, durdurma); `R12-GCS-NAV-051`: git ve eve dön EXP_GCS_002 3/3. 2026-11-24 — `R12-LOW-BATTERY-054`: sahip kararı "C, ama A daki uyarı da olsun" uygulandı. `rover_vehicle` `battery_percentage` çalışma zamanı parametresi (simülasyon test kancası, boşalma modeli yok); `rover_survey` `battery.warning_pct` 20 / `critical_pct` 10 (yer tutucu). Uyarıda süren tarama devam eder, yeni tarama `failed`/`BATTERY_LOW` (zemin taranmış sayılmaz); kritikte tarama durur, araç kayıtlı kendi izinden (FollowPath, tersten) tarama başlangıcına döner, `partial` biter; eve kendiliğinden gitmez. EXP_SURVEY_008 3/3 (dönüş 4.7–5.0 m, başlangıca 0.21–0.24 m); b1'de bulunan okuma sızıntısı (`accepting` kapısı) düzeltildi, survey+gateway regresyonu 9/9. Gateway başarısız taramada düğümün kodunu (`BATTERY_LOW`) iletir. Fake Rover eşitliği Zeynep'e devredildi. 2026-11-24 — `R12-GLIM-HEADING-055`: İlker'in içe aktarma düzeltmesi sonrası `sim.launch.py` `PYTHONPATH` eklemesi kaldırıldı. Renkli bulut tekrarında bulunan harita yön hatası (GLIM `LOOSE` açılışı, duran araçta −0.032…+0.027 rad) `NAIVE` açılışla ≤ 0.0001 rad oldu (EXP_SLAM_004 6/6). LiDAR dönüşü sonrası poz hatası 0.188 m'den 0.020 m'ye indi. Tam kabul EXP_RELEASE_002 (`1eee0b7`) 17/18; tek düşüş `ros_gz` köprüsünün kapanış çökmesi, yinelemede 3/3. Tek sonraki adım: Oğuzhan'ın `sim-v0.1` aday commit kararı.

## TURAN Ürün Dilimleri (T hattı)

Kaynak: [TURAN_PRODUCT_VALIDATION.md](../../docs/11_testing/TURAN_PRODUCT_VALIDATION.md) "sonraki kod görevleri". Her T maddesi önce ayrı ADR ile başlar; uygulama aynı görevde canonical docs + `compatibility/` + schema/example + Fake/Gazebo/Physical parity testleriyle birlikte gelir. Varsayılan sıra R12'den sonradır; öne çekme Oğuzhan'ın açık onayıyla yapılır ve R hattını geciktirmez.

### R16 — Zorlu arazi: eğim, merdiven, negatif engeller (sim)

- Durum: TODO
- Takvim hedefi: R12 sonrası ana iş; dilimler 2026-11-24'te başladı. Fiziksel doğrulama H hattında.
- Hedef: Dağlık, taşlık, eğimli arazide ve merdivende otonom hareket; çukur, hendek, uçurum ve merdiven boşluğu gibi negatif engellere hiç girmemek.
- Kapsam: [ROUGH_TERRAIN_AUTONOMY.md](../../docs/05_autonomy/ROUGH_TERRAIN_AUTONOMY.md) RT-1…RT-10 ve [ROUGH_TERRAIN_TEST_WORLD.md](../../docs/08_simulation_gazebo/ROUGH_TERRAIN_TEST_WORLD.md) P1…P9. Araç sınırları mekanik veri gelene kadar simülasyon yer tutucusu. Sözleşme değişmez (gerekirse ADR).
- Dilimler: (0) fizik denemesi EXP_TERRAIN_001; (1) test dünyası ve gerçek geometri manifesti; (2) harita: adım, yön bilgili eğim, negatif engel ve gölge; (3) `rover_vehicle` ileri harita kapısı ve devrilme bekçisi; (4) Nav2 politikası ve görüş mesafesine bağlı hız; (5) merdiven kipi; (6) eğimli arazide tarama.
- Kabul kriterleri:
  - [ ] Eğim parkurunda sınır altı eğimlere girip çıkıyor, sınır üstünü geçilmez sayıyor (3/3).
  - [ ] Çukur, hendek, uçurum ve merdiven boşluğu poligonlarına gövde girişi 0; hedef ötedeyse dolaşma ya da gerekçeli sonuç (3/3). (Kısmi 2026-11-25: çukur, hendek, uçurum EXP_TERRAIN_002 3/3; merdiven boşluğu ve uçurum altına dolaşarak ulaşma açık.)
  - [ ] Merdiven çıkış ve iniş, açık kenara giriş 0, roll sınır altında (3/3).
  - [ ] Devrilme bekçisi ve ileri harita kapısı testleri (3/3).
  - [ ] Eğimli alanda tarama; erişilemez zemin gerekçesiyle, "safe/clear" yok (3/3).
  - [ ] Düz alan regresyonu her dilimden sonra geçiyor. (2026-11-25 negatif engel dilimi: `run_sim_acceptance.sh all` 19/19.)
- Son oturum: 2026-11-25 — `R16-NEGATIVE-OBSTACLES-060` (önce `R16-DOCS-058`):
  - EXP_TERRAIN_001 fizik denemesi: L1 palet 30°'ye çıkar, 35°'ye çıkamaz; basamak ≤ 8 cm; merdiven yok. Önü kalkık deneme paleti merdiveni açar ama kenarda öne devrilir; mekanik ekibe girdi.
  - Zorlu arazi dünyası (üretilmiş; eğim, basamak, merdiven, çukurlu/hendekli düzlük, kayalık; ağaç/kaya).
  - Harita negatif engel kuralları ve ileri harita kapısı.
  - Konum zinciri düzeltmeleri: `level_correction`, GLIM kırpması, oylanan zemin, örtü kuralı.
  - EXP_TERRAIN_002 3/3 (çukur/hendek etrafından dolaşma, giriş 0, düşüş 0, konum ≤ 0.30 m); düz alan 19/19.
  - Eğim parkuru, dağ (3B yüzey) ve devrilme bekçisi `feature/r16-slopes-wip` dalında, henüz geçmiyor.
  - Tek sonraki adım: EXP_TERRAIN_003 eğim parkuru.
- Sonraki oturumlar (2026-11-25 – 2026-11-30, `R16-SLOPES-061`): eğimler (EXP_TERRAIN_003) ve dağ (EXP_TERRAIN_004) geçti; `sim-v0.2` (2026-11-25) ve `sim-v0.3` (2026-11-30, EXP_RELEASE_004) çıktı. Merdiven, eğimli tarama ve devrilme bekçisinin senaryo testi açık. Sağlamlık R18'e taşındı.

### R18 — Sağlamlık kampanyası ve gerçekçi zemin (sim)

- Durum: NEXT
- Takvim hedefi: `sim-v0.3` sonrası ilk iş; R17'den önce (Oğuzhan kararı 2026-11-30). Oğuzhan 2026-12-01 (salı) akşamına kadar başka bir Oğuzhan Elmas oturumunda test yaptıracak. Fiziksel doğrulama H hattında.
- Hedef: hata payını ölçmek ve düşürmek; gerçek arazinin dümdüz olmayacağını öngörmek (çakıl, ot, tümsek, kaygan zemin, karışık).
- Kapsam: [ROBUSTNESS_AND_REALISTIC_GROUND.md](../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md). Zemin değerleri sim yer tutucusu. Sözleşme değişmez (gerekirse ADR). Ot ve çakıl belirti gizleyebilir; "belirti yok" asla "temiz" değil.
- Dilimler:
  - R18.1 çok koşulu ölçüm altyapısı + mevcut parkurların ≥10 koşuluk temel çizgisi;
  - R18.2 GLIM dejenerasyon bekçisi + Z6 nesnesiz düzlük;
  - R18.3 Z1 pürüz + Z2 çakıl;
  - R18.4 Z3 ot ve örtü ayrımı;
  - R18.5 Z4 kaygan zemin;
  - R18.6 Z5 karışık parkur + dünya tohumu taraması;
  - R18.7 sürüm kararı (`sim-v0.4`, Oğuzhan).
- Kabul kriterleri:
  - [ ] Mevcut parkurlar (dağ, eğim, çukur/hendek, LiDAR kaybı, eşleme, tarama) her biri ≥10 koşuda ≥9 geçiyor; ortalama, p95, en kötü hata kayıtlı.
  - [ ] Z6'da kaçış yok (eşik altı konum hatası ya da gerekçeli durma).
  - [ ] Z1–Z5'te çıkış-dönüş ve tarama ≥10 koşuda ≥9 geçiyor; çakılda sahte engel yok; otta "safe/clear" yok.
  - [ ] İki farklı dünya tohumunda aynı sonuç.
  - [ ] Düz alan ve `sim-v0.3` regresyonu geçiyor.
- Çalışma kuralları: ölçüm yalnız `ika-r8`'de; her koşu öncesi konteyner yeniden başlatılır; eşikler koşudan önce; tek değişken; GLIM ayarları kayıt + tekrar oynatmayla (EXP_TERRAIN_004).
- Son oturum: 2026-12-03 (öğleden sonra) — 25° tırmanış ve hedefe ısrar (ADR 2026-12-03; EXP_TERRAIN_005 deneme 3 + EXP_NAV_002 **10/10**): geçilmez eğim 27°, 18–27° pahalı bant, yakın alan zemin ayırma, en yakın ulaşılabilir noktaya ısrar, başarısızlık nedeni kodları, canlı 3B harita yayıncısı (MQTT 1.2.0'a kadar kapalı; yer istasyonu Zeynep'te). `sim-v0.4` kontrol listesi koşuları başladı (EXP_RELEASE_005, aday `627be7e`).
- Önceki oturum: 2026-12-03 (sabah) — `PLATFORM-VEG-065`: yerli 22.04 kabulü EXP_PLATFORM_001 deneme 3 **10/10** (duman, dağ, pürüz, eşleme ×3). Sim yükü yarıya indi: OpenBLAS tek iş parçacığı (EXP_PERF_003; dağ −%43, eşleme −%59 çekirdek-s, 12/12). `test_sim_mapping` `test_4`'ün aralıklı düşüşü DDS alım tamponundan (`/mapping/points` %7 kayıp, EXP_NET_001; 8 MiB + `rmem_max`). Tek sonraki adım: `develop` teslimi (yerel CI) ve Oğuzhan kararları (güvenlik zinciri, incelenmemiş engel, `sim-v0.4`), sonra profiller P1–P4 ve R17.
- Daha önce: 2026-12-02 (sabah) — `R18-ROBUSTNESS-064`: ROS 1.5.0 (ADR 2026-12-01: `base_footprint`, GNSS kayma sınırı). Sayılı C2: pürüz 10/10, dağ 10/10, kaygan 10/10, Z6 5/5, regresyon 50/50; ot 8/10 (ölçüt 9). Duman 8/8, tam tarama 1/1. Kalan: ot/örtü ayrımı kararı, GNSS bedeli kabulü, `sim-v0.4`, `develop` teslimi. Tek sonraki adım: Oğuzhan kararları, ardından teslim ve R17.1.

### R17 — Yarım küre çoklu RGB renklendirme: gerçek renkli 3B harita (sim önce)

> **Unutulmayacak — ot problemi (Oğuzhan, 2026-12-03):** yüksek otun içinden güvenli geçiş çözülmeden bitmiş sayılmaz. Bugün güvenlik zinciri otu engel görüyor ve gevşetilmedi; ince sert kazık LiDAR ile ayrılmıyor. R17'nin renkli 3B bulutu üzerinde görüntü işlemeyle ot/kazık ayrımı denenecek ([ot araştırması](../../docs/15_research/VEGETATION_TRAVERSABILITY.md), EXP_VEG_001).

- Durum: TODO
- Takvim hedefi: R18 (sağlamlık, Oğuzhan kararı 2026-11-30) sonrası; mekanik kamera montajı girdisine bağlı. Fiziksel doğrulama H hattında.
- Hedef: LiDAR'ın gördüğü yarım küreyi çoklu RGB kamerayla kapsayıp 3B haritayı gerçek renginde üretmek; kalibrasyonu koddan ayrı bir araçtan yapmak (sim ve gerçek tank ayrı dosya).
- Kapsam: [HEMISPHERE_RGB_COLORIZATION.md](../../docs/15_research/HEMISPHERE_RGB_COLORIZATION.md); ADR 2026-11-28 "Yarım Küre RGB Renklendirme". Renklendirme kayıt sonrası (canlı değil); kalibrasyon yalnız montaj değişince; İlker renkli harita üzerinde tanıma yapar.
- Dilimler: R17.1 sim kamera düzeni ve konu ADR'si; R17.2 kayıt sonrası renklendirici (görünürlük, en iyi kamera); R17.3 renk tutarlılığı; R17.4 kalibrasyon aracı (iç, otomatik ilk tahmin, elle ayar, doğrulama); R17.5 renkli harita parçaları ve T5 aktarımı; R17.6 gerçek platform.
- Kabul kriterleri:
  - [ ] Simde yarım küre kapsama ve renk doğruluğu ölçümü (nesne renkleriyle), eşikler deneyde koşudan önce sabit (3/3).
  - [ ] Kalibrasyon aracında bilerek bozulan dış dönüşüm düzeltiliyor; dönme/öteleme hatası sim gerçeğine göre ölçülüyor (3/3).
  - [ ] Kalibrasyon dosyası platform başına; kod değişmeden sim ve gerçek dosya seçiliyor.
  - [ ] Düz alan ve arazi regresyonu geçiyor.
- Son oturum: 2026-11-28 — `R17-HEMISPHERE-RGB-PLAN-062`: sahiple kapsam kararları, literatür ve proje taraması, tasarım belgesi ve plan. Kod yok. Tek sonraki adım: R17.1 (R18 sonrası).

### T1 — Airy 96 aday LiDAR geometrisi sim fixture'ı

- Durum: TODO
- Takvim hedefi: Varsayılan R12 sonrası; R8 sonrası boşluk olursa öne çekilebilir.
- Hedef: Öne yatay yarımküre montajının ön zemin yoğunluğu, arka anlık kör alanı ve ön modül örtmesini simülasyonda ölçmek.
- Bağımlılık: R6 (mapper/scan seçimi), R7 (tazelik kaynağı), H1'de Airy 96 datasheet revizyonlu aday kaydı; mount pozu için Ahmet'in parametrik mast taslağı veya açık etiketli varsayım.
- Kapsam: `sensor_models.yaml` içinde generic varsayılanı bozmayan ayrı, `candidate_datasheet` etiketli profil; topic/frame adı değişmez (`/sensors/lidar/points`, `lidar_link`). Sensör "Airy 96 simülasyonu" diye ancak datasheet-parametre izi ile adlandırılır.
- Kabul kriterleri:
  - [ ] Her parametre datasheet revizyonuna izlenebilir; datasheet'te olmayan değer TBD veya açık varsayım.
  - [ ] Modülsüz ve modül hacimli iki konfigürasyon için görünür/kör hacim haritası kayıtlı; görülmeyen alan traversable/safe sayılmıyor.
  - [ ] R6 mapper/scan ve R7 tazelik kilidi aday profilde de çalışıyor; arka/geri sürüş riski `EXP_NAV` veya `EXP_SLAM` kaydında.
- Son oturum: —

### T2 — Modül durum/kimlik/profil sözleşmesi + sim tak/çıkar

- Durum: TODO
- Takvim hedefi: Varsayılan R12 sonrası; Nisa/Ahmet girdisi geldikçe ADR taslağı erkene alınabilir.
- Hedef: [Modül standardı](../../docs/09_modules/module_standard.md) yaşam döngüsünü (`absent -> ... -> mission_enabled`, `module_fault`) mantıksal sözleşmeye çevirmek.
- Bağımlılık: R8 (Nav2 footprint/hız profili), R13 (`SurveyArea`), Nisa (modül gücü/CAN/interlock), Ahmet/Sümeyye (ön bağlantı, kütle/footprint).
- Kapsam: Modül durumunun ROS/MQTT temsili için ADR; sim fixture ile modül yok/takılı/kilit açık/health kötü/veri kopuk/çıkarıldı senaryoları; profil geçişi yalnız durarak ve footprint/costmap yeniden doğrulanarak.
- Kabul kriterleri:
  - [ ] Modül yokken temel navigasyon çalışıyor, zemin taraması (`SurveyArea`) disabled ve nedeni raporlanıyor.
  - [ ] Geçersiz kimlik/lock/health profil, hız veya footprint'i aktif etmiyor; aktif görev güvenli bekleme/iptal durumuna geçiyor.
  - [ ] Modül MCU'su veya LLM motor yetkisi almıyor; Fake/Gazebo parity testi kayıtlı.
- Son oturum: —

### T3 — Genişletilmiş görev komutları tel sözleşmesi

- Durum: TODO
- Takvim hedefi: Varsayılan R12 sonrası; Zeynep UI ihtiyacına göre ADR taslağı erkene alınabilir.
- Hedef: [TURAN Ground komut matrisi](../../docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md)ndeki pause/resume/cancel, set home, no-go (ve gerekirse speed zone/replan) komutlarını önkoşul ve eylem durumlarıyla sözleşmeye almak.
- Bağımlılık: R9 (Gateway), Zeynep'in backend/UI ihtiyacı ve onayı.
- Kapsam: ADR + MQTT registry/schema/example + Gateway + Fake Rover; mevcut mission state enum'u değişecekse breaking değişiklik kararı ayrıca verilir. Ağ üzerinden manuel teleop bu maddeye dahil değildir.
- Kabul kriterleri:
  - [ ] Yeni komutlar schema-valid, dedupe/retain kurallarına uyuyor; negatif vakalar reddediliyor.
  - [ ] Fake ve Gazebo provider aynı davranışı veriyor; UI/backend provider'a göre dallanmıyor.
- Son oturum: —

### T4 — GNSS heading/RTK ve georeference politikası (sim)

- Durum: TODO
- Takvim hedefi: Varsayılan R12 sonrası.
- Hedef: UM982 çift onboard anten heading'i ile ayrı düzeltme kaynaklı RTK konumunu ayrı kalite durumlarıyla modellemek; WGS84 komut/telemetri etkinleştirme kapısını tanımlamak.
- Bağımlılık: R6 (`map` frame ve TF sahipliği), H1'de UM982 datasheet revizyonlu aday kaydı, Ahmet'in ölçülmüş/parametrik anten baseline'ı.
- Kapsam: Sim heading/fix kalite ve kayıp senaryoları; `outdoor_gnss_global` modu için tek `map -> odom` yayıncısı kuralı; `gnss_front`/`gnss_rear` gibi ek frame'ler ancak ADR ile.
- Kabul kriterleri:
  - [ ] Heading kalitesi ve RTK FIX/FLOAT/kayıp durumu ayrı raporlanıyor; FIX kaybında belirsizlik artıyor.
  - [ ] `local_map` ve WGS84 hiçbir yerde sessizce karışmıyor; georeference kanıtı olmadan WGS84 kapalı kalıyor.
- Son oturum: —

### T5 — 3B harita parça aktarımı (MQTT dışı)

- Durum: TODO
- Takvim hedefi: Varsayılan R12 sonrası; R15 handoff'u ile biçim tartışması erken başlayabilir.
- Hedef: Rover'da üretilen sürümlü 3B haritayı zayıf ağda kontrol trafiğini bozmadan Ground'a parça parça aktarmak.
- Bağımlılık: R6 (`/mapping/points`), R9 (Gateway/API), R15 (renkli bulut), Zeynep (görüntüleyici ve backend).
- Kapsam: Biçim (PCD/PLY/octree vb.) ve API/artifact taşıma ADR'si; parça kimliği/sürüm/zaman/checksum, kayıp parça isteme ve kaldığı yerden devam; öncelik kontrol > video/görev durumu > metadata > 3B parça. Ham bulut MQTT'ye girmez.
- Kabul kriterleri:
  - [ ] Paket kaybı/kopma altında kontrol ve telemetri gecikmesi önceden tanımlı eşikte kalıyor (`EXP_GCS`).
  - [ ] Parça bütünlüğü ve devam ettirme testle doğrulanıyor; UI backlog ve son güncelleme zamanını gösterebiliyor.
- Son oturum: —

### H1 — Fiziksel pre-integration: as-is evidence ve eksik donanım seçimi

- Durum: IN_PROGRESS
- Takvim hedefi: W01 as-is envanter, W02-W05 Nisa/Ahmet arayüz ve tasarım devri, W06 teslim kontrolü; R hattından ayrı kanıt işi.
- Kapı/sınır: Oğuzhan partial physical platformu bildirdi. `reported_present_unverified` items için as-is photo/nameplate/measurement/bench evidence toplanabilir; major absent hardware and exact electrical parts still require explicit selection evidence. Physical autonomous motion blocked.
- Yapılacaklar: existing chassis/motor/driver/battery/Jetson/RC/ESP32 inventory; Nisa keyed control-contactor-fuse-E-stop-charge-interlock design; Ahmet/Sümeyye Sultan Çetinkaya external panel, LiDAR-camera, two-GNSS and communication mast parametric/as-is CAD; Oğuzhan BOM/URDF/Gazebo correlation.
- Mine-aware additions: exact detector model/head count/controller/protocol, effective swath/height, health/self-test, EMI review and mount envelope are mandatory.
- TURAN additions (2026-11-04): RoboSense Airy 96 ve Holybro UM982 için `config/hardware/bom.yaml` içinde `candidate` durumu ve [HARDWARE_SELECTION_AND_BOM.md](../../docs/03_hardware/HARDWARE_SELECTION_AND_BOM.md) H1 alanları (datasheet revizyonu, güç, arayüz, ROS 2 Humble/Jetson desteği, montaj); düşük seviye MCU rolü (ESP32 sınıfı mevcut stok mu, STM32 adayı mı) ve çıkarılabilir modül konnektör/CAN aday araştırması. Bunlar T1/T4'ün girdisidir; `selected` kararı değildir.
- Son oturum: 2026-10-25 — State and cross-team architecture documented; no component identity/electrical/CAD/bench acceptance performed.

### H2 — Fiziksel güç ve sürücü bench kabulü

- Durum: GATED
- Takvim hedefi: W11 (04-10 Oca), G09; tarih kapıyı otomatik açmaz.
- Kapı/sınır: Nisa'nın yazılı elektrik/power/şarj/E-stop kabulü, exact sürücü/encoder arayüzü ve `rover_vehicle` freshness/interlock kabulü olmadan nonzero ROS-controlled physical motion yok.
- Yapılacaklar: Enerjisiz inceleme ve ölçüm kanıtından sonra Jetson/ROS bench açılışı; gerçek motor sürücü/encoder adapter'ını datasheet/ölçümle eşleştir; kontrollü limitler ve fiziksel duruşu kaydet.
- Kabul kriterleri:
  - [ ] Nisa elektrik kabul tutanağı, exact parça kimlikleri ve güvenlik kapıları bağlı; başarısızsa blokaj açık.
  - [ ] ROS/driver/encoder bench logu, komut/scan kesintisi ve E-stop/duruş kanıtı var; otonom sürüş izni ayrı belirtilmiş.
- Son oturum: —

### H3 — Gelmiş sensörler, kalibrasyon ve fiziksel Gateway

- Durum: GATED
- Takvim hedefi: W12 (11-17 Oca), G10; yalnız fiilen gelmiş ve doğrulanmış parça için.
- Kapı/sınır: H2 kabulü, accepted BOM/CAD revision, sensör receipt/model/protocol ve güvenli bench koşulları. Eksik sensör Gazebo placeholder'ı olarak kalır.
- Yapılacaklar: LiDAR/GNSS/kamera/dedektörün canonical frame/topic/time/health adapter'ı; intrinsic/extrinsic ve timestamp kanıtı; Gateway önce bench sonra kontrollü alan.
- Kabul kriterleri:
  - [ ] Her bağlanan cihazın exact model/revision ve kalibrasyon/TF/timestamp kanıtı var; Fake/Gazebo/Physical outward parity testi kayıtlı.
  - [ ] Fiziksel Gateway özel ağda schema-valid; güvenlik ve bağlantı kopma davranışı ölçülmüş.
- Son oturum: —

### H4 — İnert saha, as-built ve fiziksel teslim

- Durum: GATED
- Takvim hedefi: W13-W14 (18-31 Oca), G11-G12; fiziksel kabul yoksa belgeli simülasyon yedeği.
- Kapı/sınır: H3 ve kontrollü/inert alan için gerekli insan güvenlik onayı. Gerçek şüpheli alan/operasyonel mayın temizliği iddiası yok.
- Yapılacaklar: Zararsız inert hedefle 3B tarama, suspected-hazard keep-out, route/status/rapor ve manuel müdahale; as-built CAD/parametre/ADR/EXP revizyon bağları.
- Kabul kriterleri:
  - [ ] `EXP_SLAM`, `EXP_NAV`, `EXP_SURVEY`, `EXP_GROUND` ve ilgili GCS/FUSION kanıtları gerçek/sim moduyla ayrılmış; yanlış negatiften `safe/cleared` çıkarımı yok.
  - [ ] Fiziksel kabul varsa güvenlik ve tam senaryo tekrarlandı; yoksa teslim paketi açık TBD/blocked listesiyle belgeli sim yedeğini içeriyor.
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
  - [x] Zeynep: backend + ayrı Fake Rover görevleri açıldı ve `develop`a girdi (PR #8 `2af755f`, PR #10 `c998a41`). Survey polygon/layers backend-UI dilimi henüz açılmadı.
  - [ ] İlker/Baran: İlker'in visual `dataset_v0.1` hattı kayıtlı (PR #4); Baran'ın `ground_anomaly_dataset_v0.1` iş bölümü onayı 2026-10-21'den beri bekliyor (R14 kritik yol).
  - [ ] Nisa: simulation-only electrical + detector EMI/interface requirements taskı açıldı; TURAN modül gücü/CAN/interlock girdisi istendi.
  - [ ] Ahmet/Sümeyye: generic `not-for-fabrication` single-head mount concept yapılıp yapılmayacağı atanmış; TURAN Airy mast/ön modül bağlantısı ve GNSS baseline parametrik görevi atanmış.
  - [ ] Zeynep: `completed` + `phase: partial` kısmi bitiş gösterimi için Oğuzhan teyidi verildi ve Ground kaydına yazıldı.
- Son oturum: 2026-11-04 — Git kanıtıyla Zeynep ve İlker maddeleri güncellendi; Baran, Nisa ve Ahmet/Sümeyye görev atamaları ile Zeynep'in kısmi bitiş teyidi açık.

### K3 — Takvim yönetimi sınırı

- Durum: DONE
- Yapılacaklar:
  - [x] Root `deadlines.pdf` işaretlenebilir haftalık koordinasyon takvimi; teknik sıra/bağımlılık/kabul bu MVP planında, resmî okul/ekip takvim güncellemeleri ayrı yönetilir.
- Son oturum: 2026-10-28 — Otonom W01-W14 ve G01-G12 hedefleri bu plandaki MVP/kapılarla eşlendi; PDF kutuları otomatik tamamlandı sayılmadı.

### K4 — İki haftalık entegrasyon ritmi

- Durum: TODO
- Yapılacaklar:
  - [ ] Ortak entegrasyon kabul kapsamı ve koordinatörü `_shared/ACTIVE_TASK.md`'de; hedef kapı `deadlines.pdf` G01-G12'den, gerçekleşme kanıtı shared log/deney kaydından.
- Son oturum: —

### K5 — Elektrik/elektronik sorumlusu

- Durum: DONE
- Yapılacaklar:
  - [x] Nisa Koyak atandı; `_unassigned/HANDOFF.md` kapatıldı ve `workspaces/electrical_electronics/` açıldı.
- Son oturum: 2026-10-25 — Rol hazır; partial platform reported-present/unverified, exact electrical/service components ve acceptance hâlâ TBD.
