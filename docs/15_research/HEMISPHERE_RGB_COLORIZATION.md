# Yarım Küre RGB Renklendirme: Çoklu Kamera, Uygulamadan Kalibrasyon, Gerçek Renkli 3B Harita

Durum: Tasarım ve literatür taraması (2026-11-28). Uygulanmadı, envanter değil. Sahip kararı: ADR 2026-11-28 "Yarım Küre RGB Renklendirme". Aktif sözleşme tek ön kamera ve `/perception/lidar/colorized_points` (R15) olarak kalır; çoklu kamera konuları ve kalibrasyon dosyası uygulama sırasında ayrı bir ADR ile açılır. Bütün kamera sayıları, açıları ve konumları simülasyon yer tutucusudur; gerçek kamera, lens ve montaj mekanik/elektrik ekibinin kararıdır.

## 1. Amaç ve kararlar

- LiDAR'ın gördüğü **yarım kürenin tamamını** (Airy adayı: 360° yatay × 90° düşey, RoboSense ürün sayfası) RGB ile görmek ve 3B haritayı **gerçek renginde** üretmek.
- Kalibrasyon **koddan ayrı**, ayrı bir **kalibrasyon aracından** yapılır. Simülasyondaki ve gerçek tank farklı olacağı için her platformun kendi kalibrasyon dosyası olur; yeniden derleme gerekmez.
- Renklendirme **canlı değil**: kayıt sonrası (ya da görevden sonra yavaş yavaş) haritaya uygulanır. Yer istasyonuna da canlı renkli bulut gönderilmez; harita parça parça yüklenir (T5).
- Kalibrasyon **yalnız montaj değişince** yapılır; araç her görevden önce yeniden kalibre edilmez (bir doğrulama ekranı yeterli).
- Sahiplik: **Rover Core** (kamera düzeni sim modeli, renklendirme, kalibrasyon aracı, doğrulama). İlker (AI/Perception) renkli 3B harita üzerinde görüntü tanıma yapar; bu işin girdisidir.
- Sistem simülasyonda baştan sona denenebilir olmalıdır: Gazebo'da kameralar, bilinen gerçek kalibrasyon, renk doğruluğu ölçümü.

## 2. Literatür ve projeler (özet)

