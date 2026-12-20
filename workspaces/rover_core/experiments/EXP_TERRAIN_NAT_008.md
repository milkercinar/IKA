# EXP_TERRAIN_NAT_008: sağlam yerel düzlem zemini — 15–25 cm taşları 3B harita da görsün

## Deney Başlığı

Doğal arazide hedef düşüşlerinin en büyük payı RPP'nin "önünde engel var" duruşu. NAT_003–006 kayıtlarında mekanizma şu:

- 2B tarama dilimi (taban düzleminden 0,15 m yukarısı) 0,15–0,25 m taşları 1 m içinde engel olarak işaretliyor.
- 3B harita (traversability) aynı taşları çoğunlukla görmüyor. Bu yüzden global yol taşın üstünden geçiyor ve araç taşın önünde kalıyor.

**Neden görmüyor:**
- Engel bandı, eğim sınırlı zeminden (`ground_max_slope_deg` 40°) ölçülüyor. Bu zemin bir komşu hücreden 0,2 m'lik bir hücre boyunca 0,168 m yükselebiliyor.
- Bu yüzden taşın tamamen kapladığı hücre kendi zemini sayılıyor. Taş yalnız çevresindeki zeminle paylaştığı kenar hücrelerinde yakalanıyor.
- Ek olarak, bandın başlangıcına eğim payının tamamı (`span`) ekleniyor.

**Kanıt:**
- NAT_004/005 dökümlerinin yayınlanan katmanında yakalama: 0,15–0,20 m taşlarda %18, 0,20–0,25 m taşlarda %27–30.
- NAT_006'da (`z_bin` 0,05) yakalama yalnız %30 ve %44'e çıktı. Darboğaz yükseklik çözünürlüğü değil, zemin modeli.

**Aday:**
- Engel bandı, eğim sınırlı zemin ile sağlam bir yerel düzlemin alçak olanından ölçülür.
  - Düzlem 1,4 m'lik pencerede uydurulur.
  - Her geçişte düzlemin 0,05 m'den fazla üstündeki hücreler (taş tepeleri) uydurmadan çıkarılır; toplam 3 geçiş yapılır.
- Bant, eğim payının yarısından başlar.
- Rampa ve yamaçta düzlem yüzeyi izler; taşın altında zeminde kalır.

**Çevrimdışı ön tarama:**
- Araç: `~/ika_r18_runs/nat008/tools/plane_eval.py` ve `sum.sh`. Ham `lowest` ile yeniden sınıflandırma yapar.
- Ölçek: NAT_005'in 10 koşusu, NAT_004 ile çapraz kontrol.

| Yükseklik sınıfı | Taban (NAT_005) | Aday (NAT_005) | Aday (NAT_004) |
|---|---|---|---|
| 0,15–0,20 m | %22 | %56 | %52 |
| 0,20–0,25 m | %35 | %76 | %80 |
| 0,10–0,15 m | — | %19 | %24 |

