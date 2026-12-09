# EXP_NAV_028: Yaklaşma planlayıcısında A* yerine Dijkstra

## Deney Başlığı

2026-12-09 sabahı otonomi görev seti (`~/ika_r18_runs/auto1209/battery.py`, `SIMULATION_ONLY`). B5 görevinin hedefi çukurun ortası, harita (3, −6).
- **Beklenen:** araç çukura ulaşabildiği en yakın yere kadar gelir ve `GOAL_NOT_TRAVERSABLE` ile durur.
- **Görülen (run1, `develop` eşdeğeri `ca2f56d`):** araç 9.7 m uzakta pes etti.
  - Günlükte art arda iki satır: `GridBased: failed to create plan with tolerance 0.50` ve `Failed to create a plan from potential when a legal potential was found. This shouldn't happen.`
  - Ardından `GridBasedApproach: failed to create plan with tolerance 5.00`.
  - Sonra geri gitme/dönme/bekleme kurtarmaları geldi.
- Aynı hata satırı önceki eğim koşularında ve düşen `c_below_cliff` koşularında da görülüyor.

**Teşhis:**
- NavFn A* ile potansiyeli yalnız başlangıca ulaşana kadar yayar.
- Tolerans araması "yasal potansiyeli" olan bir hücre bulur, ama o hücreden geriye yol çıkarılamaz.
- Dijkstra potansiyeli tüm haritaya yayar; tolerans aramasının bulduğu hücreden yol her zaman çıkarılabilir.

**Keşif (ön kayıttan önce, ölçüte sayılmaz):**
- run2'de (2026-12-09 05:24–) yaklaşma planlayıcısı canlı olarak `ros2 param set /planner_server GridBasedApproach.use_astar false` ile Dijkstra'ya çevrildi.
- B5'te araç çukur merkezine 3.04 m yaklaştı; çukur kenarına en yakın gerçek mesafe 1.85 m oldu ve `GOAL_NOT_TRAVERSABLE` ile durdu. run1'de 9.7 m uzakta durmuştu.
- Yaklaşma planlayıcısının hatası run2'de yalnız B6'da görüldü (harita dışı hedef, beklenen).

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme" (~04:56).
- Mod: `SIMULATION_ONLY`. Kontrat değişmez. Güvenlik zinciri gevşetilmez: yalnız ulaşılabilir hücrelerin aranma biçimi değişir.

## Değişiklik

**Dal:** `feature/nav-approach-dijkstra` = `origin/develop` `b497d03` + `nav2_simulation.yaml` içinde `GridBasedApproach.use_astar: false`.
- `GridBased` (asıl planlayıcı, tolerans 0.5) değişmez.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-09 05:42 — commit `48ffb18`; sonra değişmez)

**Standart liste ve eşikler EXP_LOC_006 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0; `c_below_cliff` en az 2/5 başarılı.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı.

**Ek (eşik değil, sayım):**
- **A1:** her testte `legal potential` satırı ve `GridBasedApproach: failed` satırı sayılır.
- **A2:** eğim ×5'te platform-ortası hedefinin yaklaşma mesafesi yazılır (EXP_LOC_006: 3.70–3.94 m; test sınırı `APPROACH_MAX_M` 4.5).

**Erken durdurma:** çukur ×5'te bir eşik düşerse kalan liste durdurulur.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/nav028/chain.sh`, `IKA-wt-edges`. Bir anda tek Gazebo.
