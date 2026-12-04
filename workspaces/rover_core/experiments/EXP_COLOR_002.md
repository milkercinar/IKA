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

### Deneme 2 sonucu (`yard3`, 2026-12-04 18:07, commit `7a63f4b`) — **geçmedi**

Çekim: 18/18 görüntü, tarama 96 × 900, 67 533 sonlu nokta; en düşük görüntü std 42.7.

| Düzen | tümü: kapsama / doğruluk (maskeli) | maskesiz doğruluk | yakın zemin ≤ 4 m | yukarı ≥ 30° | yakın nesne ≤ 1.5 m | ≥ 2 kamera | 1° / 2° bozuk | 2°'den düzeltme sonrası |
|---|---|---|---|---|---|---|---|---|
| A | %99 / **%92** | %92 | %99 / %91 | %98 / %80 | %100 / %100 | %65 | %90 / %87 | %80 |
| B | %91 / **%93** | %93 | %82 / %92 | %90 / %81 | %100 / %100 | %71 | %92 / %86 | %86 |
| C | %91 / **%93** | %93 | %81 / %90 | %90 / %81 | %100 / %100 | %65 | %89 / %85 | %93 |

Kalibrasyon düzeltmesi (2° → sonrası, maskeli):
- A: ring_up 0.25, ring_down 1.34 (maskesiz 2.78), ring_left 0.29, ring_right 0.28, corner_left **3.90**, corner_right **2.60**. Ortanca 0.82°.
- B: fish_left 0.17, fish_right 0.40, corner_left **3.16**, corner_right **2.46**. Ortanca 1.43°.
- C: fish_left 0.17, fish_right 0.40, front 0.32. Ortanca 0.32°.

Renk eşitleme (±%20, seed 1): dikiş hatası her düzende 0.33 (orijinal 0.0, bozuk 19–25). Bağlı kameralarda kazanç hatası en çok A %0.50, B %0.39, C %0.24. Arka kamera her düzende "gözlenemez" (ortak noktası yok).

Arayüz: 2°'lik bozuk B veri setiyle açıldı; eşleştirme, otomatik ince ayar, 360° ve renkli bulut ekran görüntüleri alındı (`gui3_B.png_*`). Hata yok.

Ölçütler:
1. Çekim tam: tuttu.
2. Kapsama tuttu. Doğruluk ≥ %95 **tutmadı** (%92–93).
3. Yakın nesne: tuttu (%100).
4. Düzeltme: C tuttu; A ve B **tutmadı** (köşe kameraları kötüleşti; A'da doğruluk 12, B'de 7 puan düştü).
5. Renk eşitleme: tuttu (dikiş 0.33 ≤ 2.0; kazanç ≤ %0.5).
6. Arayüz: tuttu.

Değişikliklerin etkisi (aynı çekim):
- Toprak zemin: yakın zemin doğruluğu %62–65 → %90–92. Zemin artık beyaz nesnelerle karışmıyor; C'de zemin hatası 13 486 noktada 52.
- Gövde maskesi: doğruluğa etkisi ≤ 0.1 puan; `ring_down` düzeltmesini 2.78° → 1.34° iyileştirdi.
- Bağlı kümede kazanç: ölçüt 5'i geçirdi.

Tanı (keşif, aynı çekim, C düzeni; sayılar A'da benzer):
- **Aynı renkli nesneler (test tasarımı):** sahada 16 nesne 8 renkte. Ölçü her noktanın *kendi nesnesinin* ortanca rengine en yakın çıkmasını istiyor; aynı renkte iki nesne varsa biri kaçınılmaz olarak "yanlış" sayılır. `beam_high` (turuncu) 1 646 noktanın hepsi `box_right_near`'a (turuncu), `pole_right` (beyaz) 417 noktanın hepsi `canopy`'ye (beyaz) gidiyor. "Yukarı ≥ 30°" bölgesinin düşüklüğü tamamen `beam_high`'dan.
- **Döşeme kenarı (test tasarımı):** gerçek sınıf kutusunun 4 cm toleransı, döşemenin çevresindeki zemin noktalarını da "döşeme" sayıyor. Döşemelerin 4 cm dış bandında yanlış oranı %90–97; 6 cm'den içeride `tile_left/right/far`'da yanlış ~0. `tile_front`'un içinde kalan 332 yanlış gri (95) ve kanopinin gölgesinde.
- Renk bazında birleştirilmiş doğruluk (sonradan hesap, eşik için kullanılmaz): C %96.3.
- **Köşe kameralarında düzeltme:** yöntem zayıflığı, deneme 1'deki tanı geçerli.

### Deneme 3 (koşudan önce sabit, 2026-12-04 ~18:45)

Çekim: yeni çekim yok; `yard3` kullanılır (Gazebo görüntüsü belirlenimli, ölçüt 1 deneme 2'de tuttu). Değişiklikler ölçüt başına tektir:

1. **Ölçü tanımı (ölçüt 2 ve 3):** `r17_evaluate.py --metric colour`.
   - Doğruluk, noktanın *doğru renkte* boyanmasıdır; aynı renkteki nesneler tek sınıftır.
   - Bir nesnenin tolerans kutusu içinde kalıp tam taban izinin dışındaki zemin düzlemi noktaları belirsizdir ve dışarıda bırakılır.
   - Eski nesne-sınıfı değeri de yazılır.
   - Neden: deneme 2 tanısı; aynı renkli nesneler ve döşeme kenarı bandı.
2. **Yöntem (ölçüt 4):** `--rig-refine` (`calibrate.refine_rig`).
   - Önce her kamera kenar hizalamasıyla düzeltilir.
   - Kenar en küçüğü keskin olanlar (`edge_quality ≥ 0.06`) dayanak olur.
   - Diğerleri, dayanakların paylaşılan noktalara verdiği renklere göre fotometrik olarak düzeltilir (yalnız dönme).
   - **Açık uyarı:** 0.06 eşiği ve yöntem, deneme 2'nin bu çekimi ve tohum 7 üzerinde keşifle bulundu. Bu yüzden aşağıdaki genelleme koşulları da ölçüttür.

Eşikler (değişmedi; ölçüt 4 genişletildi):
- Ölçüt 2–3: önceki eşikler (`tümü` doğruluk ≥ %95, kapsama A ≥ %90 / B, C ≥ %75; yakın nesne ≥ %90), yeni ölçüyle.
- Ölçüt 4, **üç kümenin hepsinde**, her düzende:
  - kamera başına açı hatası ortancası ≤ 0.5°;
  - her kamerada sonrası < öncesi.
- Ölçüt 4'ün kümeleri:
  - (a) `yard3`, tohum 7 (önceki);
  - (b) `yard3`, tohum 1–5 (yeni bozulma eksenleri);
  - (c) **ayrı sahne**: R17 sürüş kayıtlarının (`drive2_<düzen>`, `ika_survey_field`) araç dururken alınan ilk taraması ve en yakın görüntüleri, tohum 7 ve 1–5.
- Ölçüt 4c'nin doğruluk koşulu (düzeltilmiş doğruluk ≥ gerçek − 3 puan) yalnız (a)'da değerlendirilir. Sürüş sahnesinde nesne doğruluk ölçüsü yok.
- Ölçüt 5: değişmedi; deneme 2 sonucu geçerli.
- Ölçüt 6: değişmedi, yeniden koşulur. Arayüze "tüm düzeni ayarla" düğmesi eklenir; o da istisnasız çalışmalı.
- Koşu sayısı: her küme bir kez (belirlenimli hesap).

@@R@@
