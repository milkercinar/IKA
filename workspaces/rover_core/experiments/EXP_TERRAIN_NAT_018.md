# EXP_TERRAIN_NAT_018: gövde altı açıklığı 0,15 m (sahip kararı) — NAT_017 adayı üzerinde

## Deney Başlığı

**Sahip kararı** (2026-12-14 ~08:58): "tamam, açıklığı 15 cm yap, devam et". Simdeki gövde altı açıklığı 0,10 → 0,15 m. Gerçek değer CAD/as-built gelince yazılır.

**Neden:** harita 0,10–0,15 m taşları geçilebilir (pürüz) sayıyordu, ama 0,10 m açıklıkla bu taşlar gövdeye değip aracı oturttu. `hills`'teki 0,111 m'lik taş NAT_010, 013, 014 ve 016'da aynı noktada aracı tuttu. Açıklık artık engel eşiğine eşit.

Fizik değiştiği için eski parkurlar (basamaklar, hendek, rampalar, çukur) yeniden sınanmalı.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:** `feature/nav-fixset-plane-clear`, commit `29a7e5c`. Bu, NAT_017 adayı `3698103` + gövde altı açıklığı 0,15 m (`feature/sim-clearance-15cm` `3cc0cd6`).
- Yalnız `config/simulation/sandbox_dimensions.yaml` değişiyor: şasi `ground_clearance_m` 0,10 → 0,15, `height_m` 0,386 → 0,336. Gövde üstü (ölçülen 0,486 m) ve sensör yerleri aynı.
- `rover_description` testleri 17/17, doğrulayıcılar 6/6.
- NAT_017 B geçmezse bu deney koşulmaz; açıklık o zaman `develop`'a ayrı bir ön kayıtla sınanır.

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

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat018/run.sh` (A, W, B sırasıyla).

**Sıra:** NAT_017 (A, W, B) bittikten sonra, yalnız NAT_017 alınırsa (`nat018/chain.sh`).

## Sonuç

**Karar: alınmadı** (2026-12-14 12:13). A1 ve A7 düştü. Kural gereği W ve B koşulmadı (W'nin ilk testi başlamışken durduruldu).

**Aşama A** (11:25–12:13):

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: doğal hedef | ≥ 18/30 | 17/30 | düştü |
| A2: zirve | ≥ 5/6 | 5/6 | geçti |
| A3: 0,15–0,20 / 0,20–0,25 m taş yakalama | ≥ %36 / ≥ %55 | %47 / %72 | geçti |
| A4: 0,10–0,15 m taş yakalama | ≤ %25 | %13 | geçti |
| A5: yüksek sütun ortancası | ≤ 10 | 2,5 | geçti |
| A6: en uzun sessiz takılma | 120 s içinde iptal/kurtarma | 15 s | geçti |
| A7: kıpırdamadan düşen hedef | ≤ 3 | 5 | düştü |

**Koşu başına hedef** (NAT_017 ile karşılaştırma):

| Arazi | NAT_018 | NAT_017 |
|---|---|---|
| `hills` | 2, 3, 3 = 8/9 | 6/9 |
| `mountain` | 0, 3, 2 | 9/9 |
| `gullies` | 0, 0 | 0/6 |
| `rocky` | 3, 1 | 6/6 |

Düşüş türleri: `collision` 11, `tilt_stop` 1, `planner` 1.

**Açıklığın etkisi bu veriyle belirsiz:**
- `hills` iyileşti. 0,111 m taşa gövde oturması artık yok; açıklığın hedeflediği sorun bu.
- `mountain` 1'de başlangıcın kuzeyindeki dik yamaç tuzağı (19° yan, 19° ön eğim; kaçış arkadaki gerçek ölümcül hücre yüzünden reddedildi) 0/3 verdi. Bu tuzak NAT_006 ve NAT_015'te de görülmüştü.
- `rocky` 2'de zirve sonrası tuzak yeniden oluştu.
- Benzer kodla doğal hedef sonuçları 17–22 arasında oynuyor (NAT_016: 22, NAT_017: 21). Tek bir 10 koşuluk deney açıklığın etkisini ayırt edemiyor.

**Sonraki:** EXP_TERRAIN_NAT_020. Açıklık sahibin tasarım kararı; deney, bunun eski parkurlarda (fiziği değiştiren basamak, hendek, rampa, çukur) bir şeyi bozmadığını sınar ve doğal arazide `develop` tabanının altına düşmediğini doğrular.

**Not (veri öncesi, 2026-12-14 11:25):** 10:30'da yazılan "koşulmadı" notu geri alındı. O not, `ditch`'in çıkış koduyla yanlış okunmasına dayanıyordu. NAT_017 alındı (`develop` `887f97f`) ve bu deney ön kaydı değiştirilmeden koşulur (aday `29a7e5c`).
