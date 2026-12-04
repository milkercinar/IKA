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

### Deneme 1 (`yard2`, 2026-12-04 17:07, commit `43f1926`) — **geçmedi**

Çekim: 18/18 görüntü, tarama 96 × 900, 67 533 sonlu nokta; en düşük görüntü std 34.

| Düzen | Ön kamera | tümü: kapsama / doğruluk | yakın zemin ≤ 4 m | yakın nesne ≤ 1.5 m | ≥ 2 kamera | 2°'den düzeltme sonrası doğruluk |
|---|---|---|---|---|---|---|
| A | 6 | %99 / **%82** | %99 / %62 | %100 / %100 | %65 | %68 |
| B | 4 | %91 / **%84** | %82 / %65 | %100 / %100 | %71 | %75 |
| C | 3 | %91 / **%84** | %81 / %64 | %100 / %100 | %65 | %83 |

Kalibrasyon düzeltmesi (2° → sonrası):
- A: ring_up 0.25, ring_down **2.78**, ring_left 0.30, ring_right 0.28, corner_left **3.90**, corner_right **2.85**.
- B: fish_left 0.17, fish_right 0.38, corner_left **3.21**, corner_right **3.21**.
- C: fish_left 0.17, fish_right 0.38, front 0.22.

Renk eşitleme (±%20): dikiş hatası A 19.67 → 0.33, B 25.0 → 0.33, C 21.33 → 0.33 (orijinal 0.0). Kazanç hatası en çok: A %11.4, B %7.6, C **%25.9**.

Arayüz: 2°'lik bozuk A veri setiyle açıldı. Eşleştirme, otomatik ince ayar, 360° ve renkli bulut ekran görüntüleri alındı (`gui2_A.png_*`).

Ölçütler:
1. Çekim tam: tuttu.
2. Kapsama tuttu (A %99, B/C %91). Doğruluk ≥ %95 **tutmadı** (%82–84).
3. Yakın nesne doğruluğu tuttu (%100).
4. Kalibrasyon düzeltmesi **tutmadı**: A ve B'de ortanca > 0.5° ve bazı kameralar kötüleşti. C tuttu (hepsi < 0.4°).
5. Dikiş hatası tuttu. Kazanç hatası **tutmadı**.
6. Arayüz tuttu.

Tanı (keşif, aynı çekim üzerinde):
- **Doğruluk:** yanlışların çoğu yakın zemin (0–1.5 m: A'da doğruluk %31, C'de %13; 1.5–8 m: %96–100). Bu noktaların hepsi "beyaz nesne" sınıfına gidiyor. Gri zemin (110) ışık altında ~190 görünüyor ve beyaz nesnelerle renkçe ayırt edilemiyor. Yanlış boyanan zeminin ortanca rengi (191) zeminin kendi ortancasına eşit: renk doğru yere konmuş, ölçütün sınıflandırması karışıyor. **Test tasarımı kusuru.**
- **Kazanç hatası:** arka kameranın ön kameralarla ortak noktası yok, kazancı veriden gözlenemiyor. Ölçüm, gözlenemeyen kamerayı da ortalamaya kattığı için bağlı kameralara da kayma bindirdi. Bağlı kameralar üzerinden hesaplanınca hata A %0.47, C %0.24.
- **Kalibrasyon düzeltmesi:**
  - Tankın gövdesinin görüntüdeki kenarları LiDAR'da yok. Gövde maskesiyle `ring_down` 2.78° → 1.34°'ye indi.
  - Köşe kameralarında maliyetin en küçüğü gerçek konumda değil (`corner_left`: gerçek 13.86, bulunan 14.4'ten düşük değerler gerçekten uzakta).
  - Ufukta uzak zeminin seyrekleştiği yerde sahte "dönüş yok" kenarları görülüyor.
  - 12 m kenar sınırı bazı kameraları düzeltti (B sol köşe 0.17°), bazılarını bozdu (A sağ köşe 9.5°). Halkalar arası kenarlar düz zeminde sahte kenarla doldu ve kötüleştirdi. İkisi de benimsenmedi.
  - Sonuç: otomatik ince ayar LiDAR'a yakın ve çok kenar gören kameralarda güvenilir (0.17–0.38°), alçak köşe kameralarında değil. Onlar için arayüzdeki elle ayar ana yol. Gelecek: çok taramalı kenar biriktirme ya da NID tabanlı yöntem (koide3).

### Deneme 2 (koşudan önce sabit, 2026-12-04 ~17:25)

Değişiklikler (açıkça birden çok; her birinin etkisi ayrı yazılır):
1. **Test geçerliliği:** saha zemini gri yerine toprak kahvesi (110, 85, 55). Nesne renkleri ve yerleşim aynı.
2. **Yöntem:** renklendirme ve kalibrasyon düzeltmesi **gövde maskesiyle** (`r17_evaluate.py --body-mask`; saha gövdesi `yard.yaml`'dan).
3. **Ölçü tanımı:** kazanç hatası ortak noktayla bağlı kameralar üzerinden hesaplanır. Bağsız kamera (arka) "gözlenemez" diye ayrıca yazılır.

Eşikler ve koşu sayısı aynı (Hipotez 1–6; 1 çekim). Ayrıca aynı çekim maskesiz de değerlendirilir ve yazılır (eşiksiz; maskenin etkisini ayırmak için).

@@R@@
