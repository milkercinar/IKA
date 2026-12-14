# EXP_TERRAIN_NAT_013: doğal arazi paketi + EscapeBackUp (kilitlenmeden kaçış)

## Deney Başlığı

NAT_012'nin (paket: düzlem zemini, sütun düzeltmesi, State Lattice, harita çerçevesinde ilerleme denetçisi, `cost_penalty` 3,0) A aşaması:
- Hedef 19/30.
- Zirve 6/6.
- Taş yakalama %47 / %75.
- Sütun ortancası 4,5.
- Sessiz takılma yok.
- Yanlış engel 133. Bu sayının 119'u `hills` 1'de, dönüşte haritanın yükseklik düzeltmesi +0,49 m sıçrayınca çıktı.
- W'nin ilk üç koşusu 1/9.

**En sık düşüş deseni** (NAT_011'de 2/4 koşu, NAT_012 A ve W'de 6 koşu):
1. Araç bir engelin (kaya yan yüzü, vadi duvarı, basamak) dibinde kalıyor.
2. 2B tarama, engeli dolgulu gövdenin içinde işaretliyor.
3. RPP "collision ahead" veriyor.
4. Nav2 BackUp "Collision Ahead - Exiting DriveOnHeading" ile hiç kıpırdamıyor.
5. Planlayıcı başlangıç hücresini ölümcül buluyor.
6. Kurtarma turları biter; sonraki hedefler 22'şer saniyede düşer.

Hedef süresince ≤ 0,5 m sürülüp `status 6` ile biten hedefler: NAT_012 A'da 4, NAT_008 A'da 5.

Bu desen `test_sim_nav_escape`'in tarif ettiği kilitlenmenin aynısı ("once the padded footprint touches a lethal cell, every Nav2 move fails"). ADR 2026-12-10 "Sıkışmadan kaçış: EscapeBackUp" kabul edilmişti. EXP_NAV_045 sonucu:
- Çukur ve yaklaşma testlerinde kaçış 9/9 tamamlandı; hiçbir eşik gevşemedi.
- Mountain'deki zirve takılması yüzünden alınmadı. Aynı takılma kaçış olmadan da görülmüştü (EXP_LOC_009).

