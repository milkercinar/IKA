# EXP_RELEASE_011 — `sim-v0.6` dördüncü aday kontrol listesi (kod `a41d161`)

## Deney Başlığı

**Geçmiş:**
- EXP_RELEASE_010 yalnız batarya G1 16/18 ve rampa sondası 11/12 ile düştü: araç plato erişim rampasının kenar bandında kaldı.
- Düzeltme EXP_NAV_075 ile bütün ölçütleri geçti ve `develop`'a alındı (`a41d161`, 2026-12-20 13:57):
  - rampa kenarı bandı geçilebilirlikte zemin sayılır (DECISIONS 2026-12-18; EXP_NAV_073);
  - temizlenen bant rampanın eğimini alır (EXP_NAV_074);
  - yolda sıkışan yaklaşma noktası yeniden seçilir (`rover_gateway`, EXP_NAV_075).

**EXP_RELEASE_010'dan sonra `develop`'a giren kod:** yalnız bu üç değişiklik. Değişen dosyalar `rover_navigation` (`terrain_hazards.py`, `map_projection.py`, `map_projection.yaml`, test) ve `rover_gateway` (`commands.py`, `telemetry_node.py`, testler).

**Kim ve hangi dayanakla:**
- İnsan sahibi Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas.
- **Terfi:** EXP_RELEASE_009 ekindeki sahip kararı geçerli (2026-12-17 06:45 ve 06:46): "sürüm başarılıysa maini ilerletebilirsin, benden izin bekleme"; "bir ölçüt bile düşerse, düzelene kadar devam et, düzelince de alabilirsin".
  - Liste bütün ölçütleri geçerse Oğuzhan Elmas `main`'i bu kayıt commit'ine (ya da sonuç commit'ine) hızlı ileri alır ve `sim-v0.6` etiketini koyar.
  - Bir ölçüt düşerse terfi yok; düzeltilip yeni listeyle tekrarlanır.
- Mod `SIMULATION_ONLY`. Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## Ön kayıt (koşudan önce sabit; zaman bu dosyanın commit'inden; sonra değişmez)

- **Aday:** bu kayıt commit'i. Kodu `a41d161` ile aynı; ondan sonra `develop`'a yalnız belge girdi. Betik commit karmasını `~/ika_r18_runs/v09/run.log`'a yazar.
- Ölçütler, sıra ve eşikler EXP_RELEASE_009/010 ile aynı:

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
- `~/ika_r18_runs/v09/run.sh <bu commit>`: `v08/run.sh` ile aynı, yalnız dizin ve satır öneki değişti. Ağaç `IKA-wt-lock`, tam derleme.
- Bitiş yalnız betiğin kendi satırlarıyla ya da süreç kimliğiyle beklenir.

## Sonuç

(koşudan sonra)
