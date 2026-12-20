# EXP_TERRAIN_NAT_019: hata düzeltmeleri + düzlem zemini (hendek düzeltmeli) + gövde altı açıklığı 0,15 m

## Deney Başlığı

NAT_017 (hata düzeltmeleri + düzlem zemini, NavFn) A'yı geçti, ama B'de `ditch` 0/2 ile düştü: NavFn hendek şeridinin karşısına yol bulamadı.

Mekanizma: düzlem zemini, hendek tabanı tarafından aşağı çekiliyordu. Sentetik 0,8 m genişliğinde, 0,5 m derinliğinde bir hendekte kenar hücresi düzlemin 0,31 m üstünde kaldı; iki kenar da engel bandına girdi.

Düzeltme: düzlem, pencerenin (alt) ortancasının en fazla 0,10 m altına inebilir.
- Ortanca, bir taşın zeminini ve bir rampanın merkezini izler. Pencerenin yarısından azını kaplayan bir tabanı izlemez.
- Çevrimdışı NAT_005 haritalarında taş yakalama (%56 / %76) ve yanlış engel (27) birebir aynı kaldı.

Aday ayrıca sahibin 2026-12-14 kararını (gövde altı açıklığı 0,15 m) içerir. NAT_018 koşulmaz, çünkü o aday da `ditch`'te düşerdi.

**Ön adım:** tam deneyden önce aynı adayla `test_sim_terrain_ditch` ×3 koşulur (`diag019`).
- ≥ 2/3 geçerse tam deney otomatik başlar.
- Geçmezse bu deney koşulmaz ve sonucu buraya yazılır.
- Bu ön adım karar ölçütü değildir; B'de `ditch` yeniden koşulur.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip kararları: 2026-12-13 ~05:45 yetki; 2026-12-14 ~08:58 "açıklığı 15 cm yap, devam et".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:** `feature/nav-plane-ground-2`, commit `d86afae`. İçerik:
- NAT_018 adayı `29a7e5c`:
  - hata düzeltmeleri;
  - düzlem zemini;
  - gövde altı açıklığı 0,15 m (sahip kararı 2026-12-14).
- Hendek düzeltmesi: düzlem, pencere ortancasının en fazla 0,10 m altına inebilir (`plane_ground_below_m`).

Planlayıcı NavFn. Birim testleri 74/74. Çevrimdışı (NAT_005 haritaları) taş yakalama ve yanlış engel değişmedi.

**Ölçüm araçları:** `nat008/tools/live_eval.py`, `nat010/tools/columns.py`, `nat005/tools/a1_eval.py`, `nat005/tools/classify.py`. Kesik son dökümler atlanır.

**Aşama A (doğal arazi; NAT_006–015 ile aynı 10 koşu):**
- A1 (gerileme yok): doğal hedef `SUCCEEDED` **≥ 18/30** (`develop` NAT_003–006'nın ortancası).
- A2: `hills` + `mountain` zirve **≥ 5/6**.
- A3 (taş): 0,15–0,20 m taş yakalama **≥ %36**, 0,20–0,25 m **≥ %55**.
- A4 (yanlış engel): 0,10–0,15 m taş yakalama **≤ %25**. Taş/ağaçtan uzak sürülmüş hücrede engel: bilgi (gövde oturması o anda gövde altında engel üretiyor; NAT_014 `hills` 1).
- A5 (sütun): 5 m'den fazla yukarı sabitlenmiş sütun, koşu başına ortanca **≤ 10** (taban 48–52).
- A6 (sessiz takılma, NAT_005 A1 aynen): hiçbir koşuda ≥ 120 s, gerçek konumda < 0,3 m hareket ve hiç iptal/kurtarma görülmeyen dönem yok.
- A7 (kilitlenme): `status 6` ile biten ve hedef süresince ≤ 0,5 m sürülen hedef **≤ 3**.

**Aşama W (`natural_terrain_3`, ×2):** bilgi.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi (`develop`'ta 0/2).

**Karar:**
- A1–A7 ve B geçerse paket `develop`'a girer. Sonraki sim sürümünün (`sim-v0.6`) adayı olur; `main`/etiket için sahip onayı gerekir.
- A'dan biri düşerse W ve B koşulmaz ve paket girmez.
- B'den biri düşerse paket girmez. Kalan B testleri bilgi için koşulmaya devam eder.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat019/run.sh` (A, W, B sırasıyla).

## Sonuç

**Koşulmadı** (2026-12-14 11:25). Ön adımdaki `ditch` ×3, çıkış koduna göre 0/3 sayılıp tam deney başlatılmadı. Zarf kuralıyla 3/3'tü (x−137 = 7,90 / 7,30 / 7,38).

Daha önemlisi, deneyin gerekçesi yanlış okumaya dayanıyordu: NAT_017 `ditch`'i zarf kuralıyla 3/3 geçmişti, yani düzlem zemini hendeği kapatmıyordu. Hendek düzeltmesi (`d86afae`) gereksiz. Açıklık değişikliği EXP_TERRAIN_NAT_018'de, NAT_017 adayı üzerinde sınanıyor.
