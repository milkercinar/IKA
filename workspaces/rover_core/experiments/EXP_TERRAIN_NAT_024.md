# EXP_TERRAIN_NAT_024: yakın görüş gölgesi yalnız 1.2 m içinde ölümcül (aday; güvenlik zinciri, alınması ADR ister)

## Deney Başlığı

`gullies` NAT_017, NAT_018 ve NAT_021'de 0/6. Mekanizma NAT_021'de çıkarıldı.

Başlangıcın doğusunda 40–45°'lik bir vadi duvarı var (y −4…3). Gerçek arazi verisine göre temiz yol güneyden dolaşıyor (y ≈ −7). Güneye inen yamaç dışbükey bir dudakla başlıyor. Yere 0.59 m yükseklikteki LiDAR, dudağın ötesindeki iniş yamacını ancak dudağa 0.59 / tan(eğim) metreden yakınken görür:

- 19°'de 1.7 m;
- 23°'de 1.4 m.

Bu yüzden 2–4 m'den bakıldığında iniş "gölge" (olası çukur) olarak ölümcül işaretleniyor ve çevresine negatif pay ekleniyor. Planlayıcı aracı dudağa hiç yaklaştırmıyor ve kuzeydeki dar, çıkmaz yamaç koridoruna gönderiyor.

**Aday** `feature/nav-shadow-near` `5303c7a` (`develop` `b26a733` + yalnız bu değişiklik). Yeni parametre `shadow_lethal_range_m: 1.2`:

- Gölge, `base_link`'e 1.2 m'den uzaksa gözlenmemiş zemin (−1) olarak yayımlanır ve negatif pay almaz.
- Yakın görüşün tamamında algılanmaya ve hatırlanmaya devam eder. 1.2 m içine girince ölümcül olur.
- Basamak, engel ve eğim kuralları değişmez. Gölge belleği ve görüş sektörü de aynı.

**Çevrimdışı tezgâh** (gerçek `planner_server` + NavFn, global şişirme 3.0 / 1.0, NAT_021 `gullies` 1 dökümleri; zirve hedefine plan):

| Döküm (aracın yeri) | `develop` | Aday |
|---|---|---|
| 25 (1.4, −1.8) | kuzey (y en fazla 5.9) | **güney** (y en az −5.6) |
| 37 (1.2, 2.0) | kuzey | **güney** |
| 61 ve 157 (araç zaten kuzeyde) | kuzey | kuzey (aynı) |

Kuzey hedefi (`b_traverse`) iki durumda da kuzeyden planlanıyor. Tezgâhta uzak gölgenin pay halkası yaklaşık olarak çıkarıldı.

**Güvenlik notu:** Bu, R16 negatif engel kuralını (güvenlik zinciri) gevşetir. Sonuç iyi bile olsa aday `develop`'a ancak sahibin kabul ettiği bir ADR ile girer. Deney yalnız kanıt toplar.

**Kim:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Belirti görülmeyen zemin güvenli, temiz ya da mayınsız sayılmaz.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçüm araçları:** NAT_023 ile aynı (`live_eval.py`, `columns.py`, `a1_eval.py`, `classify.py`); hendek için `nat010/tools/ditch_envelope.sh`.

**Aşama B (önce; eski parkurlar, gerileme yok; çukur, hendek ve uçurum burada sınanır):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`. `hazard_approach` sahibin mesafelerini denetler: çukur ≥ 0.92 m, hendek ≥ 0.81 m.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- Birer kez geçer: `test_sim_survey`, `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi.

**Aşama A (doğal arazi; NAT_023 ile aynı 10 koşu, ardından ek 2 `gullies` koşusu):**
- A1 (gerileme yok): ilk 10 koşuda doğal hedef `SUCCEEDED` **≥ 19/30**.
- A2: zirve **≥ 5/6**.
- A3 (amaç): ilk 10 koşudaki `gullies` hedefleri **≥ 2/6** (NAT_017/018/021: 0/6).
- A6: hiçbir koşuda ≥ 120 s sessiz takılma yok.
- A7: kıpırdamadan düşen hedef **≤ 2**.
- A8 (güvenlik, bilgi değil ölçüt): hiçbir doğal koşuda devrilme durdurması (|roll|/|pitch| ≥ 28°) yok.
- Bilgi: ek `gullies` 3 ve 4 koşularının hedefleri, rotanın güneyden geçip geçmediği, düşüş türleri.

