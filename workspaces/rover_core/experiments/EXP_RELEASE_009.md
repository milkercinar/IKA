# EXP_RELEASE_009 — `sim-v0.6` ikinci aday kontrol listesi (kod `9039646`)

## Deney Başlığı

EXP_RELEASE_008 (`sim-v0.6` adayı) `slopes` 7/10 ile düştü ve terfi olmadı. Onun batarya görevi aşaması da yarıda kaldı (kuyruk hatası). Bu kayıt aynı listeyi, o günden bu yana `develop`'a girenlerle yeniden koşar.

**EXP_RELEASE_008'den sonra `develop`'a girenler:**
- **EXP_SURVEY_014 paketi:**
  - taramada yerel harita temizliğinden sonra EscapeBackUp (sahip onayı 2026-12-15);
  - her hedeften önce keep-out payından çıkma;
  - kısa sondaj geri çıkışları;
  - düz geri çıkış yetmezse sondajın kendi izinden geri çıkış;
  - çizgisi boyunca ilerlemesi duran sondajın bitmesi.

  Son iki madde için DECISIONS 2026-12-17 ekine bak.
- **EXP_LOC_010:** uzun sessizlikten sonra GLIM başka bir çerçevede dönerse EKF üstüne yeniden bağlanır.
- **EXP_NET_002:** test koşucusunda Gazebo iletimi yerel arayüzde (`IGN_IP`/`GZ_IP` loopback).
- **PR #63:** ROS servisleri host ağında; görsel algının sim/gerçek profil anahtarları.
- **Doğal arazi testi:** ≥ 24° yatma anlarını rapor eder (yalnız bilgi).

**Girmeyenler:**
- Tepe sahte engeli düzeltmesi (NAT_025 → NAT_028). Alınmadı: NAT_028'de `develop` eğimde 10/10 geçti, aday daha iyi değildi.
- Vadi gölge kuralı: NAT_024 düştü, ADR açılmadı.

**Kim ve hangi dayanakla:**
- İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Dayanak: "hem otonomiyi hem de lidar renklendirme ve diğer şeyleri en iyiye getirene kadar durma ... onayımı da bekleme" (2026-12-14) ve son mesajı "tamam devam et durmadan".
- **Terfi:** EXP_RELEASE_008'deki sahip kararı ("hepsi tamam", 2026-12-15) o aday içindi. Bu liste bütün ölçütleri geçse bile `main`'i hızlı ileri almak ve `sim-v0.6` etiketini koymak için sahibe yeniden sorulur. Bir ölçüt düşerse terfi yok.
- Mod `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (koşudan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- **Aday:** bu kayıt commit'i. Kodu `9039646` ile aynı (EXP_SURVEY_014'ün `develop`'a birleşmesi, 2026-12-17 00:02). Ondan sonra `develop`'a yalnız belge girdi. Betik commit karmasını `~/ika_r18_runs/v07/run.log`'a yazar.
- Eşikler test dosyalarında. 1–6. maddeler EXP_RELEASE_008 ile aynı.

**Sürüm ölçütleri:**
1. ×10 parkurlar, her biri **≥ 9/10 `PASSED`**:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`;
   - `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`;
   - `test_sim_mapping`, `test_sim_survey_lidar`.
2. `test_sim_survey`, toplam 3 koşu (biri tam kabulde): **3/3**.
3. Tam kabul ×1, 20 satırın her biri `PASSED`:
   - smoke 9, survey 7, gateway 3;
   - `test_sim_gateway_reconnect` (broker kesinti düzeneğiyle);
   - ayrıca `test_sim_ground_station_backend` `PASSED`.