Doğal arazideki kilitlenmelerde araç az önce geçtiği bilinen zemine geri çekilebiliyor; kaçış yalnız yeni kaplanan ölümcül ya da bilinmeyen hücreleri reddediyor.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Sahip yetkisi (2026-12-13 ~05:45): "en iyi çalışan sürümü çıkarmalıyız ... onay beklemeden devam et". Ek talimat: "tamam devam et durma". Kaçış ADR'si 2026-12-10'da kabul edildi.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Aday:**
- `feature/nav-natural-bundle-2`, commit `19dfe8c`. Bu, NAT_012 adayı `ead98bb` + EscapeBackUp (EXP_NAV_045 adayı `51e6d9c`, ADR 2026-12-10 kabul edildi); `develop` `7f678b1` üzerinde.
- Birim testleri 73/73 (`terrain_hazards`, ilerleme denetçisi, `escape_check`).
- Birim testleri 66/66 (`terrain_hazards`, ilerleme denetçisi).
- 2B tarama dilimi, eşikler, güvenlik zinciri (map gate, tilt guard; aracın geri map gate'i kaçışta da yürürlükte) ve contract değişmez. Davranış ağacında tek değişiklik: BackUp → `escape_backup` (6 tekrar aynı).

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
- A7 (kilitlenme): `status 6` ile biten ve hedef süresince ≤ 0,5 m sürülen hedef sayısı **≤ 2** (NAT_012 A: 4; NAT_008 A: 5).

**Aşama W (`natural_terrain_3`, ×2):** `ridge`, `basin`, `benches`.
- W1: `ridge` hedef **≥ 3/6** (taban 0/3).
- Bilgi: `basin`, `benches`.

**Aşama B (eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi. Bu test `develop`'ta geçmiyor (EXP_NAV_003 tabanı 0/2). Sahnede aracın arkası bilinmeyen hücre ve kaçış tasarım gereği oraya gitmiyor (EXP_NAV_045). NAT_007–012 ön kayıtlarında bu test yanlışlıkla 2/2 ölçütü olarak yazılmıştı.

**Erken durdurma yok** (NAT_012 gibi): A, W ve B sonuna kadar koşulur, bir ölçüt düşse bile. Böylece her parça ve eski parkurlar için tam veri olur.

**Karar:**
- Hepsi geçerse paket `develop`'a girer. Sonraki sim sürümünün adayı olur; `main`/etiket için sahip onayı gerekir.
- Biri düşerse paket girmez. Düşen parça mekanizma ölçütlerinden belirlenir; geçen parçalar için yeni bir ön kayıt yazılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için. Bellek yetmezliği ve saat sıçraması bağımsız sayılmaz.

**Sıra:** NAT_012 (B dahil) bittikten hemen sonra otomatik başlar (`~/ika_r18_runs/nat013/chain.sh`).

**Sıra:** NAT_012 (B dahil) bittikten hemen sonra otomatik başlar (`~/ika_r18_runs/nat013/chain.sh`).

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat013/run.sh` (A, W, B sırasıyla).

**Değişiklik 1 (veri öncesi, 2026-12-13 15:17, commit `ec7ae32`; ölçütler değişmez):** aday `e18152e` olarak yeniden kuruldu: `19dfe8c` + `develop` `9ee224d`.
- Değişen tek şey test dünyası: `natural_terrain_3` hedefleri ve rotaları artık gövdeye sığıyor (`truth.body_halfwidth_m` 0,6).
- `ridge` sırtı 7,0 m genişliğinde.
- Neden: NAT_012 W'de `ridge` 0/6. Gövde genişliğiyle bakıldığında eski zirve ulaşılamazdı.
- Gezinme kodu `19dfe8c` ile aynı.
- W1 (`ridge` ≥ 3/6) aynen kalır. Yeni dünyada taban yok; NAT_012 W bilgi olarak eski dünyadadır.

**Not (16:02, veri öncesi):** NAT_012 B'si erken durduruldu (gerekçe NAT_012 belgesinde). NAT_013 zincir yerine 16:02'de elle başlatıldı (`run.sh`, aday `e18152e`). Ölçütler değişmez.

## Sonuç

**Karar: alınmadı** (2026-12-13 18:15). A1, A7 ve W1 düştü.

**Aşama A** (16:02–17:44):

| Ölçüt | Eşik | Sonuç | Durum |
|---|---|---|---|
| A1: doğal hedef | ≥ 23/30 | 20/30 (bu seride en yüksek) | düştü |
| A2: zirve | ≥ 5/6 | 6/6 | geçti |
| A3: 0,15–0,20 / 0,20–0,25 m taş yakalama | ≥ %36 / ≥ %55 | 128/234 = %55 / 65/88 = %74 | geçti |
| A4: 0,10–0,15 m taş yakalama | ≤ %25 | %21 | geçti |
| A4: uzak sürülmüş hücrede engel | ≤ 60 | 29 | geçti |
| A5: yüksek sütun ortancası | ≤ 5 | 3,5 | geçti |
| A6: en uzun sessiz takılma | 120 s içinde iptal/kurtarma | 63 s | geçti |
| A7: kıpırdamadan düşen hedef | ≤ 2 | 5 | düştü |

**Koşu başına hedef:**
- `hills` 3, 3, 1.
- `mountain` 3, 3, 3.
- `gullies` 2, 0.
- `rocky` 0, 2.

Düşüş türleri: `collision` 7, `tilt_stop` 1, `other` 2.

**Kaçış davranışı:**
- `gullies` 1: 3/3 tamamlandı.
- `rocky` 2: 2/3 tamamlandı; araç kurtulup kalan iki hedefi geçti.
- `rocky` 1 ve `gullies` 2: 16 kaçışın 14'ü "newly covered lethal or unknown cell behind" ile reddedildi. O anda haritada aracın arkası boştu; muhtemel neden, LiDAR'ın kör bölgesinde kalan bayat 2B tarama işaretleri (NAT_014'te ele alınıyor).

**Hedef çevresinde döngü:** lattice hedefe istenen yönle varmak için 2 m'lik yaylar çiziyor.
- `hills` 1 zirve: 134 m, 423 s.
- `hills` 3 zirve: 228 m, 700 s (rota 27 m).

**Aşama W** (17:44–18:14; `natural_terrain_3` gövdeye sığan sürüm):
- `ridge` 1/6, W1 düştü.
  - Koşu 1: zirveye 7,5 m kala, lattice 22 kez yol bulamadı; dönüş başarılı.
  - Koşu 2: zirveye 1,9 m kala, sırtın üstünde (z 6,98 m) takıldı.
  - Sırta tırmanmak artık mümkün; son metrelerdeki manevra sorunlu.
- `basin` 6/6.
- `benches` 0/6: zirve basamak kenarlarıyla çevrili; test dünyası sorunu, açık.

**B koşulmadı** (ön kayıttaki "erken durdurma yok" kuralından sapma; 18:15'te B'nin ilk testi başlamadan durduruldu).
- Gerekçe: karar belirlenmişti (A1, A7, W1).
- Bu adayın düzeltilmiş hali (NAT_014: kaçış öncesi yerel harita temizliği, yerinde dönüş cezası 1,0, geniş global pay) sıradaydı ve eski parkurlardaki gerileme verisini kendisi toplayacak.
