# EXP_SLAM_003 — GLIM fizibilitesi: öne yatık Airy 96 aday LiDAR ile LiDAR-inertial odometri (MVP R6)

## Deney Başlığı

GLIM 1.2.2 (CPU) LiDAR-inertial odometrisinin, Airy 96 aday profiliyle öne yatık (pitch +90°) monte edilmiş sim LiDAR ve sim IMU ile Gazebo gerçek pozunu izleyip izleyemediğinin ve hangi ön işleme ayarının gerektiğinin keşfi.

**Durum: keşif/teşhis, eşiksiz.** Bu bir kabul deneyi değildir; R6 kabulü `EXP_SLAM_001` ile yapılacaktır. Ayarlar geçici `/tmp` yapılandırmasıyla denendi, repoya entegre edilmedi.

## Hipotez

GLIM, LiDAR-IMU dönüşümü doğru verildiğinde bu montajda palet kaymasından etkilenen lokal EKF'den daha doğru odometri verir. Ön denemelerde ortaya çıkan dönüş bastırma, montaj geometrisinden kaynaklanan zemin deseniyle ilgilidir.

## Ortam

Gazebo

- Experiment ID: EXP_SLAM_003
- Tarih/saat: 2026-11-04
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: `feature/autonomy-r6-lio-mapping`; ilk dilim `0281cc0`, arazi dilimi commit öncesi (dirty)
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b` (GLIM 1.2.2, gtsam_points 1.2.2, GTSAM 4.3.0, CPU); `sandbox_v0.4`; `sim_sensors_v0.3`; GLIM varsayılan config + CPU modülleri, özel frame adları (`glim_*`), `/tf:=/glim_private/tf`, `T_lidar_imu = [0.361, 0, -0.55, 0, -0.707107, 0, 0.707107]`, `downsample_resolution 0.25`, `distance_near_thresh 0.3`, `num_threads 4`
- World/environment: `ika_survey_field`; denemeler A-I'da `terrain_relief_v0.1` görsel mikro-rölyef ve 12 kaya; ilk üç ön deneme düz zeminde. GUI sim, NVIDIA GPU.
- Dataset version (varsa): yok (canlı simülasyon)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- BOM revision: N/A (Airy 96 yalnız aday datasheet profili)
- CAD revision: N/A
- URDF/Xacro revision: as-is zarf + Airy aday montajı (`0281cc0`)
- Digital-twin fidelity: L1 (zarf as-is, LiDAR aday datasheet)
- Firmware/driver version: N/A
- As-built deviation: N/A

## Prosedür

1. GUI sim açık; GLIM `glim_rosnode` `/sensors/lidar/points` ve `/sensors/imu/data` ile başlatılır (rover duruyorken).
2. Her deneme öncesi rover Gazebo `set_pose` ile orijine alınır ve GLIM yeniden başlatılır.
3. Test betiği doğrudan `/cmd_vel` (yalnız test) ile: 2 s bekle, 6 s 0.5 m/s ileri, 2.6 s 0.6 rad/s yerinde dönüş, 5 s ileri, 9 s 0.4 m/s + 0.3 rad/s kavis, 4 s 0.5 m/s - 0.4 rad/s, 2 s bekle (~9.5 m).
4. `/glim_ros/odom`, `/localization/odometry` ve test-only `/sim/ground_truth/odometry` kendi başlangıç çerçevelerinde karşılaştırılır (`EXP_SLAM_002` yöntemi).

## Sonuç

- GLIM her zaman kendi `map -> odom -> base` TF'ini yayınlar; özel frame adları ve özel TF topic'i ile kanonik ağaçtan yalıtılabilir.
- Gazebo bulutu nokta başı zaman içermez; `global_shutter_lidar: true` gerekir (gerçek Airy'de `rslidar_sdk` zaman damgası verdiği için false olmalı).
- LiDAR-IMU dönüşümü doğrudur: zemin bandı çıkarıldığında GLIM tüm rotayı santim düzeyinde izledi.
- **Ana bulgu:** Öne yatık yarımküre montajında zemin noktaları (görünür zemin parçasının sensöre sabit düz sınırı ve dikey eksene göre simetrik olmayan tarama eğrileri) yerinde dönüşü bastırır. Görsel rölyef, IMU güveni, yakın eşik, kaba voxel, gövde kırpma ve zemin seyreltme bunu çözmedi; zemin bandını eşleştirmeden tamamen çıkarmak çözdü.
- Risk: Görüşte zemin dışında yapı olmayan tamamen açık düz alanda GLIM yalnız IMU'ya kalır; lokal EKF (palet + IMU) bu durumda sağlam kaldı. Entegrasyon sağlık kapısı gerektirir.

## Ölçümler

Bitişteki konum/yaw hatası (yerinde dönüş sonrası hata parantez içinde). EKF aynı rotada her denemede 0.33-0.36 m / < 1.3° (kavisli kısımdaki palet kayması).

| Deneme | Ayar | GLIM bitiş hatası | Dönüş sonrası |
| --- | --- | --- | --- |
| Ön 1 (düz zemin) | varsayılan, sahte nokta zamanları | 5.67 m / -160° | 0.66 m / -67.5° |
| Ön 2 (düz zemin) | + `global_shutter_lidar` | 5.57 m / -161° | 1.55 m / -58° (rover engele takıldı, tur temiz değil) |
| Ön 3 (düz zemin) | + gövde kırpma kutusu (`imu` frame) | 5.33 m / -165° | 0.69 m / -66° |
| Ön 4 (düz zemin) | zemin bandı tamamen çıkarıldı | 0.057 m / +0.5° | 0.018 m / -2.7° |
| Arazi | gövde kırpma (önerilen gerçekçi temel) | 4.87 m / -126° | 1.49 m / -31.5° |
| A | + IMU gürültüsü 0.02 / 0.002 | 5.37 m / +163° | 0.95 m / -18.8° |
| B | yakın eşik 1.0 m | 4.90 m / -129° | 1.92 m / -34.8° |
| C | A + B | 5.46 m / +168° | 1.19 m / -18.7° |
| D | voxel 0.5 m, k=20 | 5.21 m / -165° | 0.57 m / -66.8° |
| E | D + A | 5.06 m / +151° | 0.55 m / -23.9° |
| F | gövde kutusu zeminin altına (ayak izi) | 5.02 m / -128° | 1.22 m / -33.2° |
| H | zemin bandı %5'e seyreltildi | 6.67 m / -110° | 0.61 m / +4.0° |
| H2 | zemin bandı %15 | 5.60 m / -60° | 0.17 m / -5.0° (sonra açık alanda ıraksadı) |
| **I** | **zemin bandı çıkarıldı (`imu` z ≤ 0.0, zeminden ~0.225 m)** | **0.031 m / +0.95°** | 0.001 m / -4.4° (rota boyunca maks. 0.29 m) |

### Ek: ağaçlık-kayalık açıklık (`terrain_v0.2`)

Aynı rota ve yöntem; dünya 162 ağaç, 90 çalı, 140 kaya ile. Sim gerçek zaman oranı ~0.88 (LiDAR sim zamanında 10 Hz).

| Deneme | Ayar | GLIM bitiş hatası | Rota boyunca maks. | EKF bitiş |
| --- | --- | --- | --- | --- |
| J | yalnız gövde kırpma (zemin dahil) | 0.004 m / 0.00° | 0.069 m / 4.1° | 0.323 m |
| K | zemin bandı çıkarıldı | 0.005 m / 0.04° | 0.082 m / 3.9° | 0.326 m |

Sonuç: Yapı yoğun ortamda zemin noktaları zararsız; seyrek/açık ortamda (önceki denemeler) zarar veriyor. Zemin bandı kırpması iki ortamda da çalıştığı için varsayılan olarak önerilir.

## Notlar

- Zemin bandı kırpması `imu` frame'inde olduğu için araçla birlikte eğilir; rampa gibi önde yükselen yüzeyler yapı olarak kalır. 22 cm'den alçak taşlar eşleştirmede kullanılmaz; harita/geçilebilirlik için ayrı tutulmalıdır.
- Sim zemin rölyefi görseldir, fizik zemini düzdür. Kayalar seyrek; gerçek alanda yapı yoğunluğu farklı olabilir.
- Gerçek Airy'nin tarama deseni, hareket bozulması ve dahili IMU'su modellenmedi.

## Sonraki Aksiyon

- R6 haritalama ADR'si: GLIM zemin bandı kırpmasıyla, EKF `odom -> base_link` sahibi kalır, GLIM sağlık kapısı ve `map -> odom` adaptörü, ROS contract 1.4.0.
- Entegrasyondan sonra eşikli `EXP_SLAM_001`; tamamen açık alan senaryosu ayrıca ölçülmeli.
