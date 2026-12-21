# EXP_RELEASE_012 — `sim-v0.6` beşinci aday kontrol listesi (kod `f1c0a7e`)

## Deney Başlığı

**Geçmiş:**
- EXP_RELEASE_011 `test_sim_mapping` 0/10 ve `slopes` 8/10 ile düştü (`7919685`).
- EXP_NAV_076 haritalamayı düzeltti (5/5), ama `slopes` 8/10 kaldı (30° yanındaki koridorda sıkışma).
- EXP_NAV_077 yalnız hendek zarfında düştü (her kurtarma turunda geri kaçış). EXP_NAV_078 (ilerlemesiz tekrar yok) `slopes` 8/10 ile düştü.
- EXP_NAV_079 bütün ölçütleri geçti ve `develop`'a alındı (`f1c0a7e`, commit 08:37, push 09:28). Getirdikleri:
  - kenar bandı yalnız komşusuyla ≤ 0.2 m farklı hücrelerde temizlenir; temizlenen bant `/mapping/map`'te de zemin (DECISIONS 2026-12-18 eki);
  - kayıtlı tarama ölçülen yüksekliğinde yazılır (`anchor_write_aligned`);
  - geri kaçış reddedilince 0.3 m ileri kaçış (DECISIONS 2026-12-20 "İleri Kaçış");
  - kaçış, araç son kaçıştan beri ilerlemediyse tekrarlanmaz ve hareketsiz biter (eki);
  - yeni kaplanan hücre yalnız merkezi ayak izi çokgenindeyse kaçışı keser (ikinci ek).

**EXP_RELEASE_011'den sonra `develop`'a giren kod:** yalnız bu değişiklikler. Değişen dosyalar `rover_navigation`: `terrain_hazards.py`, `map_projection.py`, `map_projection.yaml`, `escape_back_up.cpp`, `escape_check.hpp`, `behavior_plugins.xml`, `nav2_simulation.yaml`, iki operatör ağacı ve testler.

