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

(koşudan sonra)
