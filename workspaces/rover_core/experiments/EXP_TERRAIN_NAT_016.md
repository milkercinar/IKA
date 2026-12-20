# EXP_TERRAIN_NAT_016: doğal arazi paketi (bundle-3) — tam koşu, gerileme yok + mekanizma ölçütleri

## Deney Başlığı

NAT_008–015 şunu gösterdi: doğal arazide hedef başarısı, araziye özgü ve tekrarlanan birkaç tuzakla sınırlı:
- `rocky` zirvesi yanındaki 0,151 m taş + arkada kaya;
- `gullies` koridor çıkışı;
- `hills` başlangıcı yakınında yan eğim;
- gövde altı açıklığının (0,10 m) altındaki taşlar.

Bu tuzaklar `develop`'ta da var: `develop`'un sonuçları 16–21/30. Hiçbir sürüm 23/30'a ulaşmadı. Paketler ise ölçülebilir mekanizma iyileşmeleri getirdi.

| Mekanizma | `develop` | Paket |
|---|---|---|
| Sütun hatası (ortanca) | 48–52 | 1,5–6,5 |
| Sessiz takılma | 1100–1800 s | yok |
| 0,15–0,20 / 0,20–0,25 m taş yakalama | %18 / %27–30 | %47–55 / %72–75 |
| Zirve | 4–6/6 | 6/6 (NAT_012–014'te her seferinde) |
| `mountain` | — | NAT_012–014'te 9/9 |
| Kilitlenme (kıpırdamadan düşen hedef) | 2–4 | NAT_014: 1 (kaçış + öncesinde temizlik + lattice) |

NAT_015 (yalnız hata düzeltmeleri, NavFn + eski zemin): `mountain` zirvesinde 0,18 m taşa oturma; kilitlenme 4. Bu, lattice ve düzlem zemininin de gerekli olduğunu gösteriyor.

NAT_014'ün paketi (bundle-3) bu yüzden en güçlü aday, ama eski parkurlardaki gerileme testi (B) hiç koşulmadı. Bu deney paketi yeni verilerle, gerçekçi bir çıtayla sınıyor:
- `develop`'tan geride kalmama;
- mekanizma iyileşmelerinin tekrarı;
- eski parkurların tamamı.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "en iyi çalışan sürümü çıkarmalıyız ... onay beklemeden devam et". Ek talimatlar: "tamam devam et durma", "tamam devam et, durma". Kaçış ADR'si 2026-12-10'da kabul edildi.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:** `feature/nav-natural-bundle-3`, commit `acef6d2` (NAT_014 ile aynı kod). Birim testleri 73/73. İçerik:
- düzlem zemini;
- sütun kaydırma;
- State Lattice (`rotation_penalty` 1,0, `cost_penalty` 2,0);
- harita çerçevesinde ilerleme denetçisi;
- EscapeBackUp ve öncesinde yerel harita temizliği;
- yalnız global maliyet haritasında geniş engel payı;
- dünya 3 gövdeye sığıyor.

2B tarama, eşikler, güvenlik zinciri ve contract değişmez.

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

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat016/run.sh` (A, W, B sırasıyla).

## Sonuç

**Aşama A geçti** (21:42–23:08). W ve B koşuyor.

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: doğal hedef | ≥ 18/30 | 22/30 (bu serinin en yükseği; `develop` 16–21) | geçti |
| A2: zirve | ≥ 5/6 | 5/6 | geçti |
| A3: 0,15–0,20 / 0,20–0,25 m taş yakalama | ≥ %36 / ≥ %55 | 110/237 = %46 / 67/90 = %74 | geçti |
| A4: 0,10–0,15 m taş yakalama | ≤ %25 | %17 (uzak sürülmüş hücrede engel 6, bilgi) | geçti |
| A5: yüksek sütun ortancası | ≤ 10 | 8 | geçti |
| A6: en uzun sessiz takılma | 120 s içinde iptal/kurtarma | 39 s | geçti |
| A7: kıpırdamadan düşen hedef | ≤ 3 | 1 | geçti |

**Koşu başına hedef:**
- `hills` 2, 3, 2: dönüşler başlangıç yakınındaki yan eğimde düştü.
- `mountain` 0, 3, 3.
  - Koşu 1: lattice zirveye 6 kez yol bulamadı; kaçışlar 6/6 tamamlandı.
- `gullies` 3, 3: bu seride ilk 6/6.
- `rocky` 1, 2: bilinen zirve sonrası tuzak.

**Aşama W** (bilgi): 3/18.
- `ridge` 0/6.
- `basin` 2/6: koşu 1'de araç krater kenarı zirvesine 0,43 m yaklaştı; arkası gerçek ölümcül hücre olduğu için kaçış 7 kez doğru biçimde reddetti.
- `benches` 1/6.

**Aşama B** (23:30–06:11):

| Test | Sonuç | Durum |
|---|---|---|
| `slopes` | 5/5 | geçti |
| `mountain` | 5/5 | geçti |
| `negative` | 2/5 | **düştü** |
| `rough` | 5/5 | geçti |
| `slippery` | 5/5 | geçti |
| `plain` | 5/5 | geçti |
| `mapping` | 5/5 | geçti |
| `survey_lidar` | 4/5 | geçti |
| `hazard_approach` | 4/5 | geçti, ama koşu 3'te güvenlik ihlali (aşağıda) |
| `ditch` | zarf kuralıyla 2/3 (x−137 = 6,70 / 7,86 / 7,26) | geçti |

- `negative`: 3 düşüşün hepsi `a_beyond_pit`. Araç, çukurla plato kayası arasındaki geçişte hedefe 2,6–3,4 m kala kaldı.
- `hazard_approach` 3: gövde izi 127 örnekte hendeğin içine girdi; base_link hendeğe 0,32 m yaklaştı (sahibin kuralı ≥ 0,81 m).
- `ditch`: çıkış kodu 0/3, zarf kuralıyla 2/3. Bu test `develop`'ta da çıkış koduyla hep başarısız; ölçüt zarf kuralı. İlk sürümdeki "düştü" ve "lattice hendeğe yol bulamadı" yorumu yanlıştı (düzeltme 2026-12-14 11:25).

**Karar: alınmadı** (2026-12-14 06:11). B `negative` 2/5 ile düştü. `ditch` zarf kuralıyla 2/3 geçti; 06:11'deki "`ditch` düştü" yanlış okumaydı.

**Mekanizma:**
- Lattice, dolgulu gövdeyi ölümcül hücrelerin bir hücre yakınına kadar getirebiliyor.
- NavFn ise merkezi iç yarıçap ve maliyet eğrisinin dışında tutuyor; sahibin tehlike mesafesi kuralları buna göre konmuştu.
- Lattice, ayrı bir tehlike koruma payı (ör. negatif engeller için keep-out ya da planlama dolgusu) olmadan alınamaz.

**Sapma:**
- Ön kayıt "B'den biri düşerse kalan B testleri bilgi için koşulmaya devam eder" diyordu.
- 06:11'de `test_sim_survey` 73. dakikasındayken B durduruldu. `survey`, `colorized_points`, `navigation`, `hazard`, `nav_escape`, `ramp_over` koşulmadı.
- Gerekçe: lattice güvenlik kuralı nedeniyle elendi. Develop adayı NAT_017 (hata düzeltmeleri + düzlem zemini, NavFn) sıradaydı.
