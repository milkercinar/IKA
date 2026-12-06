# R17 kamera kurulum rehberi: 2 × IMX219-200 → Jetson Orin NX → LiDAR renklendirme

Durum: yalnız rehber (2026-12-06, Oğuzhan Elmas; insan sahibi Oğuzhan Elmas).

- Kameralar henüz alınmadı; envanter değil. Hiçbir adım donanımda denenmedi.
- Komutlar üretici belgesinden ve NVIDIA forumundan alındı. JetPack sürümüne göre farklılık gösterebilir.
- Seçim gerekçesi: [HEMISPHERE_SYSTEM_OPTIONS.md](HEMISPHERE_SYSTEM_OPTIONS.md) §0. Simülasyon kanıtı: EXP_COLOR_011–013.
- Renk yalnız görünüştür. Hiçbir renk zeminin güvenli, temiz ya da mayınsız olduğunu söylemez.

## 0. Siparişten önce

- **Taşıyıcı kart:** Oğuzhan 2 CSI girişi olduğunu bildirdi (2026-12-05, doğrulanmadı). Soket tipine bakılmalı. Orin NX/Nano geliştirme kartı tipindeki kartlarda 22 pin, 0.5 mm aralık var; IMX219-200 üzerinde 15 pin, 1 mm aralık var. Bu yüzden 15→22 kablo ya da çevirici gerekir.
- **Kablo uzunluğu:** hazır 15→22 kablolar en çok 500 mm. Yaklaşık 1 m için iki yol:
  - 1 m 15–15 şerit kablo + kısa 15→22 çevirici. Önce masada denenir.
  - Arducam LAN uzatma kiti (10 m'ye kadar).
- **Yedek:** bir yedek kamera, masa denemesinde bozulan ya da çalışmayan port için zaman kazandırır. İsteğe bağlı.

## 0.1 Montaj önerisi (sim düzeni C2f; mekanik çizimle kesinleşir)

Kaynak: `r17_camera_layouts.yaml` `C2f_imx219_200_circ_full_2` ve `config/simulation/sandbox_dimensions.yaml` `lidar_link`. Hepsi simülasyon değeridir, ölçülmüş montaj değildir.

| | `base_link`'te x | y | z (zemin −0.12) | Yön |
|---|---|---|---|---|
| LiDAR (`lidar_link`) | 0.68 m | 0 | 0.466 m | kubbe öne (pitch 90°) |
| Sol kamera | 0.60 m | +0.10 m | 0.50 m | yaw +45°, eğim 0, döndürme 0 |
| Sağ kamera | 0.60 m | −0.10 m | 0.50 m | yaw −45°, eğim 0, döndürme 0 |

- **Yer:** kameralar LiDAR'ın ~8 cm arkasında ve ~3–4 cm üstünde. Böylece öne bakan LiDAR kameraları ve tutucuyu görmez.
- **Görüş:**
  - Her kamera kendi ekseninden ±100° görür. Sol kamera sağda 55°'den solda 145°'ye kadar; sağ kamera tersine.
  - Önde ~110°'lik bölgeyi ikisi birlikte görür; LiDAR ekseni bu bölgenin ortasında.
  - Her kamera LiDAR gövdesini karşı tarafa doğru ~50°'de görür; o kör noktayı öbür kamera örter.
  - Bu yüzden renklendirme için üçüncü (orta) kamera gerekmez. Canlı renklendirme testinde (EXP_COLOR_013) LiDAR ekseni çevresindeki her dilimde boyanma 0.92–1.00.
- **Kurallar:**
  - LiDAR ve iki kamera tek sağlam tutucuda.
  - Konum ≤ 2 cm doğrulukla bilinmeli. Açı hatasını kalibrasyon düzeltir; konum hatasını düzeltmez.
  - Görüntünün uzun kenarı yatay kalır: yuvarlak görüntü sensöre sığar.
  - Önüne pleksi ya da cam konmaz. Siperlik 200° görüşe girer; ilk fotoğrafla karar verilir.
  - Şerit kablo direk boyunca sabitlenir, keskin katlanmaz.
- **İsteğe bağlı üçüncü kamera (USB; iki CSI girişi dolu):**
  - Yalnız operatöre düz canlı ön görüntü ya da önde daha çok ayrıntı için.
  - Balıkgözü ~13.6 px/°; ~93° USB kamera ortada ~20 px/°.
  - Sim düzen dosyasında örneği var (T3); yazılım kamera sayısından bağımsız.
- **Airy çizimine göre güncelleme (2026-12-06 sabah, Oğuzhan'ın çizimi):**
  - Optik merkez, dip (vida) yüzünden 38.14 mm önde; gövde 63 mm, çap 61.33 mm.
  - Dip yüzde Ø55 üstünde 3 × M3 (4.5 mm) ve 2 × Ø3 pim deliği var. Doğal montaj: tankın ön üstünde dik plaka, kubbe öne.
  - **Önerilen düzen C2p** (`r17_camera_layouts.yaml`): kameralar aynı plakada, LiDAR'ın iki yanında; LiDAR merkezinden ±8 cm, aynı yükseklikte, ±45° yaw.
  - Mercek ucu, LiDAR dip yüzünden en çok ~2.5 cm önde olmalı; yoksa LiDAR kamerayı görür.
  - **Geometri hesabı** (sim tank ölçüleri):
    - görüntünün %13'ü tankı görüyor (C2f'de %11);
    - ama tank, LiDAR görüş düzleminin arkasında kalıyor;
    - LiDAR'ın önündeki zemin ve 8 m kubbe noktalarının %100'ü en az bir kameradan görünüyor (C2f de %100);
    - 15° aşağı eğmek kubbeyi %96'ya düşürüyor, önerilmez.
  - **Canlı renklendirme pilotu** (sayılmaz, 90 s; `~/ika_r18_runs/color014p`):

    | Arazi | Kapsama medyanı C2p | C2f (EXP_COLOR_013) | Dilim en küçüğü C2p | C2f |
    |---|---|---|---|---|
    | Pürüzlü | 0.940 | 0.949 | 0.909 | 0.920 |
    | Kayalık | 0.954 | 0.960 | 0.932 | 0.946 |

    - C2p ile C2f arasında fark ~1 puan.
    - Kayalıkta 3 taramada kapsama 0. C2f koşusunda da 1 kez vardı, yani düzen değil renklendirici yayın sorunu (yarım nokta sayısı); açık iş.
  - **Kablo soketi yönü** (2026-12-06, Oğuzhan'ın sorusu):
    - Sensör 4:3; soket yönü görüntünün uzun kenarını belirler.
    - Beklenen: uzun kenar soket kenarına paralel. İlk fotoğrafla doğrulanmalı.
    - Hesap (C2p, sim tank, ön modül yok): iki yönde de LiDAR önündeki zemin ve kubbe %100 görülüyor. Tam önde zemin tankın ön kenarından (x 0.62) itibaren görülüyor.
      - Eşit uzaklık mercekte uzun kenar yatayken LiDAR'ın hemen altında ~4 cm'lik şerit kesiliyor.
      - Eşit katı açı mercekte daire sensöre sığdığı için yön fark etmiyor.
    - Öneri: **soket aşağı, tanka doğru** (uzun kenar yatay, sim düzeniyle aynı). Kablo en kısa yoldan aşağı iner ve merceğin önüne geçmez.
    - Görüntü ters çıkarsa yazılımda çevrilir; kapsama değişmez.
    - Tankı görmek önü görmeyi engellemez: kamera tankın ön kenarında ya da önünde olduğu sürece tank yalnız arkayı ve altı kapatır.
  - **Soket LiDAR'a doğru: düzen C2q** (Oğuzhan, 2026-12-06: kablolar tek yerden tanka girsin; "eskisi gibi devam edelim"):
    - C2p'nin kartları 90° döndürülmüş hali; uzun kenar dikey.
    - Canlı pilot (sayılmaz, `~/ika_r18_runs/color015p`):

      | Arazi | Kapsama medyanı | Dilim en küçüğü | < 0.80 payı |
      |---|---|---|---|
      | Pürüzlü | 0.946 | 0.916 | 0.013 |
      | Kayalık | 0.954 | 0.928 | 0.029 |

    - C2p ile aynı, C2f'den ~1 puan farklı. **Benimsenen montaj önerisi C2q.**
    - **Sayılan doğrulama EXP_COLOR_015 (2026-12-06): 4 arazide 4/4 GEÇTİ** (kapsama medyanı 0.941–1.000, 0.80 altı pay ≤ 0.038, hız 0.68–0.89 tarama/sim s). İlk deneme EXP_COLOR_014 renklendiricinin kare tamponu yüzünden düşmüştü (montajdan değil); tampon düzeltildi.
    - Dikkat: 45° dönük kartın soketli iç kenarı ~1 cm öne gelir. Şerit kablo hemen plakaya kıvrılmalı, lazer düzleminin önüne geçmemeli.
    - Kart ölçüsü: Waveshare tablosu 25 × 24 mm.
  - **LiDAR konumu benimsendi** (Oğuzhan, 2026-12-06 19:05: "senle en son konuştuğumuz gibi lidar konumu ve kameraların konumu ona göre"):
    - Yer: tankın ön üstünde dik plaka, `base_link` (0.68, 0, 0.466) m, kubbe öne. Kameralar C2q.
    - Bu bir tasarım değeridir, ölçülmüş montaj değildir. Kurulumda ≤ 2 cm ölçülür; fark çıkarsa yeni değerlerle sim yeniden koşulur.
    - Ön modül yüksekliği hâlâ bilinmiyor.
- Konum değişirse yeni değerlerle sim yeniden koşulur.

## 1. Kamera görüntü veriyor mu? (masa, tek kamera)

1. Jetson kapalıyken kabloyu tak. Waveshare: metal yüz soğutucuya bakar.
2. Aç. Kamera görünmüyorsa:
   - `sudo /opt/nvidia/jetson-io/jetson-io.py` → CSI bağlayıcısını yapılandır → uyumlu donanım → "Camera IMX219 Dual" → kaydet ve yeniden başlat.
   - Seçenek adları karta ve JetPack'e göre değişir.
3. `ls /dev/video*`: iki kamerada `video0` ve `video1` beklenir.
4. Ekranlı deneme: `DISPLAY=:0.0 nvgstcapture-1.0 --sensor-id=0`, sonra `--sensor-id=1`.
5. Görüntü kırmızımsıysa Waveshare'in `camera_overrides.isp` dosyası kullanılır:
   ```
   wget https://files.waveshare.com/wiki/common/Camera_overrides.tar.gz
   tar zxvf Camera_overrides.tar.gz
   sudo cp camera_overrides.isp /var/nvidia/nvcam/settings/
   sudo chmod 664 /var/nvidia/nvcam/settings/camera_overrides.isp
   sudo chown root:root /var/nvidia/nvcam/settings/camera_overrides.isp
   ```
6. Forumda bilinen sorunlar:
   - bazı Orin Nano/NX kartlarında CAM0 çalışmıyor, CAM1 çalışıyor;
   - kablo yönü ters takılmış;
   - `nvarguscamerasrc` "no cameras available" hatası veriyor (aygıt ağacı yapılandırılmamış).
   - Önce iki portu tek tek dene.

## 2. Hangi kipler var, mercek modeli ne? (ilk gün, tek fotoğraf)

- `nvarguscamerasrc` açılışta sensör kiplerini yazar. Simde kullanılan kipler: 3264 × 2464 (~21 fps) ve 1640 × 1232. Gerçek listeyi kayda yaz.
- Tam kipte tek kare kaydet:
  ```
  gst-launch-1.0 nvarguscamerasrc sensor-id=0 num-buffers=30 ! \
    'video/x-raw(memory:NVMM),width=3264,height=2464,framerate=21/1' ! nvjpegenc ! multifilesink location=cam0_%02d.jpg
  ```
- **Mercek modeli bu fotoğraftan anlaşılır (kalibrasyondan önce).** Odak 0.87 mm, piksel 1.12 µm, 200° daire:

| Model | Daire çapı | Tam kip (yükseklik 2464 px) | 1640 × 1232 kipi |
|---|---|---|---|
| Eşit uzaklık (r = f·θ) | 3.04 mm | ≈ 2710 px: dairenin **üstü ve altı kesik** | ≈ 1356 px, kesik |
| Eşit katı açı (r = 2f·sin(θ/2)) | 2.67 mm | ≈ 2380 px: daire **tam sığar**, üstte ve altta ince siyah şerit | ≈ 1190 px, sığar |

  Sim düzeni (C2f) şimdilik eşit uzaklık varsayıyor. Kalibrasyon ikisini de karşılar (EXP_COLOR_012 C).
- Aydınlık, düz bir duvara bakan bir karede dairenin kenarlarını ölç ve kayda yaz.

## 3. ROS 2'ye bağlama

İki kameranın görüntüsü, sensör zaman damgasıyla ROS 2 Humble'a alınmalı. Seçenekler:

- **Isaac ROS Argus Camera:** NVIDIA'nın Humble/Jetson paketi. Belgelerinde IMX219 modülleri listeleniyor. Kurulumu Isaac ROS deposu ve JetPack sürümüne bağlı. Forumda "nvgstcapture çalışıyor, Argus düğümü çalışmıyor" vakası var.
- **GStreamer (`nvarguscamerasrc`) + küçük bir yayıncı düğüm:** `gscam2` ya da OpenCV GStreamer ile kendi düğümümüz. Orin + Humble'da `gscam2` için doğrulanmış bir örnek bulunamadı.
- **Öneri:** önce Argus düğümünü dene. Çalışmazsa kendi küçük düğümünü yaz: iki `nvarguscamerasrc` hattı ve zaman damgası.

**Sözleşme notu:**

- Gerçek kamera konu adları, çerçeveleri ve QoS'u ROS sözleşmesi 1.6.0'da (ADR) tanımlanacak; burada uydurulmaz.
- Simdeki `/sim/r17/cam/<ad>/image` yalnız simülasyon gösterim konusudur.

## 4. Kalibrasyon

1. **İç kalibrasyon, kamera başına:**
   - Düz bir dama tahtası kullan. Kare sayısını ve kare boyunu ölçüp yaz; örn. 9 × 6 iç köşe, 5 cm.
   - Renklendirmede kullanılacak kipte 30 keskin görüntü çek. Tahta 0.3–1.5 m'de olsun; merkez ve **dış halka** dahil, dört yandan, eğik.
   - Çalıştır: `ros2_ws/src/rover_colorization/scripts/r17_intrinsic_calib.py IMAGES out.yaml --cols 9 --rows 6 --square 0.05`.
   - Çıktıyı denetle:
     - RMS ≤ 0.5 px;
     - k1 ≈ −0.04 ise eşit katı açı, ≈ 0 ise eşit uzaklık;
     - daire ≈ 200°.
2. **LiDAR–kamera dış kalibrasyonu:**
   - Mevcut araçlar: `calibrate.py`, `refine_rig`, GUI'de "bütün rig" düğmesi (EXP_COLOR_002).
   - Montaj konumu ≤ 2 cm doğrulukla ölçülmeli. 5 cm hatada test düştü (EXP_COLOR_005).
   - Gökyüzüne ya da yalnız düz zemine bakan kamera kalibre edilemez; yakında yapı gerekir.
3. **Kayıt:** iç ve dış değerler platforma özgü kalibrasyon dosyasına yazılır, ölçüm tarihiyle. Uydurma değer yazılmaz.

## 5. Zaman ve hareket

- IMX219 rolling shutter'dır; satıcı sayfalarında harici tetik yok.
- Renklendirici, görüntü ile tarama arasındaki araç hareketini odometriyle telafi ediyor (`drive.compensated`). Kamera başına her taramaya en yakın kareyi seçiyor (EXP_COLOR_013).
- Damganın sensörden gelmesi önemli. Argus bunu veriyorsa kullanılmalı; ROS alım zamanı gecikme ekler.

## 6. Jetson'da süre (ölçülmedi)

- Bu masaüstünde yoğun renklendirme tarama başına 1.3–1.6 s sürdü (EXP_COLOR_013). Jetson Orin NX'te daha yavaş olabilir.
- Plan (R17):
  - asıl ürün görev sonrası renklendirme: kayıttan, süre sınırı yok;
  - canlı renklendirme gösterim içindir. Gerekirse `--dense 0` (yalnız LiDAR noktaları) ya da düşük `--hz`.
- İlk ölçüm: bir kayıt dosyasını Jetson'da `r17_live_colorize.py` ile oynatıp tarama süresini yaz.

## Kaynaklar

- Waveshare IMX219-X Jetson kılavuzu: https://docs.waveshare.com/IMX219-X-Camera/Jetson-Guide
- Arducam Jetson kamera bağlayıcısı ve pin dizilimi: https://docs.arducam.com/Nvidia-Jetson-Camera/type-and-pinout-mipi-csi-2/
- NVIDIA forum, Orin'de 15→22 kablo: https://forums.developer.nvidia.com/t/does-this-work-as-csi-camera-connector-for-orin-nano/285284
- NVIDIA forum, Orin Nano CAM0 sorunu: https://forums.developer.nvidia.com/t/cam0-csi-port-on-jetson-orin-nano-not-working-with-imx219-sensor/373796
- NVIDIA forum, Argus düğümü çalışmıyor ama nvgstcapture çalışıyor: https://forums.developer.nvidia.com/t/isaac-ros-argus-camera-failing-while-nvgstcapture-1-0-working/338257
- Isaac ROS Argus Camera: https://nvidia-isaac-ros.github.io/v/release-2.1/repositories_and_packages/isaac_ros_argus_camera/index.html
- Mağaza okumaları ve kablo seçenekleri: `r17_real_cameras.yaml`