| Kaynak | Ne yapıyor | Bize katkısı |
|---|---|---|
| koide3 `direct_visual_lidar_calibration` (ICRA 2023, MIT lisans) | Hedefsiz, tek çekimle LiDAR–kamera dış kalibrasyonu: SuperGlue eşleşmesi + RANSAC ile ilk tahmin, normalleştirilmiş bilgi uzaklığıyla (NID) doğrudan hizalama | GLIM'in yazarı; bizim yığınla uyumlu. Kalibrasyon aracının **otomatik ilk tahmin** adımı |
| `ros2_calib` (RWTH ika, pip) | ROS 2, kayıttan (rosbag) elle LiDAR–kamera kalibrasyonu; kaydırıcıyla ayarlarken izdüşüm canlı güncellenir | Bizim istediğimiz **elle ayar arayüzünün** en yakın hazır örneği |
| OpenCalib (PJLab, Apache 2.0) | Elle / otomatik / fabrika kalibrasyon araçları; lidar2camera elle hedefsiz araç | Elle ayar arayüzü ve hedef tabanlı ortak iç+dış kalibrasyon örneği |
| Fraunhofer IOSB `multisensor_calibration` | ROS 2, rehberli GUI ile hedef tabanlı kamera–LiDAR kalibrasyonu | Rehberli akış (adım adım) fikri |
| Autoware / TIER IV CalibrationTools | Elle dış kalibrasyon, etkileşimli nokta çifti, AprilTag tabanlı yöntem | Etkileşimli nokta çifti ve etiket tabanlı doğrulama |
| Kalibr | Çoklu kamera iç ve dış kalibrasyonu (fisheye modelleri dahil) | **Kamera iç kalibrasyonu**; ama komşu kameraların ortak görüşü gerekir. Üst/alt kameralar yanlarla az örtüşürse çözemez (ShanghaiTech) |
| CALICO, düzlem/radyal izdüşüm yöntemleri | Örtüşmeyen çoklu kamera kalibrasyonu | Örtüşme az kalırsa yedek yol |
| "LiDAR Point Cloud Colourisation Using Multi-Camera Fusion..." (Sensors 2025, arXiv 2509.25859) | 4 kamera + mekanik LiDAR ile 360° renklendirme; birleştirmeden önce kameralar arası renk düzeltme; hedefsiz kalibrasyon; çizimle doğrulama (2.1 mm, < 0.4°) | **En yakın örnek mimari**; aynı model kameralarda bile renk profili belirgin farklı çıkıyor |
| OmniColor (arXiv 2404.04693) | LiDAR + 360° kamera; bütün kamera pozlarını renkli bulutun fotometrik tutarlılığını en büyükleyerek birlikte iyileştirir; gizli nokta çıkarma ve ortak görünürlük | **Kayıt sonrası iyileştirme** adımı ve görünürlük yöntemi |
| PaintCloud / CSIRO "Colourising Point Clouds using Independent Cameras" (RA-L 2018) | Bağımsız kamerayla kayıt sonrası renklendirme; yaw hızları çapraz ilişkisiyle zaman kayması; ölçekten bağımsız görünürlük ağırlığı | **Zaman eşleme** ve görünürlük ağırlığı |
| R3LIVE / R3LIVE++ / FAST-LIVO2 | Renkli harita üreten LiDAR–IMU–görüntü odometrisi; çevrimiçi pozlama süresi kestirimi, fotometrik kalibrasyon | Pozlama/renk tutarlılığı fikirleri; canlı değil, yalnız fikir |
| Omni-LIVO (arXiv 2509.15673) | Çoklu kamera renkli LIVO; taramayı pozlama zamanlarına göre bölme, görüşler arası fotometrik tutarlılık | Çoklu kamera pozlama zamanlaması |
| Mesh doku renk düzeltmesi (MDPI Sensors 2023) | Dokulamadan önce bütün görüntüleri küresel olarak renk düzeltme; dikiş yerleri | Kameralar arası dikiş düzeltmesi |
| velo2cam_gazebo, Velo2Cam, YOCO, Open-VICO | Gazebo'da bilinen dış dönüşümle kalibrasyon değerlendirmesi (eksen başına dönme/öteleme hatası) | **Simülasyonda ölçülebilir kalibrasyon testi** |

Bulunamayanlar: yarım küre LiDAR etrafında kamera aralığı / paralaks için hazır bir tasarım kuralı yok. Geometriyi biz kuracağız (bölüm 3.1). Hiçbir aracın bakım ve lisans durumu kullanmadan önce yeniden doğrulanmalı.

## 3. Önerilen mimari

### 3.1 Kamera düzeni (simülasyon yer tutucusu)

- Kameralar **LiDAR'a olabildiğince yakın**, aynı direkte: paralaks (aynı noktayı farklı merkezlerden görme farkı) yakın nesnelerde renk kaymasının ana kaynağı.
- İlk sim düzeni (öneri, ölçüm değil): 4 geniş açılı kamera 90° aralıkla, yatayın biraz üstüne eğik + 1 yukarı bakan geniş açılı kamera. Komşu kameraların ortak görüşü %10–20 (Kalibr ve renk düzeltmesi için gerekli).
- LiDAR öne eğik monte (dome-forward): aracın gövdesinin kapattığı yönler kalibrasyonda maskelenir.
- Sayı ve açılar, "aracın etrafında hangi yarıçaptan itibaren kesintisiz kapsama" ölçütüyle (Sensors 2025, en küçük kesintisiz kapsama yarıçapı) simde seçilir.

### 3.2 Renklendirme (kayıt sonrası)

Panoramayı birleştirip buluta oturtmak yerine **her noktayı doğrudan en uygun kameradan boya**. Birleştirilmiş panoramada yakın nesnelerde dikiş ve kayma olur; panorama yalnız operatöre göstermek için üretilir.

