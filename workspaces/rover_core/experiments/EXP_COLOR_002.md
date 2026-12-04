# EXP_COLOR_002 — R17: yarım küre renklendirme, renk sahası (kapsama, doğruluk, kalibrasyon, renk eşitleme)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-04: "3b lidar renklendirmek için olan testlerin hepsini test et. Bütün bir yarım küre lidarı renklendirebilen sistemi bul."

Üç sim kamera düzeni (`docs/15_research/r17_camera_layouts.yaml`: A 7, B 5, C 4 birim; yer tutucu) Gazebo'daki **renk sahasında** (`r17_color_yard.py`) çekilir. Sahada 16 bilinen renkli nesne ve gri zemin, durağan tank gövdesi ve direk var. Ardından `rover_colorization` ile ölçülür. Simülasyon dışında bir şey kanıtlamaz (`SIMULATION_ONLY`). Renk görünüştür, zemin güvenliği hakkında hiçbir şey söylemez.

## Hipotez (koşudan önce sabitlendi, 2026-12-04 16:45; sonra değişmez)

Koşu sayısı: **1 çekim** (durağan sahne; Gazebo görüntüsü belirlenimli). Altyapı hatasında (Gazebo açılmaz, görüntü gelmez) bir kez yeniden çekilir ve kayda yazılır.

1. **Çekim tam:** `scan.npy` içinde ≥ 10 000 sonlu nokta; 18/18 görüntü var ve hiçbiri tek düze değil (piksel std > 5).
2. **Gerçek kalibrasyonla, `tümü` bölgesi (ön kameralar):** her düzende doğruluk ≥ %95. Kapsama: A ≥ %90, B ve C ≥ %75. Bölgesel değerler yazılır, eşikleri yok.
3. **Yakın nesne (≤ 1.5 m, paralaks):** her düzende doğruluk ≥ %90.
4. **Kalibrasyon düzeltmesi (2°'lik bozulmadan, yalnız dönme):** kamera başına açı hatasının ortancası ≤ 0.5°. Her kamerada sonrası < öncesi. Düzeltilmiş kalibrasyonla `tümü` doğruluğu ≥ gerçek kalibrasyon doğruluğu − 3 puan.
5. **Renk eşitleme (`r17_balance_eval.py`, kanal başına ±%20 rastgele kazanç, seed 1):** her düzende eşitleme sonrası dikiş hatası ≤ orijinal dikiş hatası + 2.0 (0–255). Bağıl kazanç hatası en çok %3.
6. **Arayüz (`hemicolor_gui.py`):** 2°'lik bozuk veri setiyle açılır. Üç sekmenin ekran görüntüsü alınır. Otomatik ince ayar istisnasız çalışır.

Yalnız yazılan, eşiği olmayan değerler: ≥ 2 kamera örtüşmesi, 1°/2° bozuk doğruluk, işlem süreleri.

## Ortam

Gazebo

- Experiment ID: EXP_COLOR_002
- Tarih/saat: 2026-12-04 (gece)
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r17-camera-coverage` (koşu anındaki commit `chain30.log`'da)
- World/environment: `r17_color_yard` (üretilir), Gazebo Fortress 6, headless, izole partition, ROS_DOMAIN_ID 87
- Komut: `~/ika_r18_runs/night/chain30.sh` (çıktılar `~/ika_r18_runs/r17/`)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1 (kameralar ideal iğne deliği; balıkgözü 5 yüzden sentezlenir, çünkü Fortress'te geniş açılı kamera yok)

## Sonuç

### Çekim aracının kusurları (ölçüm yapılmadı)

- 16:46: `r17_run_yard.sh` `set -u` altında ROS ortam dosyasını yükleyemedi (`AMENT_TRACE_SETUP_FILES: unbound variable`); Gazebo hiç açılmadı.
- 17:01: 18/18 görüntü geldi, LiDAR taraması gelmedi. Fortress'te `gpu_lidar` bulutu `<topic>/points` konusuna yayınlar; sahada konu `/r17/lidar/points` yazıldığı için bulut `/r17/lidar/points/points`'e gitti (tankta doğru: `/ika/lidar` → `/ika/lidar/points`). Konu `/r17/lidar` yapıldı.
- İki durumda da araç veri üretemedi, hiçbir ölçü alınmadı. Bu yüzden ön kayıttaki "altyapı hatasında bir kez yeniden çekim" hakkı sayılmadı. Düzeltilmiş araçla ilk geçerli çekim `yard2`'dir (`chain32`). Eşikler değişmedi.

@@R@@
