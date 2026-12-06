# `sim-v0.4` Sürüm Kontrol Listesi (simülasyon: sağlamlık, gerçekçi zemin, 25° eğim, hedefe ısrar)

Durum: **GEÇTİ, terfi edildi (2026-12-06)**. Kayıt: [EXP_RELEASE_005](../../workspaces/rover_core/experiments/EXP_RELEASE_005.md) deneme 4 (aday `5fb1a4c`).

- Oğuzhan'ın onayı (2026-12-06): "hepsi tamam devam et".
- `main` bu listeyi işaretleyen `develop` commit'ine hızlı ileri alındı; etiket `sim-v0.4`. Adaydan sonra yalnız belge ve kayıt commit'leri var, kod farkı yok.
- **Sürüm notu: açık riskler**
  - EXP_NAV_003 afallaması: ×10 parkurlarda 2 düşüş (eğim, dağ).
  - `test_sim_mapping` damga oynaklığı: 1/10.
  - Hendeğe en yakın geçiş 0.86 m; ölçüt 1.0 m değişmedi.
  - Dar geçit: 1.5 m "en iyi çaba"; güvenilir zarf 1.8 m (EXP_NAV_013, Oğuzhan kararı 2026-12-06).
  - Yalnız simülasyon; fiziksel araç doğrulanmadı.

Geçmiş:

- Deneme 1 ve 2 durduruldu.
- İki kök sebep düzeltildi: EXP_TERRAIN_006 ve EXP_TERRAIN_007 (+010, dik alan köşeleri). Bunlar ve gece işi `develop`'ta (`night/deliver-1`, `night/deliver-2`, ADR "2026-12-04 — Gece").
- Yeni aday ve deneme 3 Oğuzhan'ın gece ADR kararından sonra seçilir.
- Teslim hâli (`3b43038`) için tek koşuluk denetim (2026-12-04 07:26, sürüm koşusu değil): eğim, alçak ot, haritalama 3/3 `PASSED` (`~/ika_r18_runs/night/tdel`).
- Kapsama eklenecekler:
  - tek aşılabilir yükseklik ayarı ve alçak ot şeridi (`test_sim_terrain_low_grass`);
  - dünya v0.10;
  - `scan_container`.
- Negatif parkurda çukura en yakın `base_link` mesafesi raporlanır (gece bulgusu: köprü açıkken 0.60–0.99 m, kapalıyken 0.97–1.02 m, önce 1.08–1.38 m).

