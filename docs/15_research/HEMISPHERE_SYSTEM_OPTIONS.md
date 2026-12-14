# Yarım Küre LiDAR Renklendirme Sistemi: Donanım ve Yazılım Seçenekleri

Durum: Araştırma, seçenekler (2026-12-04, Oğuzhan Elmas; insan sahibi Oğuzhan Elmas). **Karar değil, envanter değil, satın alma önerisi değil.** Fiyat ve özellikler web aramasından alınmıştır ve sipariş öncesi üreticiden yeniden doğrulanmalıdır. Kamera, lens ve montaj seçimi mekanik/elektrik ekibiyle birlikte yapılır. Yazılım mimarisi [HEMISPHERE_RGB_COLORIZATION.md](HEMISPHERE_RGB_COLORIZATION.md), düzen karşılaştırması [PERCEPTION_DIRECTION_2026-12.md](../13_roadmap/PERCEPTION_DIRECTION_2026-12.md) §5.2 ve `r17_camera_layouts.yaml`'dadır.

## 0. Güncel öneri (2026-12-05 gece; aşağıdaki S1–S4 ve §6'nın yerine geçer)

Karar Oğuzhan'ındır; bu bölüm satın alma yapılmış ya da envanter olduğu anlamına gelmez. S1–S4'teki GMSL2 ve ZED yolları, Oğuzhan'ın 2026-12-05 bütçe kuralıyla (kamera başı ≤ 5000 TL, Türkiye'den alınabilir, Orin NX uyumlu, GMSL2/ZED yok) dışarıda kaldı.

- **Kamera:** 2 × Waveshare IMX219-200. 200° yuvarlak balıkgözü, 8 MP, rolling shutter, MIPI CSI-2.
  - **Fiyat ve stok:** Robotistan ürün sayfası 2026-12-05 ~22:00'de doğrudan okundu. Stokta, 1.948,54 TL (üstü çizili 2.192,18). Siparişten önce yeniden bakılmalı.
  - **Görüntü:** yuvarlak, siyah köşeli. Oğuzhan'ın masa denemesi (2026-12-05 gece): sola kayan nesne görüntüde sola ve hafifçe yukarı kıvrılarak gidiyor. Bu, normal balıkgözü bükülmesi ve sim modeliyle uyumlu; görüntü dönük değil. Üç bağımsız kaynak aynı şeyi söylüyor: Oğuzhan'ın videosu, satıcı açıklaması, 0.87 mm odak / sensör geometrisi. Üreticinin bu kamerayla çektiği örnek fotoğraf bulunamadı.
  - **Mercek modeli yayımlanmamış:** eşit uzaklık mı, eşit katı açı mı bilinmiyor. Kamera gelince iç kalibrasyon belirleyecek. Renklendirme yazılımı iki modeli de taşıyor (Kannala-Brandt).
- **Yerleşim — güncel öneri C2q (2026-12-06, EXP_COLOR_015 4/4):** LiDAR'ın dikey plakasında, LiDAR merkezinin ±8 cm yanında, aynı yükseklikte, yaw ±45°, kart 90° döndürülmüş, soket LiDAR'a doğru (`R17_CAMERA_BRINGUP.md` §0.1). Aşağıdaki C2f önceki öneridir.
- **Yerleşim (sim düzeni C2f):**
  - Direkte, `base_link`'te x 0.60 m, y ±0.10 m, z 0.50 m; yaw ±45°; tam kip 3264 × 2464.
  - Bunlar simülasyon değerleridir; mekanik CAD ile kesinleşir.
- **Simülasyon kanıtı:**
  - EXP_COLOR_011 ve EXP_COLOR_012 A, görülmemiş arazide: kapsama 0.997, renk doğruluğu 0.992, LiDAR'dan 17× yoğun renkli nokta.
  - Canlı renklendirme pilotunda kapsama medyanı 0.95. Sayılan koşu henüz yapılmadı.
  - Kalibrasyon aracı (`r17_intrinsic_calib.py`, EXP_COLOR_012 C) 200° merceği iki modelde de öğrendi: 90°'ye kadar açı hatası ≤ 0.11°.