1. Girdi: kayıttaki LiDAR taramaları + kamera görüntüleri + GLIM yörüngesi (zaman damgalı poz).
2. Her görüntünün çekildiği andaki kamera pozu: yörüngeden **zaman damgasıyla ara değer** + kalibrasyon. Kamera–LiDAR zaman kayması, hareket sinyallerinin çapraz ilişkisiyle (yaw hızı) kestirilir (PaintCloud, OmniColor).
3. Her harita noktası için aday kameralar: noktayı görüntü içinde, mercek kenarından uzak gören kameralar.
4. **Görünürlük:** kamera başına derinlik tamponu (z-buffer) ya da gizli nokta çıkarma. Önündeki bir cisim yüzünden yanlış renk almasın.
5. Seçim / ağırlık: optik eksene yakınlık, uzaklık, görüntü keskinliği, zaman farkı. Birden çok görüntüyle ortalama ya da en iyi tek görüntü.
6. **Renk tutarlılığı:** kameralar arası beyaz dengesi ve pozlama düzeltmesi; ortak görüş bölgelerinden küresel renk eşitleme (Sensors 2023/2025).
7. İsteğe bağlı iyileştirme: OmniColor tarzı fotometrik tutarlılıkla kamera pozlarının birlikte inceltilmesi.
8. Çıktı: renkli harita parçaları (T5 aktarımına uygun), renk kaynağı ve güven bilgisiyle. Renk yoksa nokta "renksiz" kalır, uydurulmaz.

### 3.3 Kalibrasyon aracı (ayrı uygulama)

- **Kalibrasyon dosyası** (platform başına, sürümlü): her kamera için iç parametreler (mercek modeli, bozulma), LiDAR'a göre dış dönüşüm, zaman kayması, renk düzeltme katsayıları. Örn. `config/calibration/<platform>/cameras.yaml` (adlar uygulama ADR'sinde kesinleşir). Sim platformu ve gerçek platform ayrı dosya.
- **Adımlar:**
  1. İç kalibrasyon: satranç tahtası / AprilGrid, OpenCV ya da Kalibr (geniş açı/fisheye modelleri).
  2. Dış ilk tahmin: CAD/montaj çiziminden ya da `direct_visual_lidar_calibration` (hedefsiz, otomatik).
  3. Elle ince ayar: görüntünün üstünde LiDAR noktaları (uzaklığa göre renkli) ve kenar bindirmesi; kamera başına 6 serbestlik derecesi kaydırıcıları; anlık hizalama skoru (kenar örtüşmesi / NID). `ros2_calib` ve OpenCalib arayüzleri örnek.
  4. Doğrulama: kalibrasyon levhası ya da bilinen kenarlarda yeniden izdüşüm hatası; komşu kameraların ortak bölgede renk farkı.
  5. Kaydet: dosya + kim, ne zaman, hangi montaj sürümü; renklendirme bu dosyayı okur.
- Araç kayıtlar (rosbag) üzerinde çalışır; robotun canlı çalışmasını gerektirmez. Yalnız montaj değişince kullanılır.

### 3.4 Simülasyon

- Gazebo'da direğe aynı düzende kameralar (sensör modeli `config/simulation/sensor_models.yaml` gibi yer tutucularla).
- **Gerçek kalibrasyon bilinir** → test: dış dönüşümü bilerek boz (ör. 2°, 5 cm), araçla düzelt, eksen başına dönme/öteleme hatasını ölç (YOCO/Velo2Cam metrikleri).
- **Renk doğruluğu:** dünyadaki nesnelerin malzeme renkleri bilinir; renkli haritadaki noktaların rengini nesnenin gerçek rengiyle karşılaştır (renk hatası, kapsama yüzdesi, dikiş bölgesi hatası).
- Sim ile gerçek fark kalibrasyon dosyasında kalır; kod aynıdır (Fake/Gazebo/Physical eşitliği).

## 4. Ölçütler (eşikler uygulama deneyinde koşudan önce sabitlenir)

- Yarım küre kapsama: renklenen harita noktası oranı (görüş alanı içinde).
- Kalibrasyon: dönme ve öteleme hatası (sim gerçeğine göre); yeniden izdüşüm hatası (piksel).
- Renk: nesne başına renk hatası; komşu kameraların ortak bölgedeki renk farkı (dikiş).
- Zaman: kamera–LiDAR zaman kayması kestirimi hatası; hareket hâlinde renk kayması.
- İşlem süresi: kayıt sonrası renklendirme süresi / dakika kayıt (Jetson ve masaüstü ayrı).

