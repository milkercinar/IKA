# EXP_TERRAIN_NAT_011: doğal arazi paketi + harita çerçevesinde ilerleme denetçisi

## Deney Başlığı

EXP_TERRAIN_NAT_010 paketiyle (düzlem zemini, sütun düzeltmesi, State Lattice) aynı. Tek fark, NAT_005'in adayı da eklendi: harita çerçevesinde ilerleme denetçisi.

**Neden:** NAT_010'un ilk koşusunda araç 0,111 m'lik bir taşa gövdesiyle oturdu.
- Paletler 0,4 m/s döndü, gerçek konum kıpırdamadı.
- Odom'daki ilerleme denetçisi bunu ilerleme saydı. 20+ dakika ne iptal ne kurtarma oldu.
- NAT_005 bu sessiz takılmayı kaldırmıştı (A1 geçti, en uzun 44 s). O deneyin A2 düşüşü ise adaydan bağımsızdı.

**Paket** (`feature/nav-natural-bundle`):

| Parça | Ne düzeltiyor | Kaynak |
|---|---|---|
| Sağlam yerel düzlem zemini | 0,15–0,25 m taşları 3B harita da görür | NAT_008: yakalama %39 / %68, zirve 5/6, yanlış engel 1 |
| Sütun düzeltmesi | Yüksek ilk dönüşe sabitlenen sütun aşağı kayar; kalıcı "görülmemiş" yamalar kalkar | NAT_008 `hills` 1 ve 3 dönüşü |
| State Lattice | Gövdeyi ve yönü bilen planlama, yerinde dönüş | `ridge` 0/3; NAT_008 `mountain` 2 ve `rocky` 2 sıkışmaları |
| Harita çerçevesinde ilerleme denetçisi | Palet kayması ilerleme sayılmaz, kurtarma çalışır | NAT_005 A1; NAT_010 `hills` 1 |

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "en iyi çalışan sürümü çıkarmalıyız ... onay beklemeden devam et". Ek talimat: "tamam devam et durma".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-natural-bundle`, commit `300c990`. Bu, NAT_010 paketi `7bc0e6c` + `feature/nav-map-progress-2` `dc85470`; `develop` `7f678b1` üzerinde.
- Birim testleri 66/66 (`terrain_hazards`, ilerleme denetçisi).
- 2B tarama dilimi, eşikler, güvenlik zinciri (map gate, tilt guard), davranış ağaçları (6 tekrar) ve contract değişmez.

**Ölçüm araçları:**
- `nat008/tools/live_eval.py`: yayınlanan engel katmanı.
- `nat010/tools/columns.py`: sütunlar.
- `nat005/tools/a1_eval.py`: sessiz takılma.
- `nat005/tools/classify.py`: düşüş türleri.

**Aşama A (doğal arazi; NAT_006/008 ile aynı 10 koşu, harita dökümüyle):**
- A1: doğal hedef `SUCCEEDED` **≥ 23/30** (taban 16–21/30; NAT_008 18/30).
- A2: `hills` + `mountain` zirve **≥ 5/6**.
- A3 (taş): 0,15–0,20 m taş yakalama **≥ %36**, 0,20–0,25 m **≥ %55**.
- A4 (yanlış engel):
  - 0,10–0,15 m taş yakalama **≤ %25**.
  - Taş ve ağaçtan uzak, sürülmüş hücrede engel toplamı **≤ 60**.
- A5 (sütun): 5 m'den fazla yukarı sabitlenmiş sütun, koşu başına ortanca **≤ 5** (taban 48–49).
- A6 (sessiz takılma, NAT_005 A1 aynen): hiçbir koşuda ≥ 120 s, gerçek konumda < 0,3 m hareket ve hiç iptal/kurtarma görülmeyen dönem yok.

**Aşama W (`natural_terrain_3`, ×2):** `ridge`, `basin`, `benches`.
- W1: `ridge` hedef **≥ 3/6** (taban 0/3).
- Bilgi: `basin`, `benches`.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_nav_escape` ×2 ve `test_sim_ramp_over` ×2: **2/2**.

**Karar:**
- Hepsi geçerse paket `develop`'a girer. Sonraki sim sürümünün adayı olur; `main`/etiket için sahip onayı gerekir.
- A ya da W'den biri düşerse sonraki aşamalar durdurulur ve paket girmez. Düşen parça mekanizma ölçütlerinden belirlenir.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat011/run.sh` (A, W, B sırasıyla).

## Sonuç

**Karar: 4 koşudan sonra durduruldu (2026-12-13 13:00), alınmadı.** A1'e ulaşılamaz hale geldi: 6/12; kalan 18 hedeften 17'si gerekirdi. Aynı tuzak iki koşuyu baştan kaybettirdi.

**Kısmi aşama A** (12:35–13:00):

| Koşu | Hedef | Not |
|---|---|---|
| `hills` 1 | 3/3 | NAT_008'de iki kez takıldığı yamadan geçti (sütun düzeltmesi) |
| `mountain` 1 | 3/3 | |
| `gullies` 1 | 0/3 | tuzak, aşağıda |
| `rocky` 1 | 0/3 | tuzak, aşağıda |

**Mekanizma ölçütleri** (4 koşu; karar için değil, bilgi):

| Ölçüt | Eşik | 4 koşuda |
|---|---|---|
| A3: 0,15–0,20 / 0,20–0,25 m taş yakalama | ≥ %36 / ≥ %55 | %49 / %62 |
| A4: 0,10–0,15 m taş yakalama | ≤ %25 | %15 |
| A5: yüksek sütun ortancası | ≤ 5 (taban 48–49) | 3,5; 63–420 sütun aşağı kaydırıldı |
| A6: en uzun sessiz takılma | 120 s içinde iptal/kurtarma | 5 s |

**Tuzak** (`gullies` 1 ve `rocky` 1):
- Araç bir engelin dibine sokuldu:
  - `rocky` 1: 0,47 m kayanın yan yüzü merkezden 0,57 m'de; gövde kenarıyla arası ~0,18 m.
  - `gullies` 1: dik (28°) duvarın dibi.
- Gerçek araziyle hesap: tarama diliminde yalnız gerçek engel var. Eğimden gelen hayalet nokta yok; gövde içinde dilim noktası 0.
- 2B tarama yan yüzü 1 m içinde engel işaretledi. Bundan sonra:
  - RPP "collision ahead" verdi.
  - BackUp iptal edildi.
  - Lattice "Starting point in lethal space" verdi (19–21 kez).
  - Yaklaşma planlayıcısı (NavFn) yol verdi, ama RPP yine çarpışma gördü.
- 6 kurtarma turu bitti ve kalan hedefler 22'şer saniyede düştü.
- NAT_008 `rocky` 2 de (NavFn ile) aynı yerin 2 m yakınında, aynı biçimde takılmıştı.

**Sonraki adım:**
- Tuzağın oluşumunu kayıtla görmek: canlı oturum, plan ve maliyet haritası kaydı.
- Sonra düzeltme: global maliyet haritasında engel payının yayılımı, yani yolların engelden uzak geçmesi.
