# Virtual Development Until Hardware Arrives

Bu plan, fiziksel donanım eksikken sistemin beklemeden geliştirilebilmesini ve donanım geldiğinde üst katmanların yeniden yazılmamasını hedefler.

## Ana Kural

Fake data, Gazebo, kayıtlı veri ve gerçek donanım aynı üst seviye sözleşmelere bağlanır. Değiştirilebilir katman sürücü/adaptör katmanıdır.

Current state is stages 1–7 through Fake/Gazebo/replay only. No physical hardware or accepted exact BOM exists. Hardware/CAD-matched and real-device stages are future gates activated only after Oğuzhan updates the canonical hardware state.

```text
Fake publisher ----\
Gazebo plugin ------> ROS2 interface -> autonomy / AI -> gateway -> MQTT/API -> Ground Station
Recorded replay ---/
Real driver -------/
```

Topic, frame, mesaj, görev ve telemetri anlamı ortam değişince keyfi olarak değişmemelidir.

## Aşamalar ve Çıkış Ölçütleri

| Aşama | Ana çıktı | Çıkış ölçütü |
| --- | --- | --- |
| 0. Interface-first | Draft topic, frame, mission, telemetry ve AI sözleşmeleri | Örnek mesajlar parse ediliyor; TBD alanlar açık |
| 1. Fake data | Telemetri, görev cevabı, AI event ve hata üreteçleri | Ground Station uçtan uca fake akışı gösterebiliyor |
| 2. Generic tracked sandbox | Simulation-only tracked base (Fortress TrackedVehicle), odometry and placeholder sensors | Model spawn oluyor; clock/TF/contract flow works; not accepted as CAD-matched twin |
| 3. Otonomi | Simulation-only SLAM/localization, Nav2, obstacle avoidance, waypoint | Tekrarlanabilir dünyada hedefe ulaşma testleri geçiyor |
| 4. AI/perception | Sanal kamera veya replay girdisi, detection/event çıkışı | Versiyonlu model çıktısı ROS2 ve UI'a ulaşıyor |
| 5. Gateway + Ground Station | MQTT/WebSocket görev, telemetri, durum, log akışı | UI -> rover sim -> UI senaryosu tamamlanıyor |
| 6. Hata ve performans | Sensör kaybı, gecikme, bağlantı kesilmesi, düşük hız senaryoları | Sistem güvenli durum ve anlaşılır hata üretiyor |
| 7. Future hardware/CAD-matched twin | Selected BOM + Ahmet's CAD + per-component behavior adapters | Oğuzhan state update; BOM/CAD/Xacro revisions traceable; geometry and interfaces pass acceptance |
| 8. Recorded/bench | Rosbag/replay ve tekil gerçek cihaz masa testi | Gerçek sürücü aynı interface'i sağlıyor |
| 9. Gerçek rover | Sensör, motor, ağ ve güvenlik entegrasyonu | Kontrollü saha kabul testleri geçiyor |

Bir aşama tamamen bitmeden sonraki aşamaya prototip başlanabilir; ancak tamamlanma iddiası çıkış ölçütüne dayanmalıdır.

## Teknik Bölüm Bazlı Sanal Çıktılar

### Rover Core - Oğuzhan

- Rover description ve Gazebo ana bringup entegrasyonu.
- Simüle LiDAR, IMU, odometry, GNSS ve araç kontrol adaptörleri.
- TF, state estimation, SLAM/localization, Nav2 ve waypoint akışı.
- Gateway'in ROS2 tarafı ve donanıma geçiş adaptör sınırları.
- Otonomi ve araç davranışı test senaryoları.

### AI / Perception - İlker ve Baran

- Sanal kamera ve kayıtlı görüntüyle inference pipeline.
- Detection/segmentation output and stable Interface v1 adapter; other AI tasks are optional after a scoped hypothesis.
- Dataset/model/config versiyon kaydı.
- Jetson'a geçmeden önce masaüstü doğrulama; daha sonra ONNX/TensorRT ölçümü.
- İlker ile Baran arasındaki kesin alt görev paylaşımı `TBD` kalmalı; her işte gerçek görev sahibi `ai_perception/ACTIVE_TASK.md` içinde açıkça belirlenmelidir.

