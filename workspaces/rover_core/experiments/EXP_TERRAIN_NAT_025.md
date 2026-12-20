# EXP_TERRAIN_NAT_025: sırt ve tepede sahte engel — engel bandının yerel zemini için 1,8 m'lik sağlam ikinci dereceden yüzey

## Deney Başlığı

Üçüncü doğal dünyada (`natural_terrain_3`) `ridge` NAT_012–017 boyunca 0/6. Son koşularda araç zirveye 1,2–1,7 m kala ya da sırtın üstünde "RPP detected collision ahead → Controller patience exceeded" ile kilitleniyor.

**Mekanizma** (NAT_017 `w_ridge_1/2` harita dökümleri, `nat025/tools/crest_near.py`):
- Kilitlenme noktasında yerel haritada ölümcül bir leke var. `ridge_2`'de 19 hücre, zirve hedefinin hemen yanında.
- Dünyanın listesine göre zirve hedefinin 3,5 m çevresinde hiç taş ya da kaya yok. Gerçek eğim orada 7–16°.
- Leke `obstacle` katmanından geliyor; eğim, basamak ve gölge katmanlarından gelmiyor.
- NAT_008'deki sağlam yerel düzlem 1,4 m'lik pencerede hesaplanıyor. Bu düzlem yuvarlak bir sırtın ya da tepenin yüzeyin 0,15 m altına iniyor. Sağlam geçiş tepe hücrelerini "taş üstü" sayıp dışarı attığı için düzlem daha da aşağı iniyor. Sonuçta tepenin kendisi engel bandına giriyor.
- Yalnız eğim sınırlı zeminle (düzlemsiz) aynı yerde sahte engel 0. Düzlemin taşları yakalamak için konduğu yer burası değil.

**Aday:** `feature/nav-crest-quad` `032f531` (`develop` `ed13e2a` + yalnız bu değişiklik).
- `terrain_hazards.quadric_ground`: z = a + bx + cy + dx² + exy + fy². Sağlam taş üstü atma ve en az gözlem payı düzlemdekiyle aynı. Yalnız gözlenen hücrelerde çözülür; düzlemden hızlı (147 → 103 ms/300×300).
- Yeni parametre `plane_ground_degree: 2`. Varsayılan 1, eski düzlem.
- `plane_ground_window_m` 1,4 → 1,8.
- Eğim sınırlı zemin, bant eşikleri (0,15 m + 0,5 × eğim payı), basamak, gölge, eğim ve güvenlik zinciri değişmez.
- Birim testleri: `rover_navigation` 94/94. Yeni testler: tepede yüzey sırtı izler; rampada ve tepede 0,2 m taş bandın üstünde kalır; tek hücrelik şeritte çökme yok.

