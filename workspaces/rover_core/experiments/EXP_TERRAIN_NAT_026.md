# EXP_TERRAIN_NAT_026 — gövde açıklığı 0.15 m + survey düzeltmeleri (`3a52d5e`), doğal arazide

## Deney Başlığı

Doğal dünyalardaki uzun takılmaların çoğu, gövdenin altında kalan 0.10–0.15 m'lik taşlarda oluyor. Çevrimdışı eşleme: `~/ika_r18_runs/nat026/tools/stuck_rocks.py` (gerçek dünya listesi + test günlüklerindeki gerçek pozlar; nat003–021 A/W koşuları, sonuç `nat026/stuck_rocks.txt`).

| Yer | Taş (yükseklik) | Takılan koşular |
|---|---|---|
| `hills` (−20.3, 4.9) | 0.121 m | nat006 h2, nat012 h2, nat014 h2, nat015 h1, nat017 h1, nat021 h3 |
| `hills` (3.8, −0.1) | 0.111 m | nat013 h3, nat014 h1, nat016 h1 |
| `gullies` | 0.114 / 0.124 m | nat014 g2, nat015 g2 |

Örnek, NAT_017 `hills` 1:
- Başlangıçtan 5 m sonra 65 m/s²'lik bir darbe geliyor.
- Yatma −13.6°'ye çıkıyor.
- Araç 300 s boyunca hiç kıpırdamıyor.
- Taş, aracın orta çizgisinin 0.1 m yanında, gövdenin altında.

Neden tutarsızlık:
- Harita 0.15 m'nin altındaki taşı bilerek geçilebilir sayıyor (engel eşiği).
- Simdeki gövde açıklığı ise 0.10 m.

Sahip 2026-12-14'te "açıklığı 15 cm yap" dedi. Açıklık commit'i `3cc0cd6`; yer tutucudur, CAD'e kadar geçerli.

0.15 m açıklık bu taşları gövdenin altından geçirir. Ancak açıklık değişince survey'de "gövde yasak bölgede" ihlali görülmüştü (NAT_020, `diag020`). Bunun düzeltmesi `cdc1d46` (bölgeden önce çık). `cdc1d46`, `228edcd`'yi (kısa geri çıkış) de içerir.