- Aday: `develop` `5b6217f` (deneme 2; deneme 1 `627be7e` eğim 8/10 ile düştü). Liste geçerse bu commit (ve yalnız kayıt commit'leri) `main`'e gider; etiket `sim-v0.4`.
- Sürüm kapsamı ve terfi kararı Oğuzhan'ındır (R18.7). Liste geçince ekip sonuçları getirir ve onay ister, sormadan terfi etmez.
- Kapsam: `SIMULATION_ONLY`.
  - Zemin, eğim, ot ve çakıl değerleri simülasyon yer tutucusudur.
  - Taranmış ya da belirti görülmemiş zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz; ot ve çakıl belirti gizleyebilir.

## Kapsam önerisi (`sim-v0.3` → `sim-v0.4`)

- **R18 sağlamlık:**
  - ROS 1.5.0: Nav2 `base_footprint`, GNSS ile GLIM kayma sınırı (ADR 2026-12-01);
  - GLIM dejenerasyon bekçisi, gövde süzgeci, yükseklik kaydı düzeltmeleri;
  - dünya v0.7: Z1 pürüz, Z2 çakıl, Z3 ot, Z4 kaygan, Z6 nesnesiz düzlük şeritleri.
- **R13 tarama dilimleri 2a–2c** (başka oturum): engel çevresinde şerit parçaları, bozulmada yeniden tarama, dedektör bekletme.
- **Platform:**
  - Ubuntu 22.04 + yerli Humble (ADR 2026-12-02);
  - CycloneDDS 8 MiB alım tamponu;
  - süreç başına tek OpenBLAS iş parçacığı.
- **Eğim ve navigasyon (ADR 2026-12-03):**
  - geçilmez eğim 27°, 18–27° pahalı bant;
  - yakın alan zemin ayırma;
  - operatör hedefinde en yakın ulaşılabilir noktaya ısrar;
  - ağ geçidinde başarısızlık nedeni kodları;
  - canlı 3B harita yayıncısı (MQTT 1.2.0'a kadar kapalı).

## 1. Ön koşullar

- [x] Birim testleri (`colcon test`, `rover_bringup` ve `rover_interfaces` hariç): 340 test, 0 hata (2026-12-03, `627be7e`); `5b6217f` yalnız `map_projection` değiştirdi, `rover_navigation` 50/50.
- [x] Yerel CI doğrulayıcıları 6/6 (aday commit).
- [ ] Sayılı koşular (bölüm 2–4) aday commit'te, yerli 22.04 + Humble'da (`IKA_SIM_NATIVE=1`).

## 2. Sağlamlık: her parkur ≥ 10 koşu, ≥ 9 geçme (R18 kabul ölçütü)

| Parkur | Test | Koşu | Eşik | Sonuç |
|---|---|---|---|---|
| P1 eğimler (25° tırmanış, 30°'de ısrarlı vazgeçiş) | `test_sim_terrain_slopes` | 10 | ≥ 9 | |
| P3 dağ | `test_sim_terrain_mountain` | 10 | ≥ 9 | |
| P4/P5 çukur, hendek, uçurum | `test_sim_terrain_negative` | 10 | ≥ 9 | |
| Z1/Z2 pürüz ve çakıl | `test_sim_terrain_rough` | 10 | ≥ 9 | |
| Z4 kaygan | `test_sim_terrain_slippery` | 10 | ≥ 9 | |
| Z6 nesnesiz düzlük | `test_sim_terrain_plain` | 10 | ≥ 9 | |
| Eşleme | `test_sim_mapping` | 10 | ≥ 9 | |
| LiDAR kaybı (tarama) | `test_sim_survey_lidar` | 10 | ≥ 9 | |
| Tam tarama | `test_sim_survey` | 3 | 3/3 | |

## 3. Tam kabul: her test ×1

| Grup | Testler | Eşik | Sonuç |
|---|---|---|---|
| `smoke` | smoke, sensors, drive, localization, mapping, freshness_interlock, navigation, colorized_points, detections | hepsi `PASSED` | |
| `survey` | survey, survey_faults, survey_localization, survey_lidar, survey_detector_silence, survey_battery, hazard | hepsi `PASSED` | |
| `gateway` | gateway_survey, gateway_stop, gateway_detections | hepsi `PASSED` | |
| broker ekleri | `test_sim_gateway_reconnect` (broker kesinti düzeneğiyle), `test_sim_ground_station_backend` | hepsi `PASSED` | |

## 4. Bilgi amaçlı (sürüm eşiği değil)

- `test_sim_terrain_grass` ×1: Z3 ot şeridi. Bilinen açık: güvenlik zinciri otu engel görüyor; Oğuzhan kararı (2026-12-03) gevşetilmez, çözüm R17 renkli 3B bulutla.
- `test_sim_terrain_tall_grass` koşulmaz (keşif, EXP_VEG_001).

## 5. Açık sınırlar (sürüm notuna yazılır)

- Gerçek tankın tırmanma/yan eğim sınırı ve gerçek LiDAR gürültüsü bilinmiyor. 27° ve yakın alan filtresi ayarları sim içindir.
- Ot: ~10 cm sık ot geçiliyor (tek ayar `obstacle_min_height_m`, EXP_VEG_002). Araç yüksek otun girişinde duruyor; ot/kazık ayrımı R17'de.
- "Afallama": şişirilmiş iz bir geçilmez hücreye değince Nav2 kurtarmaları bulunduğu pozda düşüyor (EXP_NAV_003); düzeltme adayı dalda.
- Uçurum altı hedefi (`test_sim_terrain_negative` c) inişe yol olmadığı için 905 s'de test tarafından iptal ediliyor; davranış `sim-v0.3`'ten beri aynı.
- Canlı 3B harita ve sebep etiketleri yer istasyonunda henüz gösterilmiyor (Zeynep, HANDOFF 2026-12-03; MQTT 1.2.0).
- Merdiven (P6), eğimli tarama (P9), yan eğim (P2), taşlık geçit (P8) otonom testleri yok.
- Sim sensörleri idealize (IMU, GNSS); GNSS füzyonu yalnız kayma sınırı.
