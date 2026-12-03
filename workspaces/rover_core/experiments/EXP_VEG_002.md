# EXP_VEG_002 — Alçak ot: aşılabilir yüksekliğin altındaki otun içinden geçmek, tek ayar

## Deney Başlığı

Oğuzhan Elmas, 2026-12-03 akşam: "bir de şu ot meselesini çözmeye çalış internetten bununla alakalı şeyler bul. Yani mesela bir yere kadar ot varsa mesela 10 cm falan üzerinden geçebilsin ya da bir ayarı olsun."

### Kaynaklar (2026-12-03 akşam taraması)

- Yalnız geometriye bakan LiDAR haritası, ışının çarptığı her yeri geçilmez sayar; yüksek otun içinden geçemez:
  - WayFASTER ([arXiv 2402.00683](https://arxiv.org/pdf/2402.00683));
  - açık kaynak arazi yığını ([arXiv 2604.03096](https://arxiv.org/pdf/2604.03096)).
- Yaygın çözümler:
  - zemin ayırmayı ayarlayıp alçak örtüyü zemin saymak (Nav2 zemin tutarlılığı katmanı, [docs.nav2.org](https://docs.nav2.org/tutorials/docs/navigation2_with_ground_consistency_layer.html));
  - kamera sınıflandırıcıyla ot hücrelerini temizleyen bir maliyet katmanı (Sani, Sgorbissa, Carpin, ICRA 2024, [arXiv 2407.18535](https://arxiv.org/abs/2407.18535));
  - multispektral + LiDAR ile ezilebilir bitki / sert engel ayrımı ([arXiv 2410.03370](https://arxiv.org/abs/2410.03370)).
- Geometri istatistikleri:
  - dağınıklık ve geçirgenlik (CMU doğal arazi sınıflaması, [ri.cmu.edu](https://www.ri.cmu.edu/publications/natural-terrain-classification-using-three-dimensional-ladar-data-for-ground-robot-mobility));
  - yükseklik varyansı (Wurm vd., [ipb.uni-bonn.de](https://www.ipb.uni-bonn.de/wp-content/papercite-data/pdf/wurm13ras.pdf));
  - ayrıntılar `docs/15_research/VEGETATION_TRAVERSABILITY.md`.
- İlk ve en sağlam adım: tek bir **aşılabilir yükseklik**. Bunun altındaki ot, taş ve kesek, harita ve güvenlik zinciri için aynı anda zemindir. Daha yüksek ot için geçirgenlik (V1) ve kamera (R17) sonraki dilimlerdir.

### Bugünkü durum (değişiklikten önce)

Haritanın engel bandı zeminden 0.15 m'de başlıyor. 2B tarama dilimi (Nav2 tarama katmanı ve ön durdurma bölgesi) de düz zeminde 0.15 m'de başlıyor. Ancak ikisi ayrı dosyalarda, ayrı sayılar:

- `map_projection.yaml` `obstacle_min_height_m: 0.15`;
- `scan_projection.yaml` `min_height: 0.03`, `base_link`'e göre.

Biri değişip öteki değişmezse harita otu açar ama güvenlik zinciri durdurur (EXP_VEG_001 keşif 3/4).

## Değişiklik

1. **Tek ayar:** `map_projection.yaml` `obstacle_min_height_m` = aşılabilir yükseklik.
   - `scan_projection.launch.py` tarama diliminin alt sınırını bundan türetir (eksi `base_link` yüksekliği).
   - Bugünkü değer 0.15 m; davranış değişmez.
   - Ayar yükseltilirse (örn. 0.20) harita, Nav2 tarama katmanı ve ön durdurma bölgesi birlikte değişir.
   - Sim yer tutucusu. Gerçek değer gövde altı açıklığı ve ön modülün payıyla (CAD/ölçüm) gelir.
2. **Dünya `rough_terrain_v0.8`:** alçak ot şeridi `low_grass_field` (dünya x 140–154, y 71–77).
   - Sık ot: m²'de 10 öbek, öbek başına 10 yaprak, boy 0.05–0.12 m. Görsel; palet içinden geçer.
   - İçinde 3 sert kazık (yarıçap 1.5–3 cm, boy 0.4–0.8 m, çarpışmalı).
   - Dört yanı 0.6 m duvarla kapalı; hedefe tek yol otun içinden.
   - Mevcut nesnelerin hiçbiri değişmedi (SDF, şerit dışında bayt bayt aynı).
3. **Test `test_sim_terrain_low_grass.py`** (`lane_course`): kazık raporu yalnız şeridin kendi kazıklarını sayar.

## Hipotez ve kabul ölçütleri

Koşudan önce sabit (2026-12-03 21:55). Koşu sonrası değişmez.

`test_sim_terrain_low_grass` ×5, aşılabilir yükseklik 0.15 m (bugünkü değer). Her koşuda:

1. a) otun içinden hedefe ve b) geri başlangıca `SUCCEEDED`, gerçek konumla ≤ 0.6 m;
2. ot hücrelerinin en çok %5'i geçilmez (`max_false_lethal_share` 0.05);
3. gövde hiçbir kazığa değmez (`max_stake_contacts` 0).

Kabul: **≥ 4/5 `PASSED`**. Kazıkların haritada geçilmez görünüp görünmediği raporlanır.

Bilgi amaçlı (eşik değil): Z3 ot şeridi (`test_sim_terrain_grass`, 0.10–0.40 m) ×1, aşılabilir yükseklik 0.15'te.

**Mayın kuralı:** ot belirti gizleyebilir. Otun altındaki belirti görülmemiş zemin hiçbir zaman "güvenli / temiz / mayınsız" değildir. "Geçilebilir" yalnız hareket iznidir.

## Ortam

- Experiment ID: EXP_VEG_002
- Tarih: 2026-12-03 –
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas (gece boyunca onaysız çalışma talimatı, 2026-12-03 akşam)
- Makine: Ubuntu 22.04.5, yerli Humble, Gazebo Fortress; `IKA_SIM_NATIVE=1 scripts/run_sim_repeats.sh`.
- Fiziksel donanım: yok. Değerler simülasyon yer tutucusu.

## Sonuçlar

(koşudan sonra)
