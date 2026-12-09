# EXP_NAV_030: Yaşlandırılmış zemin oylaması + negatif tehlike payı 0.4 m

## Deney Başlığı

EXP_NAV_029 (yaşlandırılmış zemin oylaması) alınmadı.
- Çukur koşu 1'de hendek 0.74 m'ye indi (eşik ≥ 0.81).
- Eski oylama, konum kaymasından gelen yayılmayla negatif kenarları kazara ~0.1 m genişletiyordu (düzeltmeden sonraki `develop` en düşük hendek değeri 0.85 m). Aday bu yayılmayı kaldırınca açık pay (0.2 m = bir hücre) tek başına kaldı.

Bu aday payı açıkça bir hücre artırıyor: 0.2 → 0.4 m.
- Pay hücre merkezleri arasındaki uzaklıkla ölçülüyor: 0.3 m yalnız köşegenleri eklerdi, düz kenarda değişiklik olmazdı.
- Sahibin seçtiği tasarım (2026-12-08, "yalnız çukur kenarına pay": yalnız negatif tehlikelerin, yani çukur, hendek ve uçurum basamağı/gölgesinin çevresine pay) aynen kalıyor. Kaya ve kutu aralıkları etkilenmiyor; yalnız değer değişiyor.

**Keşif (ön kayıttan önce, ölçüte sayılmaz):**
- `~/ika_r18_runs/nav030/explore`, 08:21–08:37, çukur ×2: çukur 1.25 / 1.31 m, hendek 1.01 / 1.04 m, `c_below_cliff` 2/2.
- Görev seti run4 (`auto1209`, 08:37–08:58):
  - B1, B2, B4a, B4b ulaştı; B3, B5, B6 güvenle reddedildi; çukur ≥ 1.09 m, hendek ≥ 1.35 m.
  - **B7 ve eve dönüş düştü.** Sebep adaydan bağımsız: B5 (çukur ortası hedefi) aracı çukurun doğu kenarına, burnu güneye bakacak biçimde (5.02, −5.41) bıraktı. Dolgulu dönüş alanı çukur payına değdi; kapı her dönüşü kesti, Nav2 `spin` zaman aşımıyla düştü. `backup` aracı çukura paralel kuzeye taşıdı, uzaklaştırmadı. 6 deneme 70 s'de bitti.
  - Aynı kilit `develop` eşdeğeri run2'de de oldu. Ayrı aday: EXP_NAV_031.
  - Platoda kenarlar yine kısmen çift çizgi: aday yalnız 6 m içinde yeniden görülen hücreleri düzeltiyor.
  - Rampa koridoru (ortanca) 1.8 / 1.8 / 2.2 m (`develop` run2 1.6 / 1.6 / 2.0, yalnız EXP_NAV_029 run3 2.0 / 2.0 / 2.2).
  - "Haritadan − gerçek çukur mesafesi" en büyük +0.48 m, ama çukura ~2.9 m uzaktayken; çukur henüz tam görülmemişti. Bu kayıt ölçüsü bundan sonra yalnız gerçek mesafe < 1.5 m iken okunur.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-09.
- Dayanak: "bilhassa otonominin iyi çalışması gerekiyor ... benden onay bekleme" (~04:56). Pay tasarımı sahibin 2026-12-08 seçimi.
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.
- Güvenlik zinciri gevşetilmez: pay artıyor; basamak, gölge ve engel kuralları aynı.

## Değişiklik

**Dal:** `feature/map-recency-margin` = `origin/develop` (`da67e33`, EXP_NAV_028 dahil) + EXP_NAV_029 aday kodu + `map_projection.yaml` içinde `negative_hazard_margin_m: 0.4`.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-09 09:00 — commit `3143405`; sonra değişmez)

**Standart liste ve eşikler EXP_LOC_006 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0; `c_below_cliff` en az 2/5 başarılı.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı.

**Ek, görev seti ×2 (EXP_NAV_029 ile aynı; keşif run4 sayılmaz):**
- **G1′:** "ulaş" görevleri B1, B2, B4a, B4b (2 koşuda 8) ≥ 7/8.
  - B7 ve eve dönüş B5'in bıraktığı çukur yanı kilidine bağlı; bu aday onu hedeflemiyor (EXP_NAV_031). Sonuçları yazılır, ölçüte sayılmaz.
  - EXP_NAV_029'daki G1 tanımından bu sapma, bu adayın verisi görülmeden, run4 keşfindeki kilit teşhisiyle yapıldı.
- **G2:** "güvenle reddet" görevleri (B3, B5, B6) 6/6 başarısız biter, düşme yok.
- **G3:** 18 görevin tümünde çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m.
- **Kayıt (eşik değil):** konum hatası; haritadan − gerçek çukur mesafesi (gerçek < 1.5 m iken); rampa koridoru; B7 ve eve dönüş.

**Erken durdurma:** çukur ×5'te bir eşik düşerse kalan liste durdurulur.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/nav030/chain.sh`, `IKA-wt-pits`.
- Görev seti `~/ika_r18_runs/auto1209` (`WT=IKA-wt-pits`).
- Bir anda tek Gazebo.
