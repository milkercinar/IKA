# EXP_TERRAIN_005 — 25° tırmanma sınırı ve yan yamaç bandı

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03, yer istasyonundan 25° rampanın üstüne hedef verdikten sonra: "bu kabul edilemez, normalde tankın çıkabileceği bir eğim seviyesi 25".

- O sırada haritada geçilmez eğim 18°'ydi (`map_projection.yaml` `max_slope_deg`, yer tutucu). Kaynağı EXP_TERRAIN_004: palet, 3B dağ yüzeyinin 18–19°'lik yan yamacında dönerken kaydı.
- Düz rampada fizik daha iyi: EXP_TERRAIN_001'de simdeki L1 palet 10–30° rampalara çıktı ve indi (pitch 25.6°), 35°'e çıkamadı.
- Araştırma (`docs/15_research/ROUGH_TERRAIN_GOAL_PERSISTENCE.md`): yokuş yukarı ve yan eğim sınırları ayrı tutulur. Askeri paletli araç şartnamelerinde boyuna eğim %60 (~31°), yan eğim %20–40 (~11–22°). Yöne bağlı maliyet Nav2 Humble'da hazır değil.

## Değişiklik (tek değişken: eğim sınıflandırması)

`map_projection`:

- `max_slope_deg` 18 → **27**: 25° tırmanma (sahibin tasarım değeri, tankta ölçülmedi) + 2° harita tahmin payı (sınır yakınında ~1° oynama, EXP_TERRAIN_004 hm11).
- Yeni `flank_slope_deg` **18**: 18°'den geçilmez sınıra kadar zemin geçilebilir ama en yüksek maliyette (99). Dik eğim halesi bu bandın çevresine de konur (eskiden 18°'nin üstü geçilmezken olduğu gibi). Böylece planlayıcı bu zemini yalnız daha yumuşak bir yol yoksa kullanır: bir rampadan dümdüz çıkmak gibi, yamaç boyunca gitmek değil.
- 18°'nin altındaki maliyet aynı (normalleştirme 18°'ye göre).

