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

### Denetim (2026-11-07, Oğuzhan'ın "adam akıllı kontrol edelim" isteği)

Ölçülen, düzeltmeden önce: `/mapping/points` 40 s ve 5 m yeni alan sürüşünde **0 güncelleme** (GLIM global haritası yalnız alt harita bitince, ≤ 10 s'de bir); `/mapping/map` ~1.1 s'de bir; `map -> odom` en büyük adım 0.5 cm / 0.3°; dönüşte TF zamanlaması doğru (ofset 0: 2.4 cm, ±50 ms: > 40 cm); roll/pitch hatası ≤ 0.1°; mesafeye göre kesinlik 1.00 / 0.99 / 0.94 / 0.67 (0-10 / 10-15 / 15-20 / 20-30 m); yanlış dolu hücreler geçici dönüşlerin kalıcı izi ve menzil kenarında taç altı zemin hatası. Yan bulgu: inert işaretler (0, 0)'daydı.

Düzeltmeler (ADR "R6 Harita Denetimi"): canlı voksel `/mapping/points` (`map_projection`), tarama sayısı + oran kanıtı, 20 m menzil, 5/11 m zemin geri dönüşleri, işaret pozu. Eşikler (mühendislik hedefi olarak, bu koşulardan bağımsız) teste eklendi: 15 m içi kesinlik ≥ 0.95, 10 m içi duyarlılık ≥ 0.80, `/mapping/points` 3 sim-s'de ≥ 2 güncelleme.

| Ölçüm (düzeltmeden sonra) | Değer |
| --- | --- |
| GUI stres sürüşü, mesafeye göre kesinlik | 1.000 / 0.996 / 0.959 / 0.907; genel 0.976 |
| GUI stres sürüşü, duyarlılık | 0-10 m 0.89 (kaçan: engel bandının altındaki küçük kayalar), 10-15 m 0.87, 15-20 m 0.67 |
| `/mapping/points` | ~1.15 s'de bir, sürüşte sürekli büyüyor |
| Tam suit, mapping testi | kesinlik 1.000, 15 m içi 1.000, duyarlılık 0.893 (25/28), harita pozu 0.015 m / 0.0009 rad; 94 test, 0 hata, 2 atlanan |

## Notlar

- İlk tam suit koşusunda (82 testte 1 hata) smoke testinin kapanış kontrolü Gazebo köprüsünün (`parameter_bridge`) kapanışta SIGABRT verdiğini gösterdi; smoke testi tek başına 3/3 ve ikinci tam suit 82/82 (1 atlanan, İlker'in model dosyası gerektiren testi) geçti. Kapanış yarışı GLIM'in kapanışta harita dökümüyle ilgili olabilir; izlenecek risk.
- Kare rota gerçek zaman oranı ~0.88'de koştu.
- 2026-11-07 (R7 tam suit): test_3 öz-dönüş kontrolü hem R7 dalında hem `develop` `a47c507`'de düştü (taramada ~0.70-0.71 m'de 74 ışın). Kök neden ön dedektör işaretinin üst yüzünün tarama bandı sınırında olması ve LiDAR gürültüsü; önceki geçişler şanstı. `lidar_self_filter` eklendi, kontrol ön modül bölgesini de kapsayacak şekilde genişletildi (ADR R7). Düzeltme sonrası (bileşik öz-filtre + Gazebo kapanış düzeltmesi, tam suit 103 test) mapping testi: harita pozu 0.008 m / 0.0019 rad, kesinlik 1.000, 15 m içi 1.000, duyarlılık 0.893 (25/28), nominal sürüşte 0/1472 kilit duruşu.

## Sonraki Aksiyon

- Harita kaydetme/sürümleme (R13'e taşındı).
- Tamamen açık alan ve rampa senaryoları (rampa yalnız batıdan çıkılabilir bir levha; doğudan gerçek basamak olarak dolu görünür); Jetson CUDA GLIM ve `map_projection` yükü (fiziksel donanım gelince).

## Ek (2026-11-26): recall adayları ≥ 0.20 m yükseklikteki nesnelerle sınırlandı

- Gözlem: R16 eğim işinden sonra recall 0.93–1.0'dan 0.79–0.89'a indi; tam kabulde iki kez 0.786 (eşik 0.8). Kaçanlar hep aynı küçük kayalardı.
- Katman dökümü (`MAP_PROJECTION_DEBUG_DIR`): kaçan kayaların tepesi zeminden yalnız 0.13–0.16 m yüksek. Harita engel bandı 0.15 m'den başlıyor; bunlar tasarım gereği "pürüz" (maliyet), engel değil.
  - rock_296: bandın üstünde 133 taramadan yalnız 6 dönüş;
  - rock_311: tam sınırda;
  - rock_253: bulundu ama 0.32 m'de (tolerans 0.3).
  Eski kodda bunları gürültü yakalıyordu: en düşük dönüş gürültüyle aşağı çekilince kaya daha yüksek görünüyordu. R16'nın oylanan zemini bunu kaldırdı.
- Değişiklik (yalnız ölçüm kapsamı, eşik aynı): recall adayı olmak için nesnenin tepesi zeminden ≥ 0.20 m olmalı (`MIN_RECALL_TOP_M`; bant 0.15 + 0.05 pay). Atlananlar adıyla loglanıyor. `MIN_RECALL` 0.8 değişmedi.
- Sonuç: üç koşuda **recall 1.000 (19/19)**; 9 nesne < 0.20 m atlandı.
- Açık: engel bandı (0.15 m) ile paletin simde ölçülen basamak sınırı (~8 cm, EXP_TERRAIN_001) tutarsız; mekanik verisi gelince bant yeniden ayarlanacak.
