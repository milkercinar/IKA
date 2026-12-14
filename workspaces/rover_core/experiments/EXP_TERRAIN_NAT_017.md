# EXP_TERRAIN_NAT_017: hata düzeltmeleri + düzlem zemini, NavFn ile (lattice yok)

## Deney Başlığı

NAT_016 (bundle-3, State Lattice dahil) doğal arazide geçti:
- Hedef 22/30, zirve 5/6.
- Bütün mekanizma ölçütleri geçti.

B'de iki gerileme çıktı:
- `negative` 2/5: `a_beyond_pit` hedefi, çukurla plato kayası arasındaki geçişte 3 kez takıldı.
- `hazard_approach` 3: gövde izi 127 örnekte hendeğin içine girdi; base_link hendeğe 0,32 m yaklaştı. Sahibin kuralı ≥ 0,81 m.

Mekanizma: lattice, dolgulu gövdeyi ölümcül hücrelerin bir hücre yakınına kadar getirebiliyor. NavFn ise merkezi engel payının (iç yarıçap ve maliyet eğrisi) dışında tutuyor; sahibin tehlike mesafesi kuralları buna göre konmuştu. Lattice, ayrı bir koruma payı olmadan alınamaz.

NAT_015 (hata düzeltmeleri, NavFn, eski zemin) A7'de 4 ile düştü. `mountain` zirvesindeki 0,183 m taşa gövdeyle oturdu; bu taşı yalnız düzlem zemini görüyor (NAT_012–014: `mountain` 9/9).

Bu deney hata düzeltmelerine düzlem zeminini ekler ve NavFn'de kalır.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "en iyi çalışan sürümü çıkarmalıyız ... onay beklemeden devam et". Ek talimatlar: "tamam devam et durma", "tamam devam et, durma". Kaçış ADR'si 2026-12-10'da kabul edildi.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:** `feature/nav-fixset-plane`, commit `3698103`. Bu, NAT_015 hata düzeltmeleri seti `be07c63` + düzlem zemini `232b5a8`; `develop` `cf49694` üzerinde. Birim testleri 73/73. İçerik:
- sütun kaydırma;
- harita çerçevesinde ilerleme denetçisi;
- EscapeBackUp ve öncesinde yerel harita temizliği;
- düzlem zemini.

Planlayıcı NavFn (lattice yok); maliyet haritaları, eşikler, 2B tarama, güvenlik zinciri ve contract değişmez.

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

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat017/run.sh` (A, W, B sırasıyla).

**Sıra:** NAT_016 B bittikten sonra otomatik (`nat017/chain.sh`).

## Sonuç

**Aşama A geçti** (06:11–07:08). W ve B koşuyor.

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: doğal hedef | ≥ 18/30 | 21/30 | geçti |
| A2: zirve | ≥ 5/6 | 5/6 | geçti |
| A3: 0,15–0,20 / 0,20–0,25 m taş yakalama | ≥ %36 / ≥ %55 | 99/233 = %42 / 68/90 = %76 | geçti |
| A4: 0,10–0,15 m taş yakalama | ≤ %25 | %17 (uzak sürülmüş hücrede engel 5, bilgi) | geçti |
| A5: yüksek sütun ortancası | ≤ 10 | 3 | geçti |
| A6: en uzun sessiz takılma | 120 s içinde iptal/kurtarma | 20 s | geçti |
| A7: kıpırdamadan düşen hedef | ≤ 3 | 3 | geçti |

**Koşu başına hedef:**
- `hills` 1, 3, 2. Koşu 1'de zirve yolunda, başlangıçtan 5,8 m sonra bilinen yan eğim noktasında (-20,4 / 4,9) takıldı.
- `mountain` 3, 3, 3.
- `gullies` 0, 0: başlangıcın kuzeydoğusundaki dar nokta (432 / 5).
- `rocky` 3, 3: zirve sonrası tuzak hiç oluşmadı. Testin kendisi iki koşuda dönüşteki GLIM kayması (1,4 / 2,4 m) yüzünden düştü.

**Aşama W** (bilgi): `ridge` 0/6, `basin` 3/6, `benches` 0/6.

**Aşama B** (07:28–11:14):

| Test | Sonuç | Durum |
|---|---|---|
| `slopes` | 5/5 | geçti |
| `mountain` | 5/5 | geçti |
| `negative` | 5/5 (NAT_016'da 2/5) | geçti |
| `rough` | 5/5 | geçti |
| `slippery` | 5/5 | geçti |
| `plain` | 5/5 | geçti |
| `mapping` | 5/5 | geçti |
| `survey_lidar` | 5/5 | geçti |
| `hazard_approach` | 4/5 | geçti; koşu 5 aşağıda |
| `ditch` | zarf kuralıyla 3/3 (x−137 = 7,79 / 7,39 / 7,34; \|y−44\| ≤ 0,03) | geçti |
| `test_sim_survey` | geçti (25 dk) | geçti |
| `test_sim_colorized_points` | geçti | geçti |
| `test_sim_navigation` | geçti | geçti |
| `test_sim_hazard` | geçti | geçti |
| `test_sim_ramp_over` | 2/2 | geçti |
| `test_sim_nav_escape` | 1/2 (bilgi; `develop`'ta 0/2) | — |

- `hazard_approach` 5: `p_pit_centre_from_east` hedefinde base_link çukura 0,83 m yaklaştı (kural ≥ 0,92 m). Gövde izi çukura girmedi (0 örnek).
**Karar: alındı** (2026-12-14 11:25, `develop` `887f97f`). A ve B'nin bütün ölçütleri geçti.

**Düzeltme (11:25):** 11:14'te `ditch` testin çıkış koduna göre 0/3 sayılıp "alınmadı" yazılmıştı (`358d7c5`).
- Bu yanlıştı: ön kayıttaki ölçüt "zarf kuralıyla ≥ 2/3".
- Kural (EXP_LOC_003): hedef bitişi 7,2 ≤ x−137 ≤ 8,1 ve |y−44| ≤ 0,45.
- `develop` de bu testi çıkış koduyla hep "başarısız" bitiriyor; araç hendeğin önünde, şeritten sapmadan duruyor. NAT_003'te 0/3 çıkış, zarf kuralıyla 3/3.
- Bu yanlış okuma yüzünden "hendek düzeltmesi" (`d86afae`) yanlış bir teşhise dayanıyordu. Zararsız ama gereksiz; alınmadı.