**Çevrimdışı ön tarama** (NAT_017/020/021/022 doğal dökümlerinin 26'sı, voksel dökümünden bant yeniden hesaplandı; `nat025/crest_eval2.txt`):

| Varyant | 0,15–0,20 m taş yakalama | 0,20–0,25 m | 0,10–0,15 m | Taştan uzak engel (dünya 1–2 / 3) | `ridge` kilit noktasında 2 m içi sahte engel (1 / 2) |
|---|---|---|---|---|---|
| `develop` (düzlem 1,4 m) | 0,442 | 0,741 | 0,173 | 8429 / 1314 | 12 / 19 |
| yalnız eğim sınırlı | 0,352 | 0,658 | 0,125 | 7067 / 1138 | 0 / 0 |
| düzlem 1,0 m | 0,427 | 0,720 | 0,165 | 7210 / 1172 | 0 / 5 |
| ikinci derece 1,4 m | 0,415 | 0,731 | 0,153 | 7824 / 1191 | 0 / 0 |
| **ikinci derece 1,8 m (aday)** | **0,432** | **0,736** | 0,161 | 8131 / 1228 | **0 / 1** |

`basin` ve `benches` kilit noktalarındaki engeller bütün varyantlarda aynı. Bunlar gerçek basamak kenarları; bu adayın konusu değil (`diagw` teşhisi ayrı).

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Dayanak: "hem otonomiyi hem de lidar renklendirme ve diğer şeyleri en iyiye getirene kadar durma ... onayımı da bekleme" (2026-12-14).
- Mod `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçüm araçları:** `nat008/tools/live_eval.py`, `nat010/tools/columns.py`, `nat005/tools/a1_eval.py`, `nat005/tools/classify.py`; hendek için `nat010/tools/ditch_envelope.sh`. Kesik son dökümler atlanır.

**Aşama B (önce; eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi.

**Aşama A (doğal arazi, NAT_023 ile aynı 10 koşu):**
- A1 (gerileme yok): doğal hedef `SUCCEEDED` **≥ 19/30**.
- A2: zirve **≥ 5/6**.
- A3 (taş; NAT_017 eşikleri): 0,15–0,20 m taş yakalama **≥ %36**, 0,20–0,25 m **≥ %55** (`live_eval.py`).
- A4 (yanlış engel): 0,10–0,15 m taş yakalama **≤ %25**.
- A6: hiçbir koşuda ≥ 120 s sessiz takılma yok.
- A7: kıpırdamadan düşen hedef **≤ 2**.
- A8: hiçbir koşuda devrilme durdurması (|roll|/|pitch| ≥ 28°) yok.

**Aşama W (üçüncü dünya):** `ridge` ×3, `benches` ×2, `basin` ×2.
- W1 (amaç): `ridge` hedefleri **≥ 3/9** (NAT_012–017: 0/6).
- W2 (gerileme yok): `basin` + `benches` hedefleri **≥ 4/12** (NAT_017: 5/12).
- W3: hiçbir koşuda devrilme durdurması yok.
- Bilgi: kilit noktalarında 2 m içindeki taştan uzak engel hücresi; düşüş türleri.

**Karar:**
- B'den biri düşerse A ve W koşulmaz; aday alınmaz.
- B, A ve W geçerse aday `develop`'a girer.
- `ditch` yalnız zarf kuralıyla sayılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.
- EXP_SURVEY_009 düzeltmesi `develop`'a girerse aday koşudan önce yeni `develop` üstüne taşınır. Bu, değişikliği bozmayan ve tarihi yazılan bir veri öncesi ektir.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat025/run.sh` (B, A, W sırasıyla).

**Sıra:** `sim-v0.6` sürüm listesinden (EXP_RELEASE_008) sonra, NAT_024'ten önce (`v06/chain.sh`).

### Ön kayıt değişikliği (2026-12-15 05:50, veriden önce; koşu başlamadı)

- Sıra: `sim-v0.6` listesi → NAT_026 (açıklık 0.15 m + survey düzeltmeleri) → EXP_SURVEY_010 → NAT_025 → NAT_024 (`~/ika_r18_runs/v06/chain4.sh`).
- NAT_026 ya da EXP_SURVEY_010 `develop`'a girerse aday, koşudan önce yeni `develop` üstüne taşınır. Ölçütler değişmez.

### Ön kayıt değişikliği (2026-12-15 09:21, veriden önce; koşu başlamadı)

- **Sıra:** `sim-v0.6` listesi → **NAT_025** → NAT_026 → EXP_SURVEY_010 → NAT_024 (`~/ika_r18_runs/v06/chain5.sh`; `chain4` 09:20'de durduruldu).
- **Neden:** EXP_RELEASE_008'de `slopes` 7/10 çıktı. Düşüşler rampa tepesi ve ayağında: RPP "collision ahead", EscapeBackUp arkadaki ölümcül hücre yüzünden reddediyor. Çevrimdışı rampa modelinde (`nat025/tools/crest_ramp.py`, `nat025/crest_ramp.txt`) 1,4 m düzlem 25°/30° tepelerinde sahte engel üretiyor; bu aday neredeyse sıfıra indiriyor.
- Aday aynı (`032f531`). Ölçütler ve eşikler değişmez.
- **Yalnız bilgi (eşik değil), eklendi:** B'deki `slopes` koşularında "escape_backup failed" ve "Controller patience exceeded" sayıları (`v06/slopes_cmp.py` ile). EXP_RELEASE_008 ile karşılaştırma için.

### Altyapı notu (2026-12-15 14:01)

- 13:58'de kuyruk hatasıyla erken başladı; aynı anda v0.6 batarya yığını açılıyordu (EXP_RELEASE_008 "Kuyruk hatası"). 13:59'da sonuç üretmeden durduruldu; yarım veri `nat025/b_aborted_1358`.
- 14:00'te aynı adayla (`032f531`) temiz baştan başladı (`v06/chain6.sh`). Hiçbir koşu sonucu görülmeden kesildiği için ikinci deneme sayılmaz. Ölçütler değişmez.

## Sonuç (2026-12-15 17:38) — ALINMADI

Aday `032f531`, koşu 14:00–17:37 (`~/ika_r18_runs/nat025/b/runs.tsv`). B'de bir tekil test düştü; ön kayda göre A ve W koşulmadı, aday `develop`'a girmez.

| Ölçüt | Sonuç | Geçti mi |
|---|---|---|
| `slopes` ×5 | 5/5 | evet |
| `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach` ×5 | her biri 5/5 | evet |
| `ditch` ×3 (zarf kuralı) | 3/3 (x−137: 7,29 / 7,91 / 7,29; \|y−44\| 0,00) | evet |
| `test_sim_survey` ×1 | **FAILED** | **hayır** |
| `colorized_points`, `navigation`, `hazard` ×1 | geçti | evet |
| `ramp_over` ×2 | 2/2 | evet |
| `nav_escape` ×2 (bilgi) | 2/2 | — |

**Düşen test:** `test_5_pillar_completed` ve `test_6_box_small_completed`. Haritada engelden uzakta kalan bilinmeyen alan sınırı aştı: 0,24 m² (sınır 0,078) ve 0,48 m² (sınır 0,065). İki senaryo da `completed` bitti; `reverse_refused` yok. Aynı hata ailesi (açık bilinmeyen cep) daha önce de görüldü: `diag020/survey` 3. koşu (0,48), `nat020/b` (0,16). Bu yüzden yeni zemin modeline özgü olduğu gösterilmedi. Ama altyapı hatası da değil; ikinci deneme yapılmadı.

**Bilgi (eşik değil), `slopes` sayıları** (`v06/slopes_cmp.py`):

| Küme | Geçen | patience / koşu | escape_backup failed / koşu |
|---|---|---|---|
| EXP_RELEASE_008 `v06/s1` | 7/10 | geçenler 13–14, düşenler 28–29 | 0–5 |
| NAT_025 `nat025/b` | 5/5 | 13–21 | 0–3 |

Sabır aşımı sayıları düşmedi. Rampa tepesindeki sahte engel hipotezi 5/5 ile desteklenmiş görünse de sayılar mekanizmanın tamamen ortadan kalktığını göstermiyor; 5/5'in şansla gelme olasılığı v0.6 oranıyla (%70) yaklaşık %17.

**Sonraki adım:** Ön kayıttaki sıraya göre NAT_026 aynı adayla (`3a52d5e`, `develop` üstüne taşınmadan) 17:38'de başladı. Sırt/tepe düzeltmesi için ayrı, yeni ön kayıtlı bir deney gerekir; bu deney tekrar edilmez.

### Ek inceleme (2026-12-15 17:42, sonuç sonrası; karar değişmez)

- Düşen iki senaryoda taramanın erişilebilir alanı küçük: direk 3,92 m² (önceki 7 koşu 6,20–6,72), küçük kutu 3,24 m² (5,52–6,32). "Dedektör menzili dışı" 3,4 / 4,1 m² (önceki 0,7–1,9). 1. delik geçişinde erişilemez hücre 99 / 115 (v0.6: 50 / 86); 2. geçişte sonda yok.
- Görev sonu arşiv haritaları (`~/.ros/ika_mission_maps/r13-pillar/20261215T142054Z` ve v0.6 `20261215T095637Z`): direk çevresinde geçilebilirlik neredeyse aynı (ölümcül 51 / 56 hücre), taranmayan bölge sonda serbest görünüyor. Yani son harita bozulmamış; tarama ara geçişte bu hücreleri erişilemez sayıp yeniden denememiş.
- Çevrimdışı modeller (`nat025/tools/box_ring.py`, `tools/frontier.py`; çıktılar `box_ring.txt`, `frontier.txt`): düz zeminde kutu/direk çevresinde ve tek taraflı gözlem sınırında ikinci derece yüzey düzlemle aynı davranıyor (sahte engel 0). Aday kaynaklı bir mekanizma gösterilemedi.
- Aynı küçülme aday olmadan da görüldü: `diag020` 3. koşu küçük kutu 4,36 m² (`partial`).
- Hesap süresi (bilgi): 300×300 ızgarada ikinci derece yüzey düzlemin yaklaşık iki katı (250² hücrede 183 / 101 ms).
- **Sonraki adım:** kuyruk bitince `SURVEY_DEBUG_DIR` açık tanı koşuları (aday ve `develop`, ayrı ön kayıtla); geçiş anındaki ölümcül harita ve erişilemez hücreler görülecek.

