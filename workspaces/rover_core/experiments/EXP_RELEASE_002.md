# EXP_RELEASE_002 — `sim-v0.1` kontrol listesi: ikinci tam Gazebo kabul koşusu (düşük batarya, GLIM `NAIVE`, algılama kapısı dahil)

## Deney Başlığı

[SIM_V0_1_RELEASE_CHECKLIST.md](../../../docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md) 4. adım, EXP_RELEASE_001'den sonraki kod değişiklikleriyle yinelendi:

- `test_sim_detections` (R11 algılama kapısı) ve `test_sim_survey_battery` (R12 düşük batarya) eklendi;
- `sim.launch.py` algılama `PYTHONPATH` eklemesi kaldırıldı;
- GLIM `NAIVE` açılışı (EXP_SLAM_004), `test_sim_colorized_points` harita yön denetimi.

Bu kayıt terfi kararı değildir; aday commit ve terfi yalnız Oğuzhan'ındır.

## Hipotez

Her testin eşikleri kendi test dosyasında koşudan önce sabittir. Beklenti: `summary.md`'de 18 satırın hepsi `PASSED`.

## Ortam

Gazebo

- Experiment ID: EXP_RELEASE_002
- Tarih/saat: 2026-11-24 (konteyner 09:30Z başlangıç, ~9 300 s)
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `1eee0b7` (`feature/r15-drop-pythonpath`, `origin/develop` `dd38386` üstüne iki commit). Konteynere tar ile kopyalandı; `IKA_CANDIDATE_COMMIT=1eee0b7`.
- Container image / config: `ika-r8` (`ika-dev-sim`, eski imaj: onnxruntime yok), `colcon build --symlink-install`. Broker `eclipse-mosquitto:2.0.18`, kimlik doğrulamasız.
- World/environment: headless, izole partition.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

17/18 PASSED; tek düşüş kapanışta `ros_gz_bridge` çökmesi. Haritalama ölçütleri geçti, yinelemede 3/3 PASSED. Sonuç dosyası konteynerde `/tmp/naiveacc/20261124T093032Z/summary.md` (Git dışında).

| Test | Wall s | Öne çıkan değer |
|---|---|---|
| `test_sim_smoke`, `_sensors`, `_drive` | 17 / 23 / 36 | — |
| `test_sim_localization` (EXP_SLAM_002) | 46 | — |
| `test_sim_mapping` (EXP_SLAM_001) | 150 | ölçütler geçti (konum 0.009 m, yön 0.0005 rad); **kapanışta `parameter_bridge` SIGABRT** ("free(): corrupted unsorted chunks") |
| `test_freshness_interlock` | 24 | — |
| `test_sim_navigation` (EXP_NAV_001) | 167 | — |
| `test_sim_colorized_points` (EXP_COLOR_001, EXP_SLAM_004) | 94 | duruşta harita yön hatası +0.0000 … +0.0001 rad (153 bulut) |
| `test_sim_detections` (R11) | 16 | "onnxruntime yok" yolu |
| `test_sim_survey` (EXP_SURVEY_001/003) | 4 666 | box-large 2 244 s `partial` madde 7 (0.04 m² yalnız şüpheli bölgeden geçerek erişilebilir, girilmedi; testin kabul ettiği tek `partial`), pillar 988 s ve box-small 1 058 s `completed` |
| `test_sim_survey_faults` (EXP_SURVEY_004) | 600 | pencere 0.37 m, bozulmuş 0.32 m² |
| `test_sim_survey_localization` (EXP_SURVEY_005) | 630 | kayma 0.00 m, artış 0.00 m² |
| `test_sim_survey_lidar` (EXP_SURVEY_006) | 653 | LiDAR dönüşünden 30 s sonra poz hatası 0.020 m, sonda 0.009 m (EXP_RELEASE_001: 0.033 / 0.081 / 0.036; EXP_SURVEY_006 en çok 0.188) |
| `test_sim_survey_detector_silence` (EXP_SURVEY_007) | 629 | kayma 0.00 m |
| `test_sim_survey_battery` (EXP_SURVEY_008) | 160 | uyarı reddi; kritikte dönüş, sonda başlangıca 0.23 m |
| `test_sim_hazard` (EXP_HAZARD_001) | 637 | `partial` madde 7, bölge içinde gövde 0 |
| `test_sim_gateway_survey` (EXP_GATEWAY_001) | 639 | anomali hatası 0.13 m, en küçük aralık 0.98 s |
| `test_sim_gateway_stop` (EXP_GATEWAY_003) | 104 | 0.0 s'de `cancelled`, 2.8 s'de durdu, kayma 0.000 m |

- `test_sim_mapping` aynı kodla yinelendi: 3/3 PASSED, temiz kapanış, konum hatası 0.014 / 0.007 / 0.010 m. Elimdeki bütün kabul ve deneme günlüklerinde bu bellek hatası yalnız bu bir kez geçiyor. `parameter_bridge` hazır `ros_gz` paketidir (proje kodu değil). GLIM ayarıyla bağı görünmüyor: köprü yalnız Gazebo ile ROS arasında konu taşır, GLIM verisi almaz. Tekrar ederse kaynağı ayrıca izlenmeli.
- Normal koşularda (survey, hazard, faults, gateway_survey) "detector silent" 0.

İkinci tam koşu (aynı kod, `IKA_CANDIDATE_COMMIT=c78ba95` = `origin/develop`, 2026-11-24 16:03–18:38, konteyner `/tmp/naiveacc2/20261124T130346Z/summary.md`): **18/18 PASSED**, kapanış çökmesi yok.

- Harita yönü duruşta +0.0000…+0.0001 rad.
- LiDAR dönüşünden 30 s sonra poz hatası 0.009 m, sonda 0.030 m.
- Düşük batarya geri dönüşü başlangıca 0.23 m.
- Gateway anomali hatası 0.14 m.
- box-large yine `partial` madde 7 (2 331 s); pillar ve box-small `completed`. Bu, iki koşudur aynı. Düz alanda testin kabul ettiği madde 7 sonucudur, ama EXP_RELEASE_001'deki `completed`'dan farklıdır. Neden: bölge sınırına yakın 0.04 m²'lik zemin; GLIM yön düzeltmesiyle bölge konumu birkaç santim değişti (ölçülmedi, gözlem).

`sim-v0.1` aday önerisi: `c78ba95` (iki tam koşu: 17/18 + yinelemede 3/3, 18/18; suit dışı iki test geçti). Karar Oğuzhan'ındır.
- Suit dışı iki test aynı GLIM `NAIVE` koduyla ayrıca koşuldu (`origin/develop` `af404cf`, broker ile):
  - `test_sim_ground_station_backend` (EXP_GCS_001/002, `GS_BACKEND_SITE`): 4/4 OK. Belirti hatası 0.13 m, durdurma 0.1 s'de `cancelled`, 1.5 s'de durdu; git/eve dön varış 0.26 / 0.24 m; reddedilen 0.
  - `test_sim_gateway_reconnect` (EXP_GATEWAY_002, 20 s broker kesintisi): OK. Akışlar dönüşten 2.2 s sonra geri geldi, geçersiz 0, belirti hatası 0.13 m.
- Simülasyondur. Dedektör başarımı, güvenlik veya temizlik iddiası değildir.