### Ground Station - Zeynep

- Fake rover servisi ve interface örneklerinden Ground Station geliştirme.
- Harita, waypoint, görev, telemetri, sistem durumu, AI event, log ve görev geçmişi.
- MQTT/WebSocket bağlantısı ve bağlantı kaybı davranışı.
- Kişisel rover kimliğiyle Gazebo entegrasyonu; daha sonra ortak entegrasyon profili.

### Mekanik Girdiler - Ahmet Bağcı liderliğindeki ekip

- Ahmet mekanik liderdir; Sümeyye ve kurulacak ekip onun altında çalışır.
- Frozen BOM'a göre rover ölçüleri, sensör mount konumları, bağlantı bölgeleri ve ağırlık dağılımı girdileri.
- Digital twin için sadeleştirilmiş görsel/collision mesh teslimleri.
- Modül bağlantı hacimleri ve hareket/çarpışma sınırları.
- CAD kaynak sürümü ile simülasyona aktarılan mesh sürümünün izlenmesi.

### Elektrik / Elektronik - Nisa

- Güç, BMS, DC-DC, E-stop ve elektrik arızalarının sanal durum modeli: sorumlu Nisa; exact değerler hardware evidence gelene kadar TBD/simulation-only.

### Açık Roller

- Yarışma/operasyon gereksinimlerinin test senaryosuna dönüştürülmesi: sorumlu TBD.

## Sanaldan Gerçeğe Değişim Tablosu

| Sanal kaynak | Gerçek kaynak | Korunacak sözleşme |
| --- | --- | --- |
| Gazebo LiDAR plugin'i | LiDAR driver | Point cloud/scan anlamı, frame, timestamp, QoS kararı |
| Gazebo front RGB camera | Physical front RGB driver | Image, camera info, frame and time |
| Gazebo IMU | IMU driver | Ölçüm eksenleri, frame, covariance politikası |
| Simüle GNSS | GNSS/RTK driver | Fix/status, koordinat ve zaman anlamı |
| Simüle odometry/encoder | Encoder/MCU/estimator | Odometry ve transform sorumluluğu |
| Simüle araç controller | Motor driver/MCU | Araç komutu, limitler, watchdog ve güvenli duruş |
| Fake battery/health | BMS ve diagnostics | Telemetri alanları ve hata seviyeleri |
| Sanal kamera/replay AI | Gerçek kamera/LiDAR AI | AI mesaj şeması, model/config sürümü |

Kesin topic isimleri ve mesaj türleri interface belgesinde tutulur; bu tablo tek başına sözleşme değildir.

## Donanım Gelmeden Yapılacak Hata Testleri

- Sensör topic'inin kesilmesi veya donması.
- Eski timestamp ve düzensiz yayın hızı.
- TF kopması.
- GNSS yok veya düşük kalite durumu.
- MQTT bağlantı kaybı ve yeniden bağlanma.
- Ground Station kapanıp açıldığında durum toparlama.
- AI node gecikmesi veya model yükleme hatası.
- Navigation goal iptali ve yeniden planlama.
- Araç komut watchdog'u ve güvenli duruş.
- Modül bulunamadı veya capability kayboldu olayı.

Fiziksel güvenlik davranışı yalnızca simülasyon sonucu ile onaylanmış sayılmaz; gerçek donanımda yetkili ve kontrollü test gerekir.

## Donanıma Geçiş Kapısı

Bir gerçek sensör veya aktüatör sisteme bağlanmadan önce:

- Simüle eşdeğerinin interface'i yazılı olmalı.
- Gerçek driver'ın yayınlayacağı/tüketeceği sözleşme belirlenmeli.
- Kayıtlı veri veya masa testi planı bulunmalı.
- Güç ve fiziksel güvenlik kontrolü tamamlanmalı.
- Geri dönüş ve güvenli kapatma yöntemi bilinmeli.
- İlgili teknik bölüm alanında aktif görev, test ve devir kayıtları güncel olmalı.

Amaç fiziksel modeli kusursuz taklit etmek değil; yazılım davranışını, entegrasyon sınırlarını ve hata akışlarını donanım gelmeden olgunlaştırmaktır.
