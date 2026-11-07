# EXP_SLAM_001 — R6 core haritalama kabulü: GLIM LiDAR-inertial harita pozu ve 3B harita

## Deney Başlığı

MVP R6 core haritalama kabul deneyi: GLIM + `lio_map_bridge` (`map -> odom`, `/localization/pose`, `/mapping/points`; 2026-11-04 LIO dilimi) ve `map_projection` (`/mapping/map`, `/mapping/traversability`; 2026-11-07 projeksiyon dilimi).

## Hipotez

Ağaçlık-kayalık sim açıklığında, ~12 m'lik dört yerinde dönüşlü kare rotada `/localization/pose` (`map`) poz değişimi Gazebo gerçek pozundan en fazla **0.20 m** konum ve **0.07 rad** yaw sapar; `/mapping/points` `map` frame'inde en az **1000** noktayla yayınlanır; `map -> odom`'un tek yayıncısı `lio_map_bridge`'dir. Projeksiyon (2026-11-07): başlangıç pozlarıyla dünyaya hizalanan `/mapping/map`'te dolu hücrelerin en az **%85**'i gerçek bir çarpışma nesnesinin **0.5 m** yakınındadır; `obstacle_box_large` en az **5** dolu hücreyle görülür; başlangıcın 2 m çevresinde gözlenen hücrelerin en az **%90**'ı boş, boşların en az %90'ı **< 50** maliyetlidir; dolu hücreler geçilebilirlikte 100'dür; taramada araç zarfı içinde dönüş yoktur. Eşikler koşudan önce `rover_bringup/test/test_sim_mapping.py` içinde sabitlendi.

## Ortam

Gazebo