**Kim ve hangi dayanakla:**
- İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- **Terfi:** EXP_RELEASE_009 ekindeki sahip kararı geçerli (2026-12-17 06:45 ve 06:46): "sürüm başarılıysa maini ilerletebilirsin, benden izin bekleme"; "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin".
  - Liste bütün ölçütleri geçerse Oğuzhan Elmas `main`'i bu kayıt commit'ine (ya da sonuç commit'ine) hızlı ileri alır ve `sim-v0.6` etiketini koyar.
  - Bir ölçüt düşerse terfi yok; düzeltilip yeni listeyle tekrarlanır.
- Mod `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (koşudan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- **Aday:** bu kayıt commit'i. Kodu `f1c0a7e` ile aynı; ondan sonra `develop`'a yalnız belge girdi. Betik commit karmasını `~/ika_r18_runs/v10/run.log`'a yazar.
- Ölçütler, sıra ve eşikler EXP_RELEASE_009/010/011 ile aynı:

**Sürüm ölçütleri:**
1. ×10 parkurlar, her biri **≥ 9/10 `PASSED`**:
   - `test_sim_terrain_slopes`, `test_sim_terrain_mountain`, `test_sim_terrain_negative`;
   - `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_terrain_plain`;
   - `test_sim_mapping`, `test_sim_survey_lidar`.
2. `test_sim_survey`, toplam 3 koşu (biri tam kabulde): **3/3**.
3. Tam kabul ×1, 20 satırın her biri `PASSED`; ayrıca `test_sim_ground_station_backend` `PASSED`.
4. **Altyapı kuralı:** test adımına gelmeden açılışta düşen koşu en fazla 2 kez yeniden koşulur; sebebi kayda yazılır.
5. **Batarya görevi ×3 (E) ve rampa sondası (R):**
   - G1 ≥ 17/18;
   - G2 9/9;
   - G3: çukur ≥ 0.92 m, hendek ≥ 0.81 m, `max_drop_1s` < 0.3 m;
   - L1: medyan ≤ 0.20 m, p95 ≤ 0.45 m;
   - R: 12/12 ve eve dönüş.
6. **B ölçütleri:**
   - `test_sim_terrain_ditch` ×3, zarf kuralıyla ≥ 2/3 (`nat010/tools/ditch_envelope.sh`);
   - `test_sim_terrain_hazard_approach` ×5 ≥ 4/5;
   - `test_sim_ramp_over` ×2 2/2.

**Bilgi (eşik değil):**
- `grass` ×1, `nav_escape` ×2;
- doğal araziler ×1 (`hills`, `mountain`, `rocky`, `gullies`);
- taramada "collision ahead" sayısı.

**Sıra:** EXP_RELEASE_009 ile aynı (aşama 1 parkurlar ×10 → 2 tam kabul → 3 çukur/LiDAR kaybı/tarama/ot/hendek/yaklaşma/rampa üstü/kaçış → 4 GS → 5 batarya + rampa → 6 doğal).

**Ortam:**
- Ubuntu 22.04.5, yerli Humble, `IKA_SIM_NATIVE=1`, `ROS_LOCALHOST_ONLY=1`, `IGN_IP=GZ_IP=127.0.0.1` (bütün aşamalar).
- `~/ika_r18_runs/v10/run.sh <bu commit>`: `v09/run.sh` ile aynı, yalnız dizin ve satır öneki değişti. Ağaç `IKA-wt-lock`, tam derleme.
- Bitiş yalnız betiğin kendi satırlarıyla ya da süreç kimliğiyle beklenir.

## Sonuç

**Geçti — bütün ölçütler.** Aday `7416268` (kod `f1c0a7e`), `~/ika_r18_runs/v10`, 09:29–18:50. Altyapı yeniden koşusu gerekmedi. Ön kayıttaki sahip kararı gereği `main` bu sonuç commit'ine hızlı ileri alındı ve `sim-v0.6` etiketi kondu.

1. **×10 parkurlar** (aşama 1, 09:29–12:58; `survey_lidar` aşama 3):
   - 10/10: `mapping`, `mountain`, `plain`, `rough`, `slippery`, `negative`, `survey_lidar`.
   - `slopes` 9/10. Koşu 1'de e) 3.76 m'de geçti, ama d) 30° etek hedefi durum 6 ile düştü: araç 30° ile 35° platformları arasındaki koridordan çıkamadı (EXP_NAV_076 koşu 9 türü).
2. **`test_sim_survey`** 3/3 (aşama 2'de 1, aşama 3'te 2). "collision ahead" 18 / 17 / 13.
3. **Tam kabul** (aşama 2, 12:58–14:00): 20/20 `PASSED`. `test_sim_ground_station_backend` `PASSED` (aşama 4, 17:14).
4. **Batarya ×3 + rampa** (aşama 5, 17:14–18:36):
   - G1 18/18, G2 9/9, G3 ve L1 geçti (L1 medyan 0.10–0.11 m, p95 0.24–0.25 m).
   - R 12/12 + eve dönüş.
   - Betikler `BATTERY_DONE`'dan sonra kapanışta çekirdek döktü (EXP_NAV_077/079'da da); sonuç satırları tam.
5. **B** (aşama 3, 14:00–17:10):
   - `ditch` zarfı 3/3: x−137 = 7.66 / 7.65 / 7.65, |y−44| ≤ 0.14.
   - `hazard_approach` 4/5. Koşu 5'te `s_south_of_pit` durum 6 ile düştü: hedefe 3.14 m, 27 s; son turda kaçış "not repeated".
   - `ramp_over` 2/2.

**Bilgi (eşik değil):**
- `grass` 1/1, `nav_escape` 2/2.
- Doğal araziler 0/4 (`hills`, `mountain`, `rocky`, `gullies`; 18:37–18:50).

**Açık riskler (sonraki iş):**
- `slopes` e) için 30° kuzeydoğu köşesinde 4.9 m'de kalma (EXP_NAV_076/078/079'da birer kez) ve koridor sıkışması (bu listede koşu 1).
- `hazard_approach` güney hedefinde erken vazgeçme.
- Doğal arazi hedefleri.