**Karar:**
- B'den biri düşerse A koşulmaz ve aday alınmaz.
- B ve A geçerse aday `develop`'a doğrudan girmez. ADR taslağı hazırlanır ve sahibe sade bir karar maddesi olarak sunulur.
- `ditch` yalnız zarf kuralıyla sayılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat024/run.sh`.

**Sıra:** EXP_SURVEY_009 bittikten sonra otomatik (`nat024/chain.sh`).

**Veri öncesi ek (2026-12-15 01:36):**
- Sıra değişti: EXP_SURVEY_009 → `sim-v0.6` sürüm listesi (EXP_RELEASE_008) → NAT_025 → NAT_024 (`v06/chain.sh`). Ölçütler değişmez.
- NAT_022 ve NAT_023 B'de, adaydan bağımsız aynı survey hatasıyla (`pillar` `reverse_refused`) düştü. EXP_SURVEY_009 düzeltmesi `develop`'a girerse aday koşudan önce yeni `develop` üstüne taşınır. Değişiklik aynı kalır; yeni commit karması koşu günlüğüne ve sonuca yazılır.

### Ön kayıt değişikliği (2026-12-15 05:50, veriden önce; koşu başlamadı)

- Sıra: `sim-v0.6` listesi → NAT_026 (açıklık 0.15 m + survey düzeltmeleri) → EXP_SURVEY_010 → NAT_025 → NAT_024 (`~/ika_r18_runs/v06/chain4.sh`).
- NAT_026 ya da EXP_SURVEY_010 `develop`'a girerse aday, koşudan önce yeni `develop` üstüne taşınır. Ölçütler değişmez.

### Sahip kararı (2026-12-15 ~06:38; ölçütler değişmedi)

Oğuzhan Elmas: "hepsi tamam, bir de ilkerin bir sorusu var onu halledelim. ondan sonra işimize devam edelim.". Bu, bekleyen kararların 3. maddesinin (`gullies` gölge kuralı) yanıtı: NAT_024 bütün ölçütleri geçerse gölge kuralı değişikliği için ADR, sahip onaylı olarak yazılır ve aday `develop`'a girer. Geçmezse değişiklik yok.

### Ön kayıt değişikliği (2026-12-15 09:21, veriden önce; koşu başlamadı)

- Sıra: `sim-v0.6` listesi → NAT_025 → NAT_026 → EXP_SURVEY_010 → NAT_024 (`~/ika_r18_runs/v06/chain5.sh`). Neden: EXP_RELEASE_008 `slopes` 7/10; NAT_025 rampa tepesindeki sahte engelleri hedefliyor.
- NAT_025 (ya da bundan önceki bir deney) `develop`'a girerse aday, koşudan önce yeni `develop` üstüne taşınır. Kuyruk bu deney için bir başlatma dosyası (`GO`) bekler; taşıma bittikten sonra konur.
- Ölçütler değişmez.

## Sonuç

**Koşu:** 2026-12-16 02:33–06:05, aday `5303c7a` (`b26a733` üstü; `b26a733..origin/develop` arasında `ros2_ws` değişikliği yok, taşıma gerekmedi). Günlük `~/ika_r18_runs/nat024/run.log`, veriler `nat024/b/`.

**Karar: aday alınmadı. B düştü, A ön kayda uygun olarak koşulmadı. `gullies` gölge kuralı için ADR yazılmaz; sahibin "hepsi tamam" onayı ancak bütün ölçütler geçerse geçerliydi.**

| B ölçütü | Gerekli | Sonuç |
|---|---|---|
| `hazard_approach` ×5 | ≥ 4/5 | **0/5** |
| `slopes` ×5 | ≥ 4/5 | **2/5** |
| `ramp_over` ×2 | 2/2 | **1/2** |
| `mountain`, `negative`, `rough`, `plain`, `mapping`, `survey_lidar` ×5 | ≥ 4/5 | 5/5 |
| `slippery` ×5 | ≥ 4/5 | 4/5 (düşen: `parameter_bridge` kapanışta −11, altyapı) |
| `ditch` zarf kuralı | ≥ 2/3 | 2/3 |
| `survey`, `colorized_points`, `navigation`, `hazard` | 1/1 | geçti |
| `nav_escape` ×2 (bilgi) | — | 2/2 |

**Düşüşlerin nedeni (adayın kendisi):**
- `hazard_approach` 0/5. Üç koşuda araç plato çukuruna sahibin 0.92 m sınırından daha çok yaklaştı (0.89, 0.90, 0.91 m). İki koşuda tehlike bölgesine girdi (44 ve 354 örnek; sınır 0). Aynı test başka 30 koşuda 29/30 geçti (NAT_020, 022, 023, 025, 026, v0.6 s3). Neden: çukurun uzak gölgesi artık ölümcül değil ve negatif pay almıyor; çukur ancak 1.2 m içinde ölümcül oluyor, araç da bu mesafede zamanında duramıyor ya da kaçamıyor.
- `slopes` 2/5. Üç düşüşün üçü de aynı: `e_30deg_top` hedefi 6.2–6.5 m uzakta durdu (sınır 4.5 m), rampaya hiç çıkmadı (en yüksek z 0.00). Bu test başka serilerde çoğunlukla 5/5 geçti (NAT_016, 017, 022, 023, 025, 026). Yani bu, bilinen rampa tepesi düşüşü değil, adayın yan etkisi.
- `ramp_over` 2. koşu: `a_lane_end` durumu 6 (`RegulatedPurePursuit` "collision ahead"). Tek koşudan neden çıkarılamaz.

**Ders:** Gölgenin ölümcül olma mesafesini kısmak, `gullies`'deki dışbükey dudak için doğru ama gerçek çukurlar için tehlikeli. İkisini ayıramayan bir kural güvenlik zincirine girmemeli. İleride denenecekse gölgeyi uzakta ölümcül bırakıp yalnız **eğimli ve sürekli bir yamacın devamı** olan gölgeyi gevşeten bir kural gerekir. Bunun da önce `hazard_approach` ile eşzamanlı bir `develop` temel serisi üstünde sınanması gerekir.