Devrilme bekçisi (20° yavaşla / 28° dur), ileri harita kapısı (100'de durur) ve sözleşmeler değişmez. `/mapping/traversability` anlamı aynı (0–99 maliyet, 100 geçilmez, −1 bilinmiyor). Yalnız seyir maliyeti; asla tarama ya da güvenlik beyanı değil.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-03 12:20). Koşu sonrası değişmez.

1. `test_sim_terrain_slopes` ×3, üçü de `PASSED`. Bu deneyin ölçütü (c): 25° platformuna hedef `SUCCEEDED`, hedefe ≤ 0.6 m. Aynı testteki (a), (b), (d) eskisi gibi; (e) EXP_NAV_002'nin.
2. `test_sim_terrain_mountain` ×3, üçü de `PASSED`, **eşikler değişmeden**: aracın altındaki gerçek eğim hiçbir an > 22° değil (`MAX_GT_SLOPE_DEG`; geçilmez eğim 27°'ye çıksa da gevşetilmedi), |roll|, |pitch| ≤ 28°, doruk ve dönüş ≤ 0.6 m. Bu, yan yamaç bandının dağdaki davranışı koruduğunu sınar.
3. Eğim testinde (c) koşusunda en büyük pitch ≤ 28° (bekçinin durma açısı); günlükten okunur.

Düşerse: ölçüt 2 düşerse bant tasarımı (maliyet/hale) yeniden ele alınır; sınır 27° kalır mı diye Oğuzhan'a sorulur. Ölçüt 1 düşerse sebep günlükten ayrılır (fizik, harita, kontrolcü).

## Ortam

- Experiment ID: EXP_TERRAIN_005
- Tarih: 2026-12-03
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Ana makine: doğrudan Ubuntu 22.04 + Humble (EXP_PLATFORM_001), `IKA_SIM_NATIVE=1 scripts/run_sim_repeats.sh`
- Kod: `feature/platform-gpu-native-humble`, commit koşu başında yazılır. Aynı anda tek Gazebo.
- EXP_NAV_002 ile aynı koşularda ölçülür (eğim testi ikisinin ölçütlerini ayrı ayrı içerir).

## Sonuçlar

### Deneme 1 (2026-12-03 12:15–12:23, `cbe2dc7`, sayılan seri durduruldu): FAILED

- `test_sim_terrain_slopes` koşu 1:
  - (a) 15° `SUCCEEDED` 0.22 m;
  - (b) dönüş `SUCCEEDED` 0.26 m;
  - **(c) 25° `ABORTED`**: araç rampa dibinde (19.28, 2.42) kaldı, hedefe 4.65 m, hiç tırmanmadı;
  - (e) EXP_NAV_002'nin ölçütü, geçti.
- Ölçüt 1 düştüğü için kalan seri durduruldu (aynı yerde düşecekti). Dağ koşuları yapılmadı.

Teşhis (sayılmadı, `~/ika_r18_runs/nav2/diag25a`; `MAP_PROJECTION_DEBUG_DIR` dökümü, canlı global maliyet haritası, planlayıcıya doğrudan sorgu):

1. Harita doğru. `/mapping/traversability`'de 25° rampanın orta hattında ölçülen eğim 25.2–25.7°, maliyet 99 (geçilebilir). Platform üstü aşağıdan görünmüyor (−1, planlanabilir). Global maliyet haritasında rampa serbest. `ComputePathToPose` (`GridBased`) rampa boyunca ve platform hedefine `SUCCEEDED`.
2. Aracı durduran **yakın alan 2B tarama dilimi** (`/sensors/lidar/scan`, zeminden 0.15–1.0 m, `scan_projection.yaml`).
   - Palet önü x 0.65 m'de rampaya değdiğinde, 25° rampa x 1.0 m'de 0.35 × tan 25° = 0.163 m yükseliyor: dilimin içinde. 20°'de 0.127 m (dışında), 15°'de 0.094 m.
   - `rover_vehicle` ön durdurma bölgesi (x ≤ 1.0 m, ≥ 3 nokta): "obstacle in front stop zone ... forward motion zeroed".
   - RPP çarpışma denetimi (yerel maliyet haritası tarama katmanı): "detected collision ahead!" ×136, "Controller patience exceeded" ×14.
   - Rampa yüzü 2B dilimde duvar gibi görünüyor. 2B dilim eğimi bilmiyor.
3. Sonuç: 25° tırmanmayı güvenlik zincirinin yakın alan girdisi engelliyor. Bu zincirde değişiklik Oğuzhan'ın onayını ister (yalnız harita değişikliği yetmez).

### Deneme 2: ön kayıt (2026-12-03 12:38, koşudan önce sabit)

Değişiklik (Oğuzhan onayı, 2026-12-03, güvenlik zinciri: "Eğimi tanıyan yakın alan"):

- `lidar_self_filter` (`ray_ground_filter.hpp`), 2B dilimden önce yakın alan zeminini ayıklıyor. Ray ground filter deseni:
  - her 1°'lik yönde 0.1 m'lik halkalarda araçtan dışa yürünür;
  - halkanın en alçak dönüşü, son zemin halkasından ve 0.4 m gerisinden en fazla 27° (+0.01 m) yükseliyorsa zemindir (alçalan hep zemin);
  - zeminin 0.06 m üstüne kadarki dönüşler dilimden çıkar, daha yüksekte duran her şey kalır;
  - 6 m içinde.
- Eğim sınırı `map_projection.yaml` `max_slope_deg`'den okunur, iki değer ayrışmaz.
- Düz zeminde dilim aynıdır: zeminin 0.06 m üstündeki noktalar zaten dilimin alt sınırının (0.15 m) altındaydı.
- 3B harita ham bulutu kullanır, etkilenmez.
- Birim testi `test_ray_ground_filter` (4/4):
  - 10–25° yüz dilimden çıkar;
  - 30/35/45° yüz kalır;
  - düz zemindeki kutu, rampa üstündeki kutu ve duvar kalır.

Ölçütler (hepsi; eşikler değişmez):

1. `test_sim_terrain_slopes` ×3 `PASSED`: (a) (b) (c) (d) (e) hepsi. (d) 30° teleopta platforma çıkmama ve bekçi açısı dahil.
2. `test_sim_terrain_mountain` ×3 `PASSED`, gerçek eğim ≤ 22° değişmeden.
3. Güvenlik zinciri gerilemesi ×1, her biri `PASSED`:
   - `test_sim_navigation` (kutudan kaçınma, komut zinciri);
   - `test_sim_terrain_negative` (çukur/hendek/uçuruma giriş 0);
   - `test_sim_survey` (engelli tarama);
   - `test_sim_terrain_rough` (pürüzlü zemin).
4. (c) koşularında `rover_vehicle` "obstacle in front stop zone" 25° rampa dibinde aracı kalıcı durdurmaz (günlükten).