- Taş ve ağaçtan uzak, sürülmüş hücrede yeni engel: 27 (NAT_004'te 48).
- `gullies`'de bu hücreler, NAT_006'da aracın "önünde engel var" diye durduğu noktalarla (yerel 4,3 / 4,9) çakışıyor. Yani 2B taramanın gördüğü, taş listesinde olmayan bir yüzey özelliği.
- Hesap süresi en fazla 0,22 s (300×300 ızgara).

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "hepsine daha iyi çalışacak şekilde karar ver ... onay beklemeden devam et".
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-plane-ground`, commit `232b5a8` (`develop` `2a7b9f7` üzerinde).
- Değişen dosyalar: yalnız `map_projection.py`, `terrain_hazards.py` (`plane_ground`), `map_projection.yaml` (`plane_ground_window_m` 1,4, `plane_ground_tolerance_m` 0,05, `obstacle_span_share` 0,5) ve birim testi (60/60).
- `/mapping/map`, eşikler (0,15 / 1,2 m), eğim maliyetleri, 2B tarama, güvenlik zinciri ve contract değişmez.

**Ölçüm:**
- Araç: `~/ika_r18_runs/nat008/tools/live_eval.py`.
- Koşunun yayınladığı traversability engel katmanı (döküm `obstacle`), son döküm.
- Taş hücresi: taşın yarıçapı + 0,1 m. Taş/ağaç yakını: yarıçap + 0,25 m.
- Taban (NAT_004 / NAT_005 aşama A, aynı araç):

| Ölçü | NAT_004 | NAT_005 |
|---|---|---|
| 0,15–0,20 m taş yakalama | 42/231 = %18 | 40/220 = %18 |
| 0,20–0,25 m taş yakalama | 28/93 = %30 | 22/81 = %27 |
| 0,10–0,15 m taş yakalama | %3 | %4 |
| Uzak sürülmüş hücrede engel | 0 | 0 |

- Doğal arazide hedef başarısı (NAT_003/004/005): 19/30, 21/30, 17/30.

**Aşama A (doğal arazi; NAT_006 ile aynı 10 koşu, harita dökümüyle):**
- A1 (amaç): 0,15–0,20 m taş yakalama **≥ %36** ve 0,20–0,25 m **≥ %55** (iki taban katı).
- A2 (gerileme yok): `hills` + `mountain` zirve **≥ 5/6**.
- A3 (yanlış engel sınırı):
  - 0,10–0,15 m taş yakalama **≤ %25**.
  - Taş ve ağaçtan uzak, sürülmüş hücrede engel toplamı **≤ 60**.
- A4 (amaç): doğal arazide hedef `SUCCEEDED` **≥ 23/30**.
- Bilgi:
  - `classify.py` düşüş türleri.
  - RPP "collision ahead" sayıları (NAT_006: koşu başına 0–199).
  - Harita döngü süresi.

**Aşama B (eski parkurlar, gerileme yok):** NAT_007 listesi.
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_nav_escape` ×2 ve `test_sim_ramp_over` ×2: **2/2**.

**Karar:**
- A1–A4 ve B geçerse aday `develop`'a girer.
- A'dan biri düşerse B durdurulur ve aday girmez.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Sıra:**
- NAT_006 bittikten hemen sonra, NAT_007'den önce koşulur. Bu deney en büyük düşüş türünü doğrudan hedefliyor.
- NAT_008 alınırsa NAT_007 adayı, veri toplanmadan yeni `develop`'a yeniden kurulur.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat008/run.sh`.

## Sonuç

**Karar: tek başına alınmadı** (2026-12-13 12:00). A4 düştü. B aşaması kurala göre ilk B testinin (`slopes`) başında durduruldu; B verisi yok. Düzlem zemininin mekanizma ölçütleri geçti ve EXP_TERRAIN_NAT_010 paketinde kalıyor (oradaki veri öncesi koşul: A3 düşseydi çıkarılacaktı).

**Aşama A** (11:03–11:59; 10 koşu):

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: 0,15–0,20 m taş yakalama | ≥ %36 | 85/217 = %39 | geçti |
| A1: 0,20–0,25 m taş yakalama | ≥ %55 | 54/79 = %68 | geçti |
| A2: zirve | ≥ 5/6 | 5/6 | geçti |
| A3: 0,10–0,15 m taş yakalama | ≤ %25 | 39/224 = %17 | geçti |
| A3: uzak sürülmüş hücrede engel | ≤ 60 | 1 | geçti |
| A4: doğal hedef `SUCCEEDED` | ≥ 23/30 | 18/30 | **düştü** |

- Yakalama tabanın iki katından fazla (taban %18 / %27–30).
- Harita döngüsü değişmedi (1,04 s; taban 1,03 s).

**Düşüşlerin nedenleri** (12 hedef; `classify.py`: `collision` 7, `glim_jump` 3, `gate` 2). Çoğu adaydan bağımsız:
- `hills` 1 ve 3 dönüşü (`gate`): araç, görülmemiş zemin yamasının önünde map gate'te kaldı.
  - Yama hücreleri sütunları 12 m yukarıya sabitlenmiş hücreler.
  - Aynı yama NAT_003'ten beri hemen her `hills` koşusunda var. Kaynağı dünyada sabit; o noktada dünya dosyasında nesne yok.
  - Eski rotalar yamanın yanından geçmiyordu; düzlem zemini rotayı değiştirince araç yamaya denk geldi.
  - Düzeltmesi sütun kaydırma (NAT_010 paketinde).
- `gullies` 1 (üç hedef): GLIM, 6,9 m sonra 3,3 m sıçradı. GNSS henüz hizalı değildi (10 m'lik açıklık gerekiyor).
- `rocky` 1 dönüşü: GLIM ~2,4 m kaydı. GNSS yalnız 1,8 m'ye düzeltebildi. Nav2 başarılı dedi, test 0,6 m sınırından düştü.
- `mountain` 1 dönüşü: önde yalnız "çok dik" hücreler vardı (30°'ye kadar). Taş ya da yeni engel değildi.
- `mountain` 2 zirvesi ve `rocky` 2 (zirve sonrası): araç taşa yaklaştıktan sonra sıkıştı.
  - `mountain` 2: 0,17 m taş önde, bir 0,12 m taş yanlış engel. NavFn gövdeyi bilmediği için iki işaret arasına girdi.
  - `rocky` 2: burnun altında tam 0,151 m'lik bir taş. Harita sınırda saymadı, 2B tarama saydı. Arkasında bir kaya geri çekilmeyi kesti.
  - Ders: harita, taramanın gördüğünü kapsamalı. Harita eşiği taramanın biraz altında olmalı (sonraki aday).
- `gullies` 2: 2/3. NAT_006'da her iki `gullies` koşusu 0/3'tü.