## 5. Sıralı iş planı (R17 dilimleri)

1. **R17.1 Sim kamera düzeni:** direkte çoklu kamera, sim kalibrasyon dosyası, konu adları için ADR (sözleşme değişikliği).
2. **R17.2 Kayıt sonrası renklendirici:** yörünge ara değeri, görünürlük, en iyi kamera seçimi; tek kamerada R15 ile karşılaştırma; renk doğruluğu ölçümü.
3. **R17.3 Renk tutarlılığı:** kameralar arası pozlama/beyaz dengesi düzeltmesi, dikiş ölçümü.
4. **R17.4 Kalibrasyon aracı:** iç kalibrasyon, otomatik ilk tahmin, elle ayar arayüzü, doğrulama, dosya kaydı; simde boz-düzelt testi.
5. **R17.5 Harita aktarımı:** renkli parça biçimi, T5 ile yer istasyonuna yavaş yükleme (Zeynep), İlker'in tanıma girdisi.
6. **R17.6 Gerçek platform:** kamera/lens seçimi ve montaj (mekanik), gerçek kalibrasyon, sahada doğrulama (H hattı).

## 6. Riskler

- Kamera zaman eşitlemesi (donanım tetiği / PTP yoksa) hareket hâlinde renk kaydırır; kayıt sonrası zaman kayması kestirimi bunu kısmen giderir.
- Aynı model kameralarda bile renk profili farkı; dikiş yerleri görünür olabilir.
- Az örtüşmeli kameralar (yukarı bakan) Kalibr'le dış kalibre edilemeyebilir; LiDAR üzerinden dolaylı kalibrasyon (her kamera ayrı ayrı LiDAR'a) bu yüzden ana yol.
- Jetson işlem yükü; canlı olmadığı için görev sonrası yapılabilir.
- Hareketli nesneler ve ışık değişimi renkleri bozabilir.

## Kaynaklar

- koide3, direct_visual_lidar_calibration: https://koide3.github.io/direct_visual_lidar_calibration ; arXiv 2302.05094
- ros2_calib: https://pypi.org/project/ros2-calib/
- OpenCalib: https://arxiv.org/pdf/2205.14087 ; https://www.github.com/PJLab-ADG/SensorsCalibration
- Fraunhofer IOSB multisensor_calibration: https://index.ros.org/r/multisensor_calibration/
- Autoware elle kalibrasyon: https://docs.autoware.org/main/tutorials/integrating-autoware/creating-vehicle-and-sensor-model/calibrating-sensors/extrinsic-manual-calibration/ ; TIER IV CalibrationTools: https://github.com/tier4/CalibrationTools/blob/tier4/universe/sensor/README.md
- Kalibr çoklu kamera: https://github.com/bygreencn/kalibr/wiki/multiple-camera-calibration ; ShanghaiTech robot: https://arxiv.org/pdf/2406.16713
- Örtüşmeyen kameralar: https://arxiv.org/pdf/2007.15330v2.pdf ; https://people.eecs.berkeley.edu/%7Eyima/psfile/PID4460417.pdf
- Çoklu kamera renklendirme (Sensors 2025): https://arxiv.org/pdf/2509.25859 ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12610118/
- OmniColor: https://arxiv.org/html/2404.04693v2
- PaintCloud (CSIRO): https://research.csiro.au/robotics/wp-content/uploads/sites/96/2018/06/PaintCloud-RAL-2018.pdf
- R3LIVE: https://arxiv.org/pdf/2109.07982.pdf ; R3LIVE++: https://arxiv.org/pdf/2209.03666.pdf ; FAST-LIVO2: https://arxiv.org/abs/2408.14035
- Omni-LIVO: https://arxiv.org/html/2509.15673v1
- Doku renk düzeltmesi: https://www.mdpi.com/1424-8220/23/2/607
- Gazebo kalibrasyon değerlendirmesi: https://index.ros.org/r/velo2cam_gazebo/ ; https://arxiv.org/pdf/2101.04431v2 ; https://arxiv.org/pdf/2407.18043 ; https://arxiv.org/pdf/2203.14733
- RoboSense Airy: https://www.robosense.ai/en/rslidar/Airy
