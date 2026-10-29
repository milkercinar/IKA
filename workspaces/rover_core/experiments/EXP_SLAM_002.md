# EXP_SLAM_002 — Local EKF vs Gazebo ground truth (MVP R5)

## Deney Başlığı

Lokal `robot_localization` EKF'nin (`odom -> base_link`) Gazebo L1 rover üzerinde kısa senaryolu sürüşte gerçek pozu izlemesi.

`EXP_SLAM_001` R6 haritalama için ayrılmıştır; bu kayıt lokalizasyon (SLAM/localization metrik ailesi) içindir.

## Hipotez

Palet odometrisi gövde hızları + IMU roll/pitch ve gövde açısal hızlarıyla beslenen EKF, düz zeminde ~1.9 m ileri, ~1.5 rad sola dönüş, ~1.4 m ileri senaryosunun sonunda Gazebo gerçek pozundan en fazla **0.25 m** konum ve **0.10 rad** yaw sapması gösterir. Eşikler koşudan önce sabitlendi (`rover_bringup/test/test_sim_localization.py`).

## Ortam

Gazebo

- Experiment ID: EXP_SLAM_002
- Tarih/saat: 2026-10-28
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: base `36a403b`, `feature/localization-r5-local-ekf`, R5 değişiklikleri commit öncesi (dirty)
- Container image / config: `ika-dev-sim:latest` 3e939f173857 (Jammy/Humble/Fortress 6.18, DART 6.13.2 contact-surface build, robot_localization 3.5.4); `rover_localization/config/local_ekf.yaml` (`local_ekf_v0.1`); `config/simulation/sensor_models.yaml` (`sim_sensors_v0.2`); `config/simulation/vehicle_model.yaml`
- World/environment: `ika_survey_field` düz zemin bölgesi, spawn (0, 0, yaw 0), headless, izole rastgele partition
- Dataset version (varsa): yok (canlı simülasyon)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none (host laptop NVIDIA RTX 5060 Laptop GPU yalnız render için)
- BOM revision: N/A
- CAD revision: N/A
- URDF/Xacro revision: R1 tracked Xacro + R3 sensors + R4 drive (`36a403b`)
- Digital-twin fidelity: L1
- Firmware/driver version: N/A
- As-built deviation: N/A

## Prosedür

1. `colcon test --packages-select rover_bringup --ctest-args -R test_sim_localization` (headless `sim.launch.py`).
2. Başlangıçta `/sim/ground_truth/odometry` (yalnız test) ve `/localization/odometry` pozları kaydedilir.
3. Final `/cmd_vel`'e test yayıncısıyla: 4.0 s 0.5 m/s ileri, 2.5 s 0.6 rad/s dönüş, 3.0 s 0.5 m/s ileri (sim zamanı); ardından 1.5 s bekleme.
4. Her iki kaynağın poz değişimi kendi başlangıç çerçevesinde hesaplanır; konum farkı ve yaw farkı eşiklerle karşılaştırılır.

## Sonuç

- PASSED (önceden tanımlı eşiklerle, 3 koşunun 3'ünde; tam test suiti 62/62 iki tekrar koşusunda yeşil). EKF, L1 simülasyonda gerçek pozu milimetre düzeyinde izledi.
- Bu sonuç fiziksel doğruluk iddiası değildir: L1 palet sürtünme/kayma değerleri yer tutucudur ve Gazebo odometrisi düz zeminde neredeyse kaymasızdır. Fiziksel rover'da ölçüm tekrarlanmalı.

## Ölçümler

| Metrik | Değer | Not |
| --- | --- | --- |
| Gerçek poz değişimi (x, y, yaw) | (1.480 m, 1.664 m, 1.884 rad) | Koşu 1, başlangıç çerçevesinde |
| EKF poz değişimi (x, y, yaw) | (1.475 m, 1.669 m, 1.884 rad) | Koşu 1 |
| Net yer değiştirme | 2.227 m | |
| Konum hatası | 0.007 m | eşik 0.25 m |
| Yaw hatası | 0.0001 rad | eşik 0.10 rad |
| Koşu 2 (tekrar suiti 1) | gerçek (1.479, 1.671, 1.878) / EKF (1.473, 1.676, 1.878); hata 0.008 m / 0.0003 rad | yer değiştirme 2.231 m |
| Koşu 3 (tekrar suiti 2) | gerçek (1.441, 1.646, 1.909) / EKF (1.435, 1.651, 1.909); hata 0.008 m / 0.0001 rad | yer değiştirme 2.188 m |

## Notlar

- Mutlak IMU yaw kullanılmadığı için uzun sürüşte yaw yavaşça kayabilir; bu senaryo kısa ve bunu ölçmüyor. Uzun süreli kayma `map -> odom` (R6) ile birlikte ölçülecek.
- Rampa/eğim, yüksek hız, ani dönüşlerde kayma ve sensör arızası (R12) bu deneyin kapsamı dışında.
- Ek gözlem (2026-10-29, eşiksiz, GUI sim, `localization_error_monitor.py`): 0.4 m/s + 0.3 rad/s kavisli sürüşte ~1.5 m sonunda konum farkı 0.11 m (EKF mesafeyi ~%7 eksik), yaw farkı < 0.5°. Neden: kavisli harekette simüle palet kayması palet odometrisine yansımıyor. Bu senaryonun eşikli tekrarı R6 ile birlikte yapılmalı.

## Sonraki Aksiyon

- R6: 3B haritalama ile `map -> odom`; uzun rota kayması `EXP_SLAM_001` kapsamında.
- Fiziksel IMU/encoder seçildiğinde aynı prosedür kontrollü bench/saha koşusunda.
