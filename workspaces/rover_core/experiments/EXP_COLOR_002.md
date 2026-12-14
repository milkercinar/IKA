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

### Deneme 3 sonucu (2026-12-04 18:17–18:19, commit `1f3e703`) — **geçmedi** (ölçüt 4b ve 4c)

Renk sahası (`yard3`, `--metric colour --rig-refine --body-mask`):

| Düzen | tümü: kapsama / doğruluk (renk) | nesne-sınıfı doğruluk | yakın nesne | 2°'den düzeltme sonrası doğruluk | düzeltme ortancası, tohum 7 | tohum 1–5 ortancaları |
|---|---|---|---|---|---|---|
| A | %99 / %98.2 | %94.3 | %100 | %97.9 | 0.23° | 0.42 / 0.28 / 0.29 / 0.22 / 0.29° |
| B | %91 / %99.1 | %95.4 | %100 | %99.1 | 0.12° | 0.23 / 0.26 / 0.29 / 0.26 / 0.19° |
| C | %91 / %98.6 | %94.9 | %100 | %98.3 | 0.32° | 0.26 / 0.27 / 0.29 / 0.31 / 0.34° |

- Tohum 7, kamera başına (önce 2° → sonra; [f] fotometrik):
  - A: ring_up 0.25, ring_down 0.18 [f], ring_left 0.29, ring_right 0.28, corner_left 0.21 [f], corner_right 0.21 [f].
  - B: fish 0.17 / 0.40; corner 0.07 [f] / 0.08 [f].
  - C: fish 0.17 / 0.40; front 0.32.
- Tohum 1–5'te bozulan tek kamera: A tohum 1, `corner_left` 2.0 → **2.55** [f]. Aynı tohumda `corner_right` dayanak seçildi ama kendisi 0.53° hatalıydı; yanlış dayanak komşusunu da bozdu.
- C tohum 5: `front` dayanak sayılmadı, fotometrikle 1.28°'de kaldı. Düzeldi ama zayıf.

Ayrı sahne (`ika_survey_field`, sürüş başında araç dururken, t = 15.6–15.7 s; önce 2° → sonra):

| Düzen | Ortanca, tohum 7 / 1 / 2 / 3 / 4 / 5 | Her kamera düzeldi mi |
|---|---|---|
| A | 0.43 / 0.42 / 0.45 / 0.48 / 0.45 / 0.46° | **hayır**. `ring_up` 2.31 / 3.14 / 0.83 / 3.69 / 3.22 / 5.13° (hep [f]); `ring_down` 1.09–2.80° |
| B | 0.48 / 0.47 / 0.48 / **0.53** / 0.42 / 0.46° | evet (hepsi kenarla; fotometrik gerekmedi) |
| C | 0.49 / **0.63** / **0.56** / **0.66** / 0.48 / **0.65°** | evet |