- **Jetson Orin NX:**
  - Waveshare kılavuzu Orin NX'i destekliyor; iki kamera `jetson-io` ile "Camera IMX219 Dual" seçilerek açılıyor.
  - NVIDIA forumunda tek port ve 15→22 pin kablo sorunları bildirilmiş. Önce tek kamerayla masa denemesi yapılmalı.
- **Kablo:**
  - CSI şerit kablo yaklaşık 25 cm için tasarlanmış.
  - Direk ile Jetson arası uzunsa iki yol var:
    - Robotistan 500 mm 15→22 pin kablo, 234,97 TL. Orin taşıyıcı kartına uyduğu doğrulanmadı.
    - Arducam LAN uzatma kiti: 10 m'ye kadar, kamera başına bir kit, yaklaşık 50 USD. Türkiye satıcısı bulunamadı.
- **Sınırlar:**
  - Rolling shutter yüzünden hareket halinde görüntü eğilir; sürüş telafisi yazılımda var.
  - Gece ve düşük ışık test edilmedi.
  - Kubbe öne bakan LiDAR'ın arka iki diliminde nokta yok. Bu kameradan değil, LiDAR montajından kaynaklanıyor.
  - Renk yalnız görünüştür; hiçbir renk zeminin güvenli olduğu anlamına gelmez.
- **Kalibrasyon yönergesi:**
  - Dama tahtasının 30 görüntüsü çekilir; dış halka da dahil edilir. Sonra `r17_intrinsic_calib.py` çalıştırılır.
  - Çıkan k1 modeli söyler: ≈ −0.04 ise eşit katı açı, ≈ 0 ise eşit uzaklık.
