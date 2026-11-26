# EXP_RELEASE_001 — `sim-v0.1` kontrol listesi: ilk tam Gazebo kabul koşusu

## Deney Başlığı

[SIM_V0_1_RELEASE_CHECKLIST.md](../../../docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md) 4. adım: `scripts/run_sim_acceptance.sh all` ile bütün Gazebo senaryo kabul testleri tek komutla, sırayla, aynı konteynerde ve broker ile. Amaç sürüm adayı için tekrarlanabilir bir kanıt üretmek ve betiğin kendisini sınamaktır. Bu kayıt terfi kararı değildir; terfi yalnız Oğuzhan'ındır.

## Hipotez

Her testin eşikleri kendi test dosyasında koşudan önce sabittir ve bu koşu için değiştirilmedi. Beklenti: `summary.md`'de 16 satırın hepsi `PASSED`, betik çıkış kodu 0.

## Ortam

Gazebo

- Experiment ID: EXP_RELEASE_001
- Tarih/saat: 2026-11-24 (konteyner saati 2026-11-23T23:37Z – 2026-11-24T02:02Z)
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `e2c1ca1` (`feature/r12-lidar-loss`; çalışma kodu `origin/develop` `d5fdf94` ile aynı, aradaki commit'ler yalnız betik ve belge). Konteynere tar ile kopyalandı; `IKA_CANDIDATE_COMMIT=e2c1ca1` verildi.
- Container image / config: `ika-r8` (`ika-dev-sim`, Jammy/Humble/Fortress), `colcon build --symlink-install`. Broker `eclipse-mosquitto:2.0.18`, `--network container:ika-r8`, kimlik doğrulamasız.
- World/environment: headless, izole partition; her test kendi dünyasını açar.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED: 16/16, betik çıkışı 0, toplam 8 627 s duvar (~2 sa 24 dk). Sonuç dosyası konteynerde `/tmp/ika_acceptance/20261123T233758Z/summary.md` (Git dışında).

| Test | Wall s | Öne çıkan değer |
|---|---|---|
| `test_sim_smoke`, `test_sim_sensors`, `test_sim_drive` | 17 / 24 / 37 | — |
| `test_sim_localization` (EXP_SLAM_002) | 45 | — |
| `test_sim_mapping` (EXP_SLAM_001) | 152 | — |
| `test_freshness_interlock` | 23 | — |
| `test_sim_navigation` (EXP_NAV_001) | 149 | — |
| `test_sim_colorized_points` (EXP_COLOR_001) | 94 | — |
| `test_sim_survey` (EXP_SURVEY_001/003) | 4 256 | box-large 1 857 s, pillar 1 088 s, box-small 937 s; üçü de `completed` |
| `test_sim_survey_faults` (EXP_SURVEY_004) | 606 | pencere 0.37 m, bozulmuş 0.36 m² |
| `test_sim_survey_localization` (EXP_SURVEY_005) | 632 | 10 s sonra kayma 0.00 m, artış 0.00 m² |
| `test_sim_survey_lidar` (EXP_SURVEY_006) | 641 | kayma 0.00 m; poz hatası 0.033 / 0.081 / 0.036 m |
| `test_sim_survey_detector_silence` (EXP_SURVEY_007) | 635 | kayma 0.00 m, artış 0.00 m² |
| `test_sim_hazard` (EXP_HAZARD_001) | 651 | anomali hatası 0.17 m |
| `test_sim_gateway_survey` (EXP_GATEWAY_001) | 560 | anomali mesajı 38, en küçük aralık 1.00 s, hata 0.14 m |
| `test_sim_gateway_stop` (EXP_GATEWAY_003) | 105 | 0.1 s'de `cancelled`, 2.7 s'de durdu, 30 s kayma 0.000 m |

- Normal koşularda (survey, hazard, faults, gateway_survey) "detector silent" 0 kez geçti.
- `test_sim_gateway_reconnect` (EXP_GATEWAY_002) suitte değildir; host düzeneği gerekir ve bu koşuda koşulmadı. Son kaydı 2026-11-23 3/3 + r12o4.
- Betik sınaması: ilk konteyner denemesi hemen düştü (`set -u` altında colcon `setup.bash` tanımsız `COLCON_TRACE` okuyor). Kopyalanmış ağaçta eski bir `.git` olduğu için özet yanlış commit yazıyordu. İkisi de düzeltildi (`58caea5`), ardından duman paketi 8/8 ve bu tam koşu.
- Aynı oturumda birim testleri: `colcon test --packages-skip rover_bringup` 235 test, 0 hata, 2 atlandı (`rover_perception` tespit testi ONNX modeli ve veri setini ister, Git dışında).
- Sonraki kod commit'leri (ör. tarama hedef sayacı etiketi) bu kanıtın kapsamında değildir. Aday commit seçilince koşu yinelenir ya da fark Oğuzhan'ın kararıyla kabul edilir.
- Simülasyondur. Dedektör başarımı, güvenlik veya temizlik iddiası değildir.
