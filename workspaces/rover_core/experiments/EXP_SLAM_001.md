# EXP_SLAM_001 — R6 core haritalama kabulü: GLIM LiDAR-inertial harita pozu ve 3B harita

## Deney Başlığı

MVP R6 core haritalama kabul deneyi. **Bu kayıt şimdilik LIO dilimini kapsar:** GLIM + `lio_map_bridge` ile `map -> odom`, `/localization/pose` ve `/mapping/points`. `/mapping/map` ve `/mapping/traversability` projeksiyonları sonraki R6 diliminde aynı kayda eklenecek; o zamana kadar R6 kabulü tamamlanmış değildir.

## Hipotez

Ağaçlık-kayalık sim açıklığında, ~12 m'lik dört yerinde dönüşlü kare rotada `/localization/pose` (`map`) poz değişimi Gazebo gerçek pozundan en fazla **0.20 m** konum ve **0.07 rad** yaw sapar; `/mapping/points` `map` frame'inde en az **1000** noktayla yayınlanır; `map -> odom`'un tek yayıncısı `lio_map_bridge`'dir. Eşikler koşudan önce `rover_bringup/test/test_sim_mapping.py` içinde sabitlendi.

## Ortam

Gazebo

- Experiment ID: EXP_SLAM_001
- Tarih/saat: 2026-11-04
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: `feature/autonomy-r6-lio-mapping`, `develop` `4078a7f` + R6 haritalama değişiklikleri (commit öncesi)
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b` (GLIM 1.2.2 CPU, GTSAM 4.3.0); `rover_navigation/config/glim/` + launch'ta türetilen LiDAR-IMU dönüşümü ve zemin bandı (0.225 m), `lidar_timing frame`, alt harita başına 5 anahtar kare; `local_ekf_v0.1`; `sim_sensors_v0.3`; `sandbox_v0.4`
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

- LIO dilimi: **PASSED** (önceden tanımlı eşiklerle). Tam R6 kabulü: **açık** (2D/2.5D projeksiyonları yok).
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
| Aynı koşularda `EXP_SLAM_002` (EKF) | 0.006 / 0.007 m, ≤ 0.0002 rad | R5 testi |

Ek gözlem (GUI, eşiksiz): 9.5 m karışık rotada (kavisli kısım dahil) harita pozu 0.005-0.006 m, EKF 0.32-0.34 m (palet kayması).

## Notlar

- İlk tam suit koşusunda (82 testte 1 hata) smoke testinin kapanış kontrolü Gazebo köprüsünün (`parameter_bridge`) kapanışta SIGABRT verdiğini gösterdi; smoke testi tek başına 3/3 ve ikinci tam suit 82/82 (1 atlanan, İlker'in model dosyası gerektiren testi) geçti. Kapanış yarışı GLIM'in kapanışta harita dökümüyle ilgili olabilir; izlenecek risk.
- Kare rota gerçek zaman oranı ~0.88'de koştu.

## Sonraki Aksiyon

- `/mapping/map` ve `/mapping/traversability` projeksiyonları; harita kaydetme/sürümleme; bu kayda eşikli 2D/2.5D ölçümleri.
- Tamamen açık alan ve rampa senaryoları; Jetson CUDA GLIM ölçümü (fiziksel donanım gelince).
