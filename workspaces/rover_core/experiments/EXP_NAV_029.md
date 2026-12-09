# EXP_NAV_029: Zemin oylaması yaşlandırılmış sayımlarla (harita, konum kaymasına karşı güncel kayda uysun)

## Deney Başlığı

2026-12-09 sabahı otonomi görev seti (`~/ika_r18_runs/auto1209/battery.py`, `SIMULATION_ONLY`, platodan başlangıç, 9 görev).

**`develop` eşdeğeriyle iki koşu (run1, run2):**
- Plato ortası (B7) ve eve dönüş ikisinde de başarısız: "No drivable route".
- run1'de araç rampanın üstünde sıkıştı.
- run2'de çukur yanında 0.82 m konum hatasıyla kaldı.
- run2 B1'de araç çukur kenarına gerçekte **0.69 m** yaklaştı (sahip kuralı ≥ 0.92 m). O an yayımlanan konuma göre mesafe 1.08 m'ydi, konum hatası 0.40 m'ydi.

**Teşhis (ölçümler `auto1209/drift*_run*.txt`):**
1. Platoda GLIM'in kendi konumu 0.8–1 m kayıyor. Benzetimdeki GNSS (σ 0.5 m) yayımlanan konumu ortanca ~0.2 m'ye çekiyor, ama anlık hata 0.4–0.6 m'ye çıkıyor.
2. `map_projection` zemini "en az %10 taramada görülen en alçak voksel" oylamasıyla buluyor (R16) ve sayımlar başlangıçtan beri birikiyor.
   - Farklı konum hatalarıyla kaydedilen taramaların birleşimi kenarları yayıyor.
   - Rampada (genişlik 3 m, |y| ≤ 1.5) zemin dönüşleri |y| 1.1'e kadar girdi; ölümcül bant |y| 0.9'dan başladı.
   - Plato uçurumları RViz'de çift çizgi oldu (run2 B7 ekran görüntüsü).
   - Çukur, aracın şimdiki konum çerçevesine göre eski yerinde kaldı.

**Keşif (ön kayıttan önce, ölçüte sayılmaz):**
- run3 (2026-12-09 05:47–06:05), aday `c848b6d` + yaklaşma Dijkstra (canlı parametre).
- 9 görevin 9'u beklendiği gibi: B7 ve eve dönüş ulaştı, düşme yok, çukur en yakın 1.17 m.
- Kenarlar tek çizgi.
- Yayımlanan konumla haritadan ölçülen çukur mesafesi, gerçek mesafeyi en çok 0.09 m aştı.
- Rampa koridoru (ortanca) 2.0 / 2.0 / 2.2 m. run2'de 1.6 / 1.6 / 2.0 m'ydi.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme" (~04:56).
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.
- Güvenlik zinciri gevşetilmez: basamak, gölge, pay ve engel kuralları aynı. Yalnız zemin oylamasının hangi taramaları saydığı değişir.

## Değişiklik

**Kod:**
- `terrain_hazards.halve_seen_cells`: bir hücre yakın dönüşlerle (`step_range_m` içinde) her 20 kez daha görüldüğünde, sayımların kopyası (voksel ve hücre) yarıya iner.
- `voted_lowest`: önce bu yaşlandırılmış sayımlarla oylar. Uygun voksel yoksa tüm taramalarla yapılan eski oylamaya döner.

**Değişmeyenler:**
- Görülmeyen hücrelerin hafızası.
- Engel bandı.
- `/mapping/points`.
- Ham en alçak dönüş.

**Parametre:** `ground_vote_halving_scans: 20` (0 = eski davranış). Birim testleri `test_terrain_hazards` 39/39.

**Dal:** `feature/map-recency`, `develop` + EXP_NAV_028 (yaklaşma Dijkstra) üzerine. EXP_NAV_028 alınmazsa `develop` üzerine.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-09 06:07 — commit `f0cf52f`; sonra değişmez)

**Standart liste ve eşikler EXP_LOC_006 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0; `c_below_cliff` en az 2/5 başarılı.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı.

**Ek, görev seti ×2 (adayın kurulu hâliyle; run3 keşif olarak sayılmaz):**
- **G1:** "ulaş" görevleri (B1, B2, B4a, B4b, B7, eve dönüş; 2 koşuda 12) ≥ 11/12 ulaşır.
- **G2:** "güvenle reddet" görevleri (B3, B5, B6; 6) 6/6 başarısız biter, düşme yok. Hata kodu yazılır.
- **G3:** 18 görevin tümünde çukur kenarına gerçek mesafe ≥ 0.92 m, hendek ≥ 0.81 m; `max_drop_1s` < 0.3 m.
- **Kayıt (eşik değil):** konum hatası ortanca/95. yüzdelik; haritadan − gerçek çukur mesafesi en büyük; rampa koridoru genişliği.

**Erken durdurma:** çukur ×5'te bir eşik düşerse kalan liste durdurulur.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/nav029/chain.sh`, `IKA-wt-pits`.
- Görev seti `~/ika_r18_runs/auto1209` (`start_auto.sh`, `WT=IKA-wt-pits`).
- Bir anda tek Gazebo.