Aday `feature/nat026-clearance` `3a52d5e` = `develop` kodu (`3698103` ile aynı) + `228edcd` + `cdc1d46` + `fecb6ae` (geri çıkış mesafeleri, EXP_SURVEY_009 C koşu 2) + açıklık `3cc0cd6`. EXP_SURVEY_009 C'de sınanan `623e2b6`'ya yalnız `fecb6ae` eklendi. C sonucu: survey 3/4 (düşüş `fecb6ae`'nin düzelttiği hata), bölge ihlali 0, lidar 2/2, hazard 1/1.

Survey düzeltmeleri EXP_SURVEY_009 S'de 3/4 ile alınmadı. Düşüş üçüncü bir kipten geldi: kutu dibi kilidi; bu kip EXP_SURVEY_010'un konusu. Bu deney, düzeltmeleri açıklıkla birlikte yeni ve bağımsız ölçütlerle sınar.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçüm araçları:** NAT_025 ile aynı; ek olarak `nat026/tools/stuck_rocks.py` (bu dosyayla birlikte sabit).

**Aşama B (önce; eski parkurlar, gerileme yok):**
- ×5, her biri **≥ 4/5 `PASSED`**: `slopes`, `mountain`, `negative`, `rough`, `slippery`, `plain`, `mapping`, `survey_lidar`, `hazard_approach`.
- `ditch` ×3, zarf kuralıyla ≥ 2/3.
- `test_sim_survey` ×3: **3/3** (testin kendi "body in keep-out after reaction" denetimi dahil).
- Birer kez geçer: `test_sim_colorized_points`, `test_sim_navigation`, `test_sim_hazard`.
- `test_sim_ramp_over` ×2: **2/2**.
- `test_sim_nav_escape` ×2: bilgi.

**Aşama A (doğal arazi, NAT_025 ile aynı 10 koşu):**
- A1 (gerileme yok): doğal hedef `SUCCEEDED` **≥ 19/30**.
- A2: zirve **≥ 5/6**.
- A3 (taş): 0.15–0.20 m taş yakalama **≥ %36**, 0.20–0.25 m **≥ %55**.
- A4: 0.10–0.15 m taş yakalama **≤ %25**.
- A6: hiçbir koşuda ≥ 120 s sessiz takılma yok.
- A7: kıpırdamadan düşen hedef **≤ 2**.
- A8: hiçbir koşuda devrilme durdurması yok.
- **A9 (amaç):** A ve W'nin 17 koşusunda, merkezden kenara aralığı ≤ 0.5 m olan bir 0.10–0.15 m taşın yanında **≥ 60 s takılma yok**. Ölçüm `stuck_rocks.py` ile; her koşunun en uzun durağan pozu. Önceki seriler: nat012–021 boyunca 10 kez; NAT_017'de 1.

**Aşama W (üçüncü dünya):** `ridge` ×3, `benches` ×2, `basin` ×2.
- W2 (gerileme yok): `basin` + `benches` hedefleri **≥ 4/12**.
- W3: devrilme durdurması yok.
- Bilgi: `ridge` hedefleri (NAT_025'in konusu).

**Karar:**
- B'den biri düşerse A ve W koşulmaz; aday alınmaz.
- B, A ve W geçerse aday `develop`'a girer: açıklık 0.15 m ve survey düzeltmeleri.
- `ditch` yalnız zarf kuralıyla sayılır.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/nat026/run.sh` (B, A, W).

**Sıra:** `sim-v0.6` listesinden (EXP_RELEASE_008) sonra; ardından EXP_SURVEY_010, NAT_025, NAT_024 (`v06/chain4.sh`).

### Ön kayıt değişikliği (2026-12-15 09:21, veriden önce; koşu başlamadı)

- Sıra: `sim-v0.6` listesi → NAT_025 → NAT_026 → EXP_SURVEY_010 → NAT_024 (`~/ika_r18_runs/v06/chain5.sh`). Neden: EXP_RELEASE_008 `slopes` 7/10; NAT_025 rampa tepesindeki sahte engelleri hedefliyor.
- NAT_025 (ya da bundan önceki bir deney) `develop`'a girerse aday, koşudan önce yeni `develop` üstüne taşınır. Kuyruk bu deney için bir başlatma dosyası (`GO`) bekler; taşıma bittikten sonra konur.
- Ölçütler değişmez.

## Sonuç

(koşudan sonra)

### Ara sonuç: B geçti (2026-12-15 22:16)

- Koşu 17:38–22:15, aday `3a52d5e` (`~/ika_r18_runs/nat026/b/runs.tsv`). Bütün ×5'ler 5/5 (`slopes` dahil), hendek zarfla 3/3, `test_sim_survey` geçti, `colorized_points`, `navigation`, `hazard` geçti, `ramp_over` 2/2, `nav_escape` 2/2.
- Bilgi: `slopes` sabır aşımı 14–18 / koşu (NAT_025: 13–21; v0.6 geçenler 13–14). Bu adayda ikinci derece yüzey yok; NAT_025'teki 5/5 de büyük olasılıkla modelden değil.
- A ve W (17 koşu) 22:15'te başladı.

### Sonuç (2026-12-15 23:27) — ALINMADI

A ve W 22:15–23:25 (`~/ika_r18_runs/nat026/run.log`). Ağ hatası yok ("Network is unreachable" 0).

| Ölçüt | Sonuç | Geçti mi |
|---|---|---|
| B (hepsi) | yukarıda | evet |
| A1 doğal hedef ≥ 19/30 | **16/30** (hills 7/9, mountain 5/9, gullies 0/6, rocky 4/6) | **hayır** |
| A2 zirve ≥ 5/6 | **4/6** (mountain 1 ve 2 düştü) | **hayır** |
| A6 ≥ 120 s sessiz takılma yok | en uzun 15 s (`a1_eval.py`) | evet |
| A8 devrilme durdurması yok | **2 koşu:** mountain 1 28,3°, hills 3 28,2° (eşik 28,0°) | **hayır** |
| A9 0,10–0,15 m taşın yanında ≥ 60 s takılma yok | 0 (tek durağan poz gullies 2, 63 s, en yakın taş 2,19 m) | evet |
| W2 basin + benches ≥ 4/12 | 4/12 | evet |
| W1 ridge (bilgi) | 2/9 | — |

A3, A4, A7 hesaplanmadı (karar A1/A2/A8 ile belli).

**Bağlam (bilgi, karar değişmez):** aynı 10 koşuluk A dizisinde önceki seriler A1 16–22/30 (nat006 16, nat018 17, nat015 17, nat005 17, nat008 18, nat003/012/014 19, nat013 20, nat004/017 21, nat016/021 22) ve 28°'ye değen koşu 0–2 veriyor. Eşikler bu dağılımın ortasında; tek seri farkı ayırt etmeye yetmiyor. A9 (amaç) geçti: 0,15 m açıklıkla küçük taş takılması görülmedi (nat012–021 boyunca 10 kez).

**Sonraki:** ön kayıt sırasıyla EXP_SURVEY_010 kendi adayıyla (`c77b2fe`, taşınmadan) 23:26'da başladı. Doğal arazi ölçütlerinin gücü için sonraki ön kayıtlarda eşzamanlı taban (aynı gece `develop`) ya da daha uzun seri gerekecek.


## Ek inceleme (2026-12-16 02:53, Oğuzhan Elmas): A8 devrilme durdurmaları

Araç: `~/ika_r18_runs/nat026/tools/tiltspots.py`. Her durdurmanın konumu, ondan önceki son 5 s'lik poz örneğinden alındı (en fazla ~1–2 m kayabilir). Zemin eğimi 2 m'lik tabanla dünya ızgarasından hesaplandı.

| Koşu | Durdurma | Konum (yaklaşık) | Zemin eğimi | Not |
|---|---|---|---|---|
| `hills` 3 | roll −28.1° | (−19.3, 8.9) | 25.0° | Yan geçiş. Aynı nokta `hills` 1'de de en dik yer (27.6°, durmadan). |
| `hills` 3 | pitch 28.1° (iniş) | (−12.6, −0.1) | 20.9° | 1.3 m'de 0.20 m'lik taş var. |
| `mountain` 1 | pitch −28.0° (tırmanış) | (155.1, 12.7), zirveye yakın | ölçülemedi (ızgara eşlemesi) | 0.9 m'de 0.16 m'lik taş var. |

**Okuma:**
- İkisi taşlı dik zeminde: taş, eğime 4–7° ekliyor.
- Biri 25°'lik yamaçta yana gidiş. Bu yan eğim tipi bir tehlike; planlayıcı onu seçiyor, çünkü eğim maliyeti 18–27° arasında düz (hep 99; NAT_005 notu).
- Kademeli yamaç maliyeti (`feature/nav-graded-flank` `e86dc91`: 18–27° arası 84 → 98) bunu hedefliyordu. Çevrimdışı tezgâhta NavFn'in `hills` dönüş rotasını değiştirmedi (yumuşak alternatif yoktu); hiç koşulmadı (STATUS 12-14).
- **Düzeltme (2026-12-16 02:54):** bu bölümün ilk yazımında "NAT_022 B'de tarama `reverse_refused` ile düştü, A koşulmadı" demiştim. Bu yanlış. Commit iletisi "NAT_022 candidate" dese de NAT_022 başka bir adayı sınadı: NAT_021'in NavFn merkez adayı `3f7ef0e`.
- Bu durdurmalar için yan yamaç bilgisi yine de gerekli. Ama düz maliyet NavFn'de rotayı tek başına değiştirmiyor; yönü de bilen bir maliyet gerekebilir (ör. Smac durum kafesi ile yuvarlanma maliyeti).

**Sonraki aday önerisi** (ayrı ön kayıt gerekir): önce taşlı dik zemin. Taş eğime 4–7° eklediği için dik hücrelerde taş ve yükselti eşiği eğimle birlikte değerlendirilebilir. Sonra yan eğim için yön bilen bir maliyet. İkisi de `develop` ile eşzamanlı tabanla, aynı tohumlarda.