- **Oğuzhan'ın kararları:**
  1. İki kameranın siparişi.
  2. ~~Orin NX taşıyıcı kartında iki kamera portu var mı?~~ Oğuzhan, 2026-12-05 gece: "2 csi girisi var". Doğrulanmadı, envanter kanıtı değil. Soket tipi (22 pin 0.5 mm?) hâlâ bakılacak.
  3. Direk ile Jetson arası mesafe; kablo seçimi buna bağlı. Oğuzhan: "baya mesafe olacak", ≈ 1 m isteniyor.
     - 15→22 hazır kablolar en çok 500 mm.
     - 1 m için iki yol: 1 m 15–15 şerit kablo + 15→22 çevirici (ucuz, sinyal garantisi yok; önce tek kamerayla masada denenir) ya da Arducam LAN uzatma kiti (10 m'ye kadar, kamera başına ~50 USD, yurt dışı).
     - 1 m'den uzunsa LAN kiti önerilir.
  4. R17 kamera konuları için sözleşme 1.6.0 ADR'si.
- **Gece görüşü sorusu** (Oğuzhan, 2026-12-06: "ir olan 160 derecelik modelini seçebilir miyiz ... gerekirse 3 kamera"). ekibin görüşü; karar Oğuzhan'ın:
  - **IMX219-160IR (filtresiz) renklendirme kamerası olarak önerilmez.**
    - Gündüz kızılötesi ışık da sensöre girer; renkler bozulur (bitki pembe/soluk). Renklendirme ve ileride görüntüyle ot/zemin ayrımı zarar görür.
    - 160° köşegen açı, simde 2 kamerayla kapsamayı %93–97'ye düşürüyor (dağda en kötü 0.87); 200° ile %99+ (EXP_COLOR_008).
  - **Üçüncü CSI girişi yok.** Üçüncü kamera USB olur; çoğullayıcı kart kameraları sırayla açar, hareket halinde uygun değil.
  - **Gece:**
    - IR kamera karanlıkta tek başına görmez, IR aydınlatıcı gerekir.
    - 850 nm LED gözle soluk kırmızı görünür; 940 nm daha gizli ama daha zayıf. İkisi de gece görüş cihazına görünür. Gerçek pasif gece görüşü termal kameradır.
    - Gece görüntüsü renksizdir. LiDAR ise karanlıkta da çalışır; gece 3B harita ve engel algısı ışığa bağlı değil.
  - **Öneri:**
    - renklendirme için 2 × IMX219-200 kalsın;
    - gece görüşü ileride ayrı bir modül olsun: önde tek kamera (IR-CUT, yani gündüz filtreli/gece filtresiz model, ya da termal) + aydınlatıcı;
    - USB ya da daha çok CSI girişli taşıyıcıyla eklenir;
    - plakada LiDAR'ın üstünde bunun için yer bırakılsın.

Kaynaklar: https://www.robotistan.com/jetson-nano-imx219-200-camera ; https://docs.waveshare.com/IMX219-X-Camera/Jetson-Guide ; ayrıntı ve tüm mağaza okumaları `r17_real_cameras.yaml` `night_check_2026_12_05` ve `budget_tr`.

## 1. "Bütün yarım küreyi renklendiren sistem" neden tek parça değil

Yarım küre LiDAR (Airy adayı: 360° × 90°) için hazır, tek kutu bir "renkli yarım küre" ürünü bulunamadı. Literatürdeki çalışan örnekler hep aynı beş parçadan kurulur (Sensors 2025 dört kamera; OmniColor 360° kamera; Omni-LIVO çoklu kamera):

1. **Kameralar ve lensler:** yarım küreyi örtecek sayıda ve açıda.
2. **Bağlantı:** kameraları Jetson Orin NX'e bağlayan yol (GMSL2, USB3 ya da doğrudan CSI).
3. **Zaman eşitleme:** LiDAR ve kameraların aynı saatte damga vurması, mümkünse kameraların aynı anda çekmesi.
4. **Kalibrasyon:** her kamera için iç parametreler ve LiDAR'a göre dış dönüşüm, platform başına bir dosyada.
5. **Renklendirme yazılımı:** her LiDAR noktasını onu en iyi gören kameradan boyar; görünürlüğü denetler; araç hareket ederken düzeltir.

4 ve 5 numaralı parçalar artık bizde var ve simülasyonda test ediliyor (`rover_colorization` paketi, R17). Bu belge 1–3 numaralı parçaların seçeneklerini anlatır.

## 2. Simülasyonun söyledikleri (girdi)

| Düzen | Birim | Yarım küre kapsama | Yakın zemin (≤ 4 m) | Not |
|---|---|---|---|---|
| A | 6 ön + 1 arka | 99 % | 98 % | En iyi kapsama; en çok kamera |
| B | 2 balıkgözü + 2 köşe + 1 arka | 90 % | 81 % | Balıkgözü, aşağıyı daha az görür |
| C | 2 balıkgözü + 1 ön + 1 arka | 90 % | 80 % | En az kamera; ön ayrıntısı biraz düşük |

Sonuç: **mayın aramada en önemli bölge olan yakın zemin için A düzeni belirgin şekilde iyi.** Ancak A düzeni yedi birim gerektirir; bu, bağlantı seçeneğini belirler (bölüm 3).

## 3. Donanım seçenekleri

### S1: Hazır kutu, dört kamera (ZED Box Orin NX + ZED X One GS)

- **Ne:** Stereolabs ZED Box Orin NX, 4 GMSL2 girişli Orin NX bilgisayar. Bu girişler ikişerli iki gruptur; tek gözlü ZED X One GS grup başına en çok 2 kamera taşır (HD1200@60). Belgeler kutuyu Orin NX 8 GB ve 16 GB sürümleriyle listeler.
- **Artı:** Sürücü, kasa ve kablo hazır; global shutter (bütün görüntüyü aynı anda çeker, hareket hâlinde eğrilme olmaz).
- **Eksi:** **En çok dört kamera.** Bu, C düzenine (dört birim) uyar; A düzenine uymaz. Lens seçenekleri üreticiye bağlıdır.
- **Fiyat (arama sonucu, doğrulanmalı):** kutu bölgeye göre yaklaşık 1.299–1.449 €; dört kameralı kit 4.495 $ (ABD mağazası).

### S2: Orin NX + 8 girişli GMSL2 taşıyıcı kart + ayrı GMSL2 kameralar

- **Taşıyıcı kart:** D3 Embedded DesignCore Orin NX 8-Camera GMSL2 (Orin NX 16 GB ile birlikte de satılıyor); Leopard Imaging LI-ONX-CB-GMSL2-8CAM (2 × MAX96724 serileştirme çözücü; yalnız kart 499 $ listelenmiş); TechNexion VL-GM2-8CAM.
- **Kamera örnekleri:**
  - Arducam IMX900 3.2 MP global shutter GMSL2 (125° yatay geniş açı, IP65 kasa). Bazı kitleri AGX Orin içindir; Orin NX uyumu kit kit kontrol edilmeli.
  - e-con STURDeCAM12: 1.3 MP, 120 dB HDR, GMSL2, harici tetik, 15 m kablo, Orin NX/Nano uyumlu (üretici forum duyurusu).
- **Artı:** **A düzeninin yedi birimi tek bilgisayara sığar.** Kameralar 15 m'ye kadar kabloyla direğe taşınır.
- **Eksi:** Parçalar ayrı üreticilerden gelir; her biri için sürücü ve JetPack sürümü uyumu ayrıca doğrulanmalı. Bizim hedef sistem Humble/22.04 (JetPack 5/6 seçimi açık konu).
- **Balıkgözü notu:** 190°'ye yakın balıkgözü + global shutter + GMSL2 üçlüsünü bir arada sunan ürün bu aramada doğrulanamadı. Bu da B/C düzenlerinin gerçek tankta kurulmasını zorlaştırabilir; A düzeni yalnız normal geniş açılı kameralar kullanır.

### S3: USB3 kameralar (ucuz prototip)

- **Artı:** Ucuz ve kolay; masada kalibrasyon aracını gerçek görüntüyle denemek için yeterli.
- **Eksi:** Kablo kısa. Çok kamerada USB bant genişliği ve zaman eşitleme zayıf. Sahaya uygun değil. Yalnız masa denemesi için öneriyorum.

### S4: Tek bir 360° kamera

Literatürde var (OmniColor), ama bu belgede önerilmiyor. Kamera merkezi LiDAR'dan uzak kalır ve paralaks (aynı noktayı farklı merkezden görme farkı) yakın zeminde renk kaydırır; zaman eşitlemesi de zordur. Yakın zemin bizim için en önemli bölge olduğundan bu yol zayıf kalıyor.

## 4. Zaman eşitleme seçenekleri

- **LiDAR:** Airy için GPS, PTP ve gPTP saat eşitlemesi listeleniyor (OpenELAB wiki). Ayrıntılı protokol ve doğruluk Airy kullanım kılavuzunda doğrulanmalı. Kendi UM982 RTK bazımızla GPS/PPS yolu da açık (RTK işi).
- **Kameralar:**
  - **Harici tetik:** STURDeCAM12 gibi kameralar destekliyor. e-con'un Orin NX/Nano kılavuzu tetik sinyalini Jetson GPIO PWM pinlerinden üretiyor (3.3 V; kamera veri sayfasıyla doğrulanmalı).
  - **Ortak çerçeve tetiği (FSYNC):** GMSL2 serileştirme çözücüsü aynı karttaki kameralara verebilir. Bunun desteği üreticiden teyit edilmeli.
- **Yazılımın payı:** Kameralar LiDAR'la aynı anda çekmese bile, konum biliniyorsa her kamera çekim anındaki yerine taşınabilir. Bu düzeltme `rover_colorization/drive.py` dosyasında var ve simülasyonda düzeltmeli/düzeltmesiz karşılaştırılıyor (R17 sürüş testi). Yine de en iyisi donanım tetiğidir; yazılım düzeltmesi yedek kalmalı.

## 5. Yazılım (bizde olan)

- `rover_colorization`:
  - kamera modelleri (pinhole + eşit uzaklık balıkgözü);
  - görünürlük (kamera başına derinlik tamponu);
  - en iyi kamera seçimi (optik eksene yakınlık);
  - 360° sanal kamera görünümü;
  - otomatik ince ayar (kenar hizalama, yalnız dönme);
  - sürüşte hareket düzeltmesi;
  - sim ve gerçek tankta aynı veri seti biçimi.
- `hemicolor_gui.py`: LiDAR–kamera eşleştirme kaydırıcıları, hizalama skoru, otomatik ince ayar, kayıt; tüm kameraları tek 360° görünümde gösterir.
- Simülasyon:
  - renk sahası (bilinen renkli nesneler);
  - tanka takılabilen kamera düzeni (`camera_rig`, varsayılan kapalı);
  - sürüş kaydı ve çevrimdışı renkli harita.
- Literatürde bunlara eklenebilecek parçalar:
  - hedefsiz otomatik ilk tahmin (koide3 `direct_visual_lidar_calibration`);
  - kameralar arası renk eşitleme (Sensors 2025);
  - fotometrik birlikte iyileştirme (OmniColor).

### 5.1 Simülasyon testlerinin sonucu (2026-12-04 gecesi)

| Test | Sonuç |
|---|---|
| EXP_COLOR_002, renk sahası | Geçti (deneme 4). Renk doğruluğu %99. Kalibrasyon aracı 2°'lik hatayı 0.1–0.5°'ye indiriyor. Görülmemiş sahne ve tohumlarda da tuttu. |
| EXP_COLOR_003, sürüş | Geçti. Hareket düzeltmesi tarama arası renk farkını belirgin düşürüyor. Gövde maskesi düzeltmesiyle p90 fark 18–21'den 8–9'a indi. |
| EXP_COLOR_004, R15 ile karşılaştırma | Geçti. Tek ön kamerada R17 %98.0, R15 %96.8. Fark, arkada kalan noktaların boyanmamasından. |
| EXP_COLOR_005, 2° + 5 cm montaj hatası | Geçmedi. 5 cm konum hatası tek başına doğruluğu 3–6 puan düşürüyor. 1–2 cm hata payın içinde. |
| EXP_COLOR_006, konumu da düzelten seçenek | Geçmedi, benimsenmedi. Yakın nesneli sahnede 5 cm hatayı büyük ölçüde düzeltiyor (8/18 → 16/18), açık arazide konum gözlenemiyor (5–8 cm kalıyor). 2 cm hata düzeltmesiz de 18/18 geçti. |

**Donanım için çıkan şart: kamera montaj konumu ≤ 2 cm doğrulukla bilinmeli** (CAD çizimi ya da ölçüm). Kalibrasyon aracı dönmeyi kendisi düzeltir, konumu düzeltmez. Konum ancak kameraya 1–3 m yakın, farklı derinlikte yapı varken ölçülebiliyor (EXP_COLOR_006). Kalibrasyon taraması bu yüzden aracın yanına kutu ya da duvar köşesi konmuş bir yerde alınmalı; açık arazide alınmamalı.

**Hız (gözlem, 2026-12-05 gecesi):**

- Ölçüm koşulları: masaüstü, tek çekirdek, Python; Gazebo aynı anda çalışırken, düşük öncelikle. 67 bin noktalı bir tarama.
- Renklendirme süresi:
  - A: 316 → 89 ms;
  - B: 258 → 72 ms;
  - C: 201 → 58 ms.
- Hızlanmanın kaynağı:
  - derinlik tamponu tek yazım + aşındırma (min süzgeci) ile kuruluyor;
  - örnekleme yalnız gereken pikselleri dönüştürüyor.
- Çıktı eskisiyle bit bit aynı.
- 10 Hz LiDAR için 100 ms bütçesinin içinde.
- Jetson Orin NX'te ölçülmedi.

Kalibrasyon aracının sınırı: gökyüzüne ya da yalnız düz zemine bakan bir kamerada ne LiDAR silueti ne doku bulunabilir. Araç böyle kamerayı "gözlenemez" diye işaretler ve yerinde bırakır; o kamera elle ya da hedefle (dama tahtası) kalibre edilir.

## 6. Önerim (karar Oğuzhan'ın)

1. **Masa denemesi:** 1–2 USB kamera ile kalibrasyon aracını gerçek görüntüde dene. Ucuz ve hızlı; asıl seçimi bağlamaz.
2. **Asıl sistem:**
   - Yakın zemin kapsaması önemliyse **S2 + A düzeni** (yedi global shutter geniş açılı GMSL2 kamera, 8 girişli Orin NX taşıyıcı).
   - Bütçe ve sadelik öndeyse **S1 + C düzenine benzer dört kamera**. Bu yolda balıkgözü yerine geniş açılı lensle sim düzeninin yeniden hesaplanması gerekir.
3. **Ortak:** Kameralarda harici tetik, LiDAR'da PTP/GPS; ikisi de aynı saate bağlı.

## 7. Açık sorular (Oğuzhan'a)

- Bütçe aralığı nedir?
- Orin NX hangi taşıyıcı kartla gelecek? Devkit'te tek kamera yuvası var; çok kamera için GMSL2 taşıyıcı ya da kutu gerekir.
- Yakın zemin kapsaması (A, 98 %) mı, az kamera (C, 80 %) mı?
- Halka kameraların yönü ve canlı ön kamera ihtiyacı ne olacak?

## Kaynaklar

- ZED Box Orin, GMSL kullanımı: https://www.stereolabs.com/docs/embedded/zed-box-orin/gmsl/ ; ürün: https://stereolabs.com/store/products/zed-box-orin ; veri sayfası: https://www.mouser.com/datasheet/3/6026/1/ZED_Box_Datasheet_v4.pdf
- D3 DesignCore Orin NX 8-Camera GMSL2: https://www.vision-systems.com/directory/system-boards/image-processing-boards/product/55093930/d3-designcore-nvidia-jetson-orintm-nx-8-camera-gmsl2-carrier-board
- Leopard Imaging LI-ONX-CB-GMSL2-8CAM: https://leopardimaging.com/product/accessories/adapters-carrier-boards/for-nvidia-jetson/li-onx-cb-gmsl2-8cam/
- TechNexion VL-GM2-8CAM: https://www.technexion.com/product/vl-gm2-8cam-rpi22/
- Arducam IMX900 global shutter GMSL2: https://www.arducam.com/arducam-3-2mp-imx900-4-camera-module-global-shutter-gmsl2-camera-kit.html ; https://www.arducam.com/arducam-3-2mp-imx900-8-channel-gmsl2-camera-kit-for-nvidia-jetson-agx-orin-color-global-shutter-wide-angle-ip65-waterproof-up-to-8-x-camera-and-15-m-cable-extension.html
- e-con STURDeCAM12: https://forums.developer.nvidia.com/t/sturdecam12-120-db-hdr-gmsl2-camera-for-nvidia-jetson-based-mobility-systems/380596
- e-con Orin NX harici tetik kılavuzu: https://www.e-consystems.com/blog/camera/technology/how-to-implement-external-trigger-based-camera-synchronization-on-nvidia-jetson-orin-nx-and-orin-nano/amp/
- Airy zaman eşitleme listesi: https://wiki.openelab.io/robosense/robosense-airy ; RoboSense Airy: https://www.robosense.ai/en/rslidar/Airy
- Literatür ve yazılım kaynakları: [HEMISPHERE_RGB_COLORIZATION.md](HEMISPHERE_RGB_COLORIZATION.md) kaynak listesi.