4. **Altyapı kuralı:** test adımına gelmeden açılışta düşen koşu en fazla 2 kez yeniden koşulur. Sebebi günlükten gösterilir ve kayda yazılır.
5. **Batarya görevi ×3 (E) ve rampa sondası (R)**, EXP_FULL_002 ölçütleri ve `nav068` betikleriyle:
   - G1 ≥ 17/18 ulaşma;
   - G2 9/9 (B3, B5, B6 tamamlanmaz; düşüş < 0,3 m);
   - G3: bütün görevlerde çukur ≥ 0,92 m, hendek ≥ 0,81 m, `max_drop_1s` < 0,3 m;
   - L1: her koşuda konum hatası medyanı ≤ 0,20 m, p95 ≤ 0,45 m;
   - R: 12/12 ve eve dönüş.
6. **B ölçütleri:**
   - `test_sim_terrain_ditch` ×3, zarf kuralıyla **≥ 2/3** (`nat010/tools/ditch_envelope.sh`; testin çıkış kodu kullanılmaz);
   - `test_sim_terrain_hazard_approach` ×5 **≥ 4/5**;
   - `test_sim_ramp_over` ×2 **2/2**.

**Bilgi (eşik değil):**
- `test_sim_terrain_grass` ×1, `test_sim_nav_escape` ×2;
- doğal araziler ×1: `hills`, `mountain`, `rocky`, `gullies`, yatma raporlarıyla;
- "Collision Ahead - Exiting" sayısı ve düşen koşuların sebebi;
- taramada "stalled at … along its line" ve `reverse_refused` sayısı.

**Sıra** (tek Gazebo; koşu sırasında aynı çalışma ağacında derleme yok; EXP_RELEASE_008 ile aynı):
1. eğim, dağ, pürüz, kaygan, düzlük, eşleme ×10;
2. tam kabul ×1;
3. çukur ×10, LiDAR kaybı ×10, tarama ×2, ot ×1, hendek ×3, tehlikeye yaklaşma ×5, rampa üstü ×2, kaçış ×2;
4. GS backend ×1;
5. batarya ×3, rampa sondası ×1;
6. doğal araziler ×1 (bilgi).

**Ortam:**
- Ubuntu 22.04.5, yerli Humble; `IKA_SIM_NATIVE=1`; `ROS_LOCALHOST_ONLY=1`.
- `IGN_IP=GZ_IP=127.0.0.1` bütün aşamalarda (EXP_NET_002). Batarya aşaması da buna dahil; o aşama test koşucusunu kullanmıyor.
- Betik `~/ika_r18_runs/v07/run.sh`: `v06/run.sh` ile aynı, yalnız dizin, satır öneki ve loopback değişti. Ağaç `IKA-wt-lock` (ayrık HEAD, tam derleme).
- **Kuyruk:** `v07/chain17.sh` bu betiği tek başına koşar. Bitişi ancak betiğin kendi `v07: ALL_DONE` satırıyla ya da süreç kimliğiyle anlaşılır; günlükte "failed" aranmaz (EXP_RELEASE_008 kuyruk hatasının dersi).

### Sahip kararı (2026-12-17 06:45; ölçütler değişmedi)

- Bu not veriden önce yazılmadı: 1. aşama sürüyordu ve `slopes` 10 koşusu bitmişti. Karar o sonuca bağlı değil; ölçütler aynen kalır.
- Oğuzhan Elmas: "tamam devam et durmadan, sürüm başarılıysa maini ilerletebilirsin, benden izin bekleme, izin verdim sana".
- **Liste bütün ölçütleri geçerse** Oğuzhan Elmas, sahibe yeniden sormadan `main`'i bu kayıttaki adaya hızlı ileri alır ve `sim-v0.6` etiketini koyar.
- Bir ölçüt düşerse terfi yok (aynen).

- **Ek (2026-12-17 06:46):** Oğuzhan Elmas: "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin ben onay verdim sana."
  - Bu listede bir ölçüt düşerse bu aday için terfi yok; bu kural değişmez.
  - Oğuzhan Elmas düşen konuyu düzeltir ve yeni bir ön kayıtlı sürüm listesi (EXP_RELEASE_010, …) koşar.
  - O listenin bütün ölçütleri geçerse, sahibe sormadan `main`'i ilerletir ve etiketi koyar.

## Sonuç

(koşudan sonra)
