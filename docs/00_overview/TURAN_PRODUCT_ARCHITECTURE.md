# TURAN BARS — Ürün Mimarisi ve Kapsam Sınırı

Durum: Oğuzhan'ın 2026-11-04 ürün yönü; gereksinim/tasarım kararıdır, uygulanmış özellik listesi değildir. Teknik durum [PROJECT_STATUS.md](../../PROJECT_STATUS.md), fiziksel durum [CURRENT_HARDWARE_STATE.md](../03_hardware/CURRENT_HARDWARE_STATE.md), çalışan arayüzler [Interface v1](../10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md) ile doğrulanır.

## Kimlik ve hedef

- **TURAN Robotics** ekip/marka; slogan **Engineering the Future of Autonomy**.
- **TURAN BARS** modüler otonom paletli kara aracı ürün yönü; repository adı `IKA` kalır. **TURAN Ground** yer istasyonu ürün adı. Önceki BÖRÜ adı tarihsel marka bağlamıdır.
- Okul/Senior Design yazılım gösteriminin doğrulama kapsamı simülasyondur. Kısmi paletli fiziksel platform ekipte `reported_present_unverified` durumundadır; otonom sürüş, sensör kurulumu veya elektrik kabulü kanıtı değildir. Fiziksel prototip, güvenlik ve donanım kapıları geçilirse ayrı doğrulama hattıdır.
- Uzun vadeli vizyon: modüler UGV, araştırma/çevre verisi toplama, robot kol gibi farklı görev modülleri, başka UGV/UAV ile koordinasyon ve yarışmalar. Bunlar mevcut SDP kabul kriteri veya mevcut donanım değildir. Drone Dock da ileriki dönem fikridir.

## Üç sistem

| Sistem | Sabit mi? | Sorumluluk | Güncel kanıt sınırı |
| --- | --- | --- | --- |
| Ana paletli platform | Evet | Şasi/palet/tahrik, Jetson, güç/koruma, düşük seviye kontrol, özel IP bağlantı ve fiziksel güvenlik | R1-R5 L1 Gazebo modeli; fiziksel parça kimlikleri ve güvenlik kabulü eksik |
| Temel algılama ve otonomi | Evet | Tek 3B LiDAR, IMU, odometri, GNSS/RTK, minimum ön RGB; SLAM, 3B harita, 2D/2.5D navigasyon, güvenli kontrol | Sim topic'leri vardır; Airy 96, UM982 ve çoklu kamera henüz aday/plan |
| Çıkarılabilir görev modülü | Göreve göre | Mekanik kilit, korumalı güç/veri, kimlik/health ve görev yeteneği; ilk ürün hedefi zemin araştırma modülü | Mevcut `SurveyArea` mantıksal sözleşmesi ve sentetik dedektör; fiziksel modül, CAN tanıma ve otomatik profil değişimi uygulanmadı |

Temel navigasyon, görev modülü sökülüyken de çalışmalıdır. Modül takıldığında kimlik tek başına çalıştırma izni değildir: kilit, güç, veri, sağlık, kalibrasyon ve görev güvenliği ayrı kontrol edilir. Modül çıkarılması veya arızası modüle bağlı görevi durdurur; paletli temel platformun güvenli hareket zincirini atlamaz. Ayrıntı [Modül Standardı](../09_modules/module_standard.md).

## Bugünkü arayüz ile hedef ürün arasındaki ayrım

Bugün frozen ROS 2 Humble/Jammy/Fortress/CycloneDDS, REP-103 TF, mevcut `/sensors/*`, `SurveyArea`, Nav2 ve Gateway MQTT 1.1.0/payload 1.0.0 geçerlidir. Fake/Gazebo/Physical aynı outward logical contract'ı korur. Yeni kamera frame'leri, modül topic'leri, GNSS heading alanları, pause/resume/no-go komutları veya map-chunk protokolü bu belgeyle yürürlüğe girmez; uygulanmadan önce ADR, canonical contract/config, schema/example ve testlerin birlikte revizyonu gerekir.

TURAN Ground için hedef deneyim operatör merkezli operasyon, görev planlama, renkli 3B harita, modüller, veri/raporlar ve ayarlar bölümleridir. Konsept ekranlardaki panorama, RTK FIX, pil voltajı, modül tanıma, 3B nokta sayısı ve görevin canlı çalışması örnek görselleştirmedir. Geçerli durum [TURAN Ground Gereksinimleri](../07_ground_station/TURAN_GROUND_REQUIREMENTS.md) içinde özellik bazında ayrılır.

## Uçtan uca hedef akış

```text
Operatör (TURAN Ground)
  -> FastAPI / RoverTransport -> MQTT komutu -> Rover Gateway
  -> doğrulanmış yüksek seviyeli Nav2 / SurveyArea görevi
  -> temel sensörler + güvenli araç kontrolü
  -> görev modülü varsa kimlik/kilit/health/kalibrasyon kapısı
  -> 3B harita + 2D/2.5D rota + gözlem/şüpheli bulgu
  -> MQTT küçük kritik durum/olay; video ayrı; 3B harita düşük öncelikli ayrı aktarım
  -> Ground ekranları ve sürümlü rapor
```

Zemin taramasında `suspected_hazard` yalnız şüpheli bulgudur; `scanned_no_indication` güvenli veya temiz arazi değildir. Uygun alternatif rota varsa sistem izinli kapsamı sürdürür; yoksa `partial`/`unreachable` raporlar. Gerçek patlayıcı/mayınlı alanlarda öğrenci tarafından saha denemesi bu kapsamda değildir.

## Tasarım kaynakları ve açık kararlar

- [Sensör ve fiziksel yerleşim](../03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md): Airy 96 öne yatay aday montaj, iki UM982 onboard anteni, ayrı RTK düzeltme kaynağı, kamera/IMU/encoder sınırları.
- [Modül Standardı](../09_modules/module_standard.md): mekanik/elektrik/CAN veya Ethernet seçimi, tanıma ve Nav2 profil kapısı.
- [TURAN Ground Gereksinimleri](../07_ground_station/TURAN_GROUND_REQUIREMENTS.md): ekranlar, görev komut matrisi, video/harita aktarımı.
- [Simülasyon doğrulama planı](../11_testing/TURAN_PRODUCT_VALIDATION.md): görseldeki hedeflerin hangi deneyle kanıtlanacağı.

Ürün hedefi belirlenmiş olsa da kameraların sayısı/lensleri, Airy montajının üretici uyumu ve kör alanı, UM982/RTK düzeltme bağlantısı, düşük seviye MCU rolü (mevcut ESP32 sınıfı stok mu, doğrulanmamış STM32 ipucu mu; [inventory](../03_hardware/inventory.md)) ve protokolü, modül konektörü/CAN profili, güç değerleri, video kodeği, çevrimdışı harita ve 3B veri biçimi hâlâ TBD veya adaydır.