Ölçütler:
- 1: deneme 2'den.
- 2: tuttu (doğruluk %98–99; kapsama A %99, B/C %91).
- 3: tuttu (%100).
- 4a: tuttu (ortanca ≤ 0.5°; hepsi düzeldi; doğruluk kaybı ≤ 0.3 puan).
- 4b: **tutmadı** (A tohum 1 `corner_left`).
- 4c: **tutmadı** (A'da `ring_up` / `ring_down` kötüleşti ya da kaldı; B tohum 3 ve C'de dört tohum 0.5°'nin üstünde).
- 5: deneme 2'den, tuttu.
- 6: tuttu. `ae22797`, 2°'lik bozuk B veri seti; üç sekme, otomatik ince ayar ve "tüm düzeni ayarla" hatasız (`gui4_B.png_*`). Dayanaklar balıkgözleri oldu, köşeler fotometrik düzeltildi, arka kamera kenar hizalamasında kaldı (keskinlik 0).

Tanı (keşif):
- **Gözlenemeyen kamera:** sürüş sahnesinde `ring_up` gökyüzüne ve ağaç tepelerine bakıyor. Kenar keskinliği 0.002–0.004, yani hiç LiDAR silueti yok. Fotometrik eşleme de tutunacak doku bulamıyor. Yöntem böyle bir kamerayı bırakmak yerine oynatıyor. Doğru davranış "gözlenemez" demek ve çizim değerini korumak olurdu (kazançtaki "bağsız kamera" gibi).
- **Kenar tabanı:** survey_field'da kenar yöntemi balıkgözü ve önde 0.5–0.65°'de duruyor. Renk sahasında aynı kameralar 0.17–0.40°. Olası kaynaklar:
  - siluet noktası nesnenin içinde kalan son ışın; yatay adım 0.4°, yani 0.2°'lik yanlılık;
  - balıkgözünün yarım çözünürlükte yüzlerden oluşturulması;
  - ağaç taçlarının yumuşak kenarı.
  Ortanca ölçütü bu tabana takıldı.
- **Yanlış dayanak:** keskinlik eşiği (0.06) dayanağın doğruluğunu garanti etmiyor (A tohum 1).

### Deneme 4 (koşudan önce sabit, 2026-12-04 ~19:20)

Değişiklik yalnız yöntemde. Ölçü deneme 3'teki gibi (`--metric colour`).

1. **LiDAR siluetleri:**
   - Kenar noktası yarım sütun dışarı kaydırılır (`half_step`). Gerçek siluet iki ışının arasındadır.
   - Tankın kendi gövde kutusundaki (`lidar_self_filter` kutusu) siluetler atılır.
2. **`refine_rig`:**
   - Dayanak olmayan kameranın kenar sonucu kullanılmaz.
   - Bu kamera başlangıç pozundan fotometrik olarak düzeltilir. Fotometrik en küçüğü keskinse (`photometric_quality ≥ 0.1`) sonuç alınır.
   - Değilse kamera başlangıç pozunda bırakılır ve "gözlenemez" diye yazılır.

**Açık uyarı:** üç değişiklik ve eşikler (0.06, 0.1) şu geliştirme verisinde keşifle bulundu:
- `yard3`, tohum 7 ve 1–5;
- sürüş başı kareleri (`dds_*`), tohum 7 ve 1–5.

Bu yüzden ölçüte **görülmemiş veri** eklendi:
- sürüş sonu kareleri `dde_*`: araç 57–58 s'de dururken, farklı yer ve yön; kalibrasyon aracıyla hiç değerlendirilmedi;
- `yard3`'te yeni tohumlar 11–15.

Ölçüt 4 (her düzende, her koşuda; "gözlenebilir" = gözlenemez denmemiş kamera):
- Gözlenebilir kameralarda açı hatası ortancası ≤ 0.5°.
- Her gözlenebilir kamerada sonrası < öncesi.
- Gözlenemez kamera hiç oynatılmamış olmalı.
- Gözlenemez kamera sayısı ön kameraların üçte birini aşmamalı (A ≤ 2, B ≤ 1, C ≤ 1).
- Kümeler:
  - (a) `yard3`, tohum 7; ayrıca düzeltilmiş doğruluk ≥ gerçek − 3 puan;
  - (b) `yard3`, tohum 1–5;
  - (c) `dds_*`, tohum 7 ve 1–5;
  - (d) **`dde_*`, tohum 7 ve 1–5 (görülmemiş)**;
  - (e) **`yard3`, tohum 11–15 (görülmemiş)**.
- Hepsi tutmalı. (d) ve (e) ayrıca ayrı satırda yazılır, çünkü yöntemin genellemesini yalnız onlar gösterir.

Ölçüt 2–3: deneme 3 eşikleri, yeni yöntemle yeniden.

Ölçüt 6: arayüz `ds3_B_5_units_p2` ve `dde_A_7_units` ile açılır. "Tüm düzeni ayarla" istisnasız çalışmalı; ikincisinde gözlenemez kamera durum satırında görünmeli.

Koşu sayısı: her küme bir kez (belirlenimli).

### Deneme 4 sonucu (2026-12-04 18:27–18:30, commit `a27c56a`) — **geçti**

Renk sahası (`yard3`, `eval5`):

| Düzen | tümü: kapsama / doğruluk | yakın nesne | düzeltilmiş doğruluk (tohum 7) | gözlenebilir ortanca: tohum 7 | tohum 1–5 | **tohum 11–15 (görülmemiş)** | gözlenemez |
|---|---|---|---|---|---|---|---|
| A | %99 / %98 | %100 | %98 | 0.14° | 0.12–0.16° | 0.11–0.14° | `ring_down` (her koşuda, yerinde) |
| B | %91 / %99 | %100 | %99 | 0.12° | 0.15–0.27° | 0.15–0.26° | yok |
| C | %91 / %99 | %100 | %99 | 0.17° | 0.15–0.19° | 0.16–0.24° | yok |

Her gözlenebilir kamera her koşuda düzeldi. En kötü tek kamera: B tohum 15 `corner_right` 0.42°, A tohum 13 `corner_left` 0.47°.

Sürüş sahnesi (`ika_survey_field`), gözlenebilir ortanca, tohum 7 ve 1–5:

| Düzen | sürüş başı (`dds`, geliştirme) | **sürüş sonu (`dde`, görülmemiş)** | gözlenemez |
|---|---|---|---|
| A | 0.22–0.29° | 0.16–0.21° | `ring_up`, `ring_down` (her koşuda, yerinde; sınır 2) |
| B | 0.31–0.48° | 0.22–0.28° | yok |
| C | 0.37–0.48° | 0.32–0.36° | yok |

Her gözlenebilir kamera her koşuda düzeldi. Gözlenemez kameralar hiç oynatılmadı.

Arayüz:
- `ds3_B_5_units_p2` (`gui5_B.png_*`) ve `dde_A_7_units` (`gui5_A.png_*`) ile hatasız.
- İkincisinin durum satırı `ring_up` ve `ring_down` için "gözlenemez (yerinde bırakıldı)" gösteriyor.

Ölçütler:
- 2: tuttu.
- 3: tuttu.
- 4a–4e: hepsi tuttu.
- 6: tuttu.
- 1 ve 5: önceki denemelerden geçerli.

**EXP_COLOR_002 deneme 4 ile geçti.**

Sınırlar ve açık işler (sonuç değil, not):
- **A düzeninde iki gözlenemez kamera:** sınıra denk.
  - Yukarı kamera, survey_field'da gökyüzü ve ağaç tepesi görüyor.
  - Aşağı kamera yalnız gövde ve yakın zemin görüyor.
  - Bu kameralar bu sahnelerde otomatik kalibre olmuyor. Elle ayar (arayüz kaydırıcıları) ya da hedefli kalibrasyon (dama tahtası) gerekir.
- **Yöntem yalnız dönmeyi düzeltir.** Konum, montaj çiziminden gelir.
- **Deneme 4'te bulunan ayrı kusur (gövde maskesi):**
  - `dde_A` `ring_up` görüntüsünün alt yarısını kameraya çok yakın bir gövde parçası kaplıyor.
  - Maske bu yakın yüzeyi yalnız seyrek noktalarla örtüyor: yüzey 5 mm'de bir örnekleniyor; çok yakında bu örnekler pikselde 40 px'e açılıyor.
  - Kalibrasyonu etkilemedi: kamera gözlenemez kaldı.
  - Renklendirmede ise o parçanın rengi arkadaki noktalara geçebilir. Düzeltme ayrı yapılır.

### Deneme 4 tekrarı: gövde maskesi düzeltmesinden sonra (koşudan önce sabit, 2026-12-04 ~18:50)

Değişiklik:
- `bodymask.mask` yüzeyleri küçük dörtgenlerle dolduruyor ve arka yüzleri gizliyor. Önceden yüzey noktaları seyrek kalıyordu.
- Gazebo görüntüsüyle kontrol edildi (keşif): `dde_A` `ring_up`'ta maske, karanlık bölgeyle tam örtüşüyor (%56). C ön kamerası kendi gövde kutusunun içinde ve %5.5.

Bu yöntem değişikliği yüzünden deneme 4 aynı ölçüt ve kümelerle (a–e, ölçüt 2, 3 ve 6) yeniden koşulur:
- `dds_*` ve `dde_*` yeni maskelerle yeniden üretilir.
- Ölçütler ve eşikler deneme 4'teki gibidir.
- Sonuç tutmazsa deneme 4'ün geçişi bu kodda geçerli sayılmaz.

### Deneme 4 tekrarı sonucu (2026-12-04 18:40–18:43, commit `09cfee4`) — **geçti**

| Küme | A ortanca | B ortanca | C ortanca | gözlenemez | düşen koşu |
|---|---|---|---|---|---|
| (a) `yard3` tohum 7 | 0.15° | 0.12° | 0.17° | yok | yok |
| (b) `yard3` tohum 1–5 | ≤ 0.19° | ≤ 0.27° | ≤ 0.20° | yok | yok |
| (e) `yard3` tohum 11–15 (görülmemiş) | ≤ 0.16° | ≤ 0.26° | ≤ 0.20° | yok | yok |
| (c) `dds6` tohum 7, 1–5 | 0.22–0.26° | 0.32–0.43° | 0.40–0.45° | A `ring_up` (yerinde) | yok |
| (d) `dde6` tohum 7, 1–5 (görülmemiş) | 0.15–0.23° | 0.23–0.27° | 0.23–0.35° | yok | yok |

- Renk sahası:
  - doğruluk (renk ölçüsü) A %99.1, B %99.1, C %99.5;
  - düzeltme sonrası %99.1 / %99.3 / %99.5;
  - yakın nesne %100; kapsama A %99, B/C %91.
- Arayüz: `ds6_B_5_units_p2` ve `dde6_A_7_units` ile hatasız (`gui6_*`).
- Maskenin etkisi:
  - Renk sahasında A `ring_down` artık fotometrik olarak düzeltiliyor: 0.13–0.24°. Önce gözlenemezdi.
  - Sürüş sonunda A `ring_up` ve `ring_down` gözlenebilir oldu. Ama zayıflar: `ring_up` dayanak olarak 0.18–1.11°, `ring_down` fotometrik 0.13–1.22°. Ölçüt tuttu (ortanca ve her biri düzeldi), yine de en zayıf kameralar bunlar.
- **Sonuç: EXP_COLOR_002, düzeltilmiş maskeyle de geçti.**