- Experiment ID: EXP_SLAM_001
- Tarih/saat: 2026-11-04 (LIO dilimi), 2026-11-07 (projeksiyon dilimi)
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: LIO dilimi `feature/autonomy-r6-lio-mapping` (`26ba4de`); projeksiyon dilimi `feature/autonomy-r6-map-projection` (`develop` `9fbbecb` + değişiklikler, commit öncesi)
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b` (GLIM 1.2.2 CPU, GTSAM 4.3.0); `rover_navigation/config/glim/` + launch'ta türetilen LiDAR-IMU dönüşümü ve zemin bandı (0.225 m), `lidar_timing frame`, alt harita başına 5 anahtar kare; `local_ekf_v0.1`; `sim_sensors_v0.3`; `sandbox_v0.4` (LIO dilimi) / `sandbox_v0.5` (projeksiyon dilimi: LiDAR x 0.68, kamera mast üstü); `config/map_projection.yaml`
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole rastgele partition
- Dataset version (varsa): yok (canlı simülasyon)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- BOM revision: N/A (Airy 96 aday datasheet profili)
- CAD revision: N/A
- URDF/Xacro revision: as-is zarf + Airy aday montajı
- Digital-twin fidelity: L1
- Firmware/driver version: N/A
- As-built deviation: N/A

## Prosedür

1. `colcon test --packages-select rover_bringup --ctest-args -R test_sim_mapping` (headless `sim.launch.py`).
2. `/tf`'te `map -> odom`, `/localization/pose`, `/sensors/lidar/scan` ve test-only `/sim/ground_truth/odometry` beklenir; yayıncı ve frame sözleşmesi doğrulanır.
3. Test yayıncısıyla `/cmd_vel`: dört kez 6 s 0.5 m/s ileri, araya üç kez 3 s 0.55 rad/s yerinde dönüş (sim zamanı); 2 s bekleme.
4. Harita pozu ve gerçek poz kendi başlangıç çerçevelerinde karşılaştırılır; ardından `/mapping/points` en fazla 120 s beklenir.

## Sonuç

- LIO dilimi: **PASSED**. Projeksiyon dilimi: **PASSED**. R6 haritalama kabulü: **PASSED** (önceden tanımlı eşiklerle, simülasyonda).
- Projeksiyon geliştirmesi sırasında GUI'de LiDAR'ın kendi gövde üstünü/kamerasını gördüğü bulundu (öz-dönüş, taramada kalıcı sahte engel); montaj varsayımı düzeltildi ve teste öz-dönüş regresyon kontrolü eklendi (ADR 2026-11-07).
- Bu, fiziksel doğruluk iddiası değildir: Airy 96 aday profili ve sim IMU idealdir; gerçek nokta zamanları, hareket bozulması ve gerçek arazi modellenmedi.

## Ölçümler

| Metrik | Değer | Not |
| --- | --- | --- |
| Gerçek poz değişimi (x, y, yaw) | (1.664 m, -0.869 m, -0.912 rad) | koşu 1, başlangıç çerçevesinde |
| Harita pozu değişimi | (1.653 m, -0.863 m, -0.913 rad) | koşu 1 |
| Konum hatası | **0.013 m** | eşik 0.20 m |
| Yaw hatası | **0.0010 rad** | eşik 0.07 rad |
| `map -> odom` yayıncısı | yalnız `lio_map_bridge`; `/tf` = {`robot_state_publisher`, `local_ekf`, `lio_map_bridge`} | GLIM TF yalnız `/glim_ros/tf` |
| `/mapping/points` | `map`, > 1000 nokta | GLIM global harita güncellemesiyle |
| Koşu 2 (ikinci tam suit) | gerçek (1.552, -0.915, -0.917) / harita (1.540, -0.909, -0.917); hata **0.013 m / 0.0004 rad** | 82 test, 0 hata |
| Koşu 3 (`sandbox_v0.5`, tam suit 94 test, 0 hata) | harita pozu hatası **0.011 m / 0.0013 rad** | LIO |
| Projeksiyon koşu 1 (yalnız mapping testi) | dolu 2751, kesinlik **0.954**, kutu 16 hücre, başlangıç boş 1.000, düşük maliyet 1.000 | eşikler 0.85 / 5 / 0.90 / 0.90 |
| Projeksiyon koşu 2 (tam suit) | dolu 2735, kesinlik **0.956**, kutu 12 hücre, başlangıç boş 1.000, düşük maliyet 1.000 | taramada zarf içi dönüş 0 |
| Aynı koşularda `EXP_SLAM_002` (EKF) | 0.006 / 0.007 m, ≤ 0.0003 rad | R5 testi |

Ek gözlem (GUI, eşiksiz): 9.5 m karışık rotada (kavisli kısım dahil) harita pozu 0.005-0.006 m, EKF 0.32-0.34 m (palet kayması). Uzun turda (4 × 4 m + 103° dönüş) harita dünyaya göre ~0.034 rad yaw kaydı; bu nedenle projeksiyon karşılaştırması başlangıç pozlarıyla hizalanır ve kayma ölçülen hatanın içinde kalır. Hesaplama (GUI, 16 çekirdek, sürüşte): GLIM ~%177 CPU / 300 MB, `map_projection` ~%51 / 98 MB, `lio_map_bridge` ~%30 / 52 MB.

## Notlar

- İlk tam suit koşusunda (82 testte 1 hata) smoke testinin kapanış kontrolü Gazebo köprüsünün (`parameter_bridge`) kapanışta SIGABRT verdiğini gösterdi; smoke testi tek başına 3/3 ve ikinci tam suit 82/82 (1 atlanan, İlker'in model dosyası gerektiren testi) geçti. Kapanış yarışı GLIM'in kapanışta harita dökümüyle ilgili olabilir; izlenecek risk.
- Kare rota gerçek zaman oranı ~0.88'de koştu.

## Sonraki Aksiyon

- Harita kaydetme/sürümleme (R13'e taşındı).
- Tamamen açık alan ve rampa senaryoları (rampa yalnız batıdan çıkılabilir bir levha; doğudan gerçek basamak olarak dolu görünür); Jetson CUDA GLIM ve `map_projection` yükü (fiziksel donanım gelince).
