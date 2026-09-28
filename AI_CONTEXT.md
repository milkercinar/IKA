# AI Context - İKA Modüler Otonom Rover Platformu

Bu dosya AI araçları ve benzeri AI araçlarının projeyi klasörü açar açmaz anlaması için tek kaynaklı bağlam dosyasıdır. İnsan-okunur ayrıntılar `docs/` altında tutulur; bu dosya proje hafızasının hızlı indeksidir.

## 1. Proje Kimliği

Proje adı: İKA

Önerilen ifade:

- Modüler Otonom Keşif ve Görev Roverı
- Modüler Otonom Rover Platformu

Temel amaç: Paletli bir kara platformunu; otonom hareket, haritalama, çevre algılama, görev modülleri ve yer istasyonu bağlantısı olan genişletilebilir bir rover sistemine dönüştürmek.

Sistem katmanları:

```text
Base Platform -> Autonomy Core -> Intelligence Layer -> Mission Modules
```

Genel veri akışı:

```text
Sensors -> ROS2/Jetson -> SLAM/localization/navigation -> AI/perception
-> vehicle control -> Rover Gateway -> MQTT/4G -> Ground Station
```

ROS2 rover iç dili, MQTT/API rover dış dünya dili olarak düşünülmektedir. Video için MQTT kullanılmamalı; WebRTC veya RTSP değerlendirilmelidir.

## 2. Ekip ve Roller

Çekirdek teknik ekip:

- Oğuzhan: Autonomous Robotics + Embedded/Hardware Integration.
- İlker: AI/Perception.
- Baran: AI/Perception. Altay ekipten çıktıktan sonra AI tarafına Baran dahil oldu.
- Zeynep: Ground Station / Backend / IoT / Remote Communication.
- Sümeyye: Mechanical Design & Module Integration.
- Tuna Çakar Hoca: Akademik danışman.

Açık veya netleşmesi gereken roller:

- Elektrik/elektronik entegrasyon rolü: TBD / Need decision.
- Operasyon, yarışma, fon, rapor ve sponsor takip rolü: TBD / Need decision.

## 3. Mevcut ve Eksik Donanım

Mevcut olduğu bilinenler:

- Hazır paletli rover kasası.
- Güçlü motorlar ve motor sürücüleri.
- Batarya.
- Jetson Orin Nano.
- 3D LiDAR.
- Bazı ek LiDAR sensörleri.

Eksik ana donanımlar:

- GNSS/RTK.
- RGB kamera.
- Stereo kamera: opsiyonel veya sonraki aşama.
- 4G modem.
- Telemetri altyapısı.
- NVMe SSD.

Elektrik/elektronik kararları:

- Güç dağıtımı, DC-DC, sigorta, kontaktör, E-stop, EMI, kablolama ve konektör mimarisi TBD.
- CAN/UART/Ethernet fiziksel altyapı standardı TBD.
- Modül power/data standardı TBD.

## 4. Yazılım Mimarisi

Rover tarafı:

- ROS2 ana omurga.
- Jetson Orin Nano üzerinde otonomi, algılama ve gateway süreçleri.
- Nav2, SLAM/localization, sensor fusion ve motor kontrol entegrasyonu.
- Gerekirse MCU/encoder katmanı.

Yer istasyonu tarafı:

- React frontend.
- FastAPI backend.
- WebSocket ile canlı UI güncellemeleri.
- MQTT ile rover komut/telemetri akışı.
- SQLite veya PostgreSQL.
- MapLibre veya Leaflet + OSM.
- WebRTC veya RTSP canlı kamera akışı.
- ROS2 bağlantısı doğrudan değil, gateway üzerinden olmalıdır.

## 5. Ground Station Görevleri

Zeynep Ground Station uygulamasını önce fake data ve Gazebo ile geliştirecek, sonra gerçek donanıma bağlayacak.

Beklenen fonksiyonlar:

- Harita gösterimi.
- Hedef/waypoint seçme.
- Görev gönderme.
- Canlı kamera.
- Telemetri.
- Sistem durumu.
- AI tespitleri.
- Loglar.
- Görev geçmişi.

Haritadan hedef seçme akışı:

```text
UI lat/lon seçer
-> backend mission JSON oluşturur
-> MQTT rover/<id>/command/... topic'ine yollar
-> Jetson Rover Gateway MQTT<->ROS2 bridge görevi ROS2 navigation goal'a çevirir
-> rover telemetriyi MQTT ile geri yollar
-> backend WebSocket ile UI'a aktarır
```

## 6. AI / Perception

İlker ve Baran birlikte AI/perception tarafını yürütecek.

Planlanan kapsam:

- Hazır pretrained modellerin kullanımı.
- YOLO vb. object detection yaklaşımları.
- Kendi datasetleriyle fine-tuning.
- Segmentation.
- Terrain analysis.
- Anomaly detection.
- Jetson Orin Nano üzerinde ONNX/TensorRT optimizasyonu.
- ROS2 çıktıları: örnek olarak `/ai/detections`, `/ai/terrain`, `/ai/events`.

Test stratejisi:

- Gazebo sanal kamera ve sensörleriyle pipeline test.
- Kayıtlı veriyle offline test.
- Gerçek kamera ve LiDAR ile entegrasyon.

## 7. Otonomi / Rover Core

Oğuzhan ana rover otonomi ve gömülü/donanım entegrasyonunu büyük ölçüde üstlenecek.

Kapsam:

- ROS2 mimarisi.
- LiDAR entegrasyonu.
- SLAM.
- Mapping.
- Localization.
- GNSS/RTK + IMU + LiDAR + encoder entegrasyonu.
- Sensor fusion.
- Nav2.
- Path planning.
- Obstacle avoidance.
- Waypoint autonomy.
- Motor/vehicle integration.
- Gerekirse MCU/encoder entegrasyonu.
- Gazebo testleri.
- Saha entegrasyonu.

## 8. Simülasyon Stratejisi

Gazebo ortak simülasyon ve test ortamıdır.

Yaklaşım:

```text
Fake data -> Gazebo -> recorded/bench test -> gerçek rover
```

Temel prensip: Gerçek donanım geldiğinde aynı interface contract korunmalıdır. Ground Station, AI ve rover gateway sahte veriyle başlasa bile gerçek sistemde aynı komut/telemetri ayrımıyla çalışmalıdır.

Donanımlar gelene kadar geliştirme varsayılan olarak sanal ortamda yürütülecektir. Sıralama:

1. Interface sözleşmesi ve fake publisher/client.
2. Gazebo digital twin ve simüle sensörler.
3. Kayıtlı veri/rosbag replay ve hata senaryoları.
4. Masaüstü/bench emülasyonu.
5. Gerçek sensör ve araç adaptörleri.

Simülasyon ile gerçek donanım arasında değişmesi gereken bölüm sürücü/adaptör katmanıdır; üst katman topic, frame, görev, telemetri ve AI sözleşmeleri korunmalıdır.

Paralel geliştirmede her kişi ayrı ROS domain, Gazebo partition ve rover kimliği kullanır. Ayrıntılar:

- [docs/08_simulation_gazebo/setup_and_usage.md](docs/08_simulation_gazebo/setup_and_usage.md)
- [docs/08_simulation_gazebo/multi_user_profiles.md](docs/08_simulation_gazebo/multi_user_profiles.md)
- [docs/08_simulation_gazebo/virtual_development_until_hardware.md](docs/08_simulation_gazebo/virtual_development_until_hardware.md)

## 9. Modüler Vizyon

Ana rover genel amaçlı platformdur. Modüller ön, arka, üst, alt veya yan bölgelere bağlanabilir.

Standart modül interface'i:

- Mekanik bağlantı.
- Güç hattı.
- Veri hattı.
- Yazılım kimliği.
- Capability bildirimi.

Muhtemel veri hatları:

- CAN.
- Ethernet.
- UART.

Kesin teknik değerler TBD.

Ana modüller:

- Drone Dock: 2. dönem projesine atıldı. Rover arkasına çekiyle bağlanan, ayrı enerji/batarya taşıyan dock. Drone otonom kalkış, keşif/haritalama/gözlem, geri dönüş, hassas iniş ve şarj yapar. Rover ile sürekli iletişim kurar.
- Kumsal Temizleyici: Arkadan çekilen veya bağımsız tahrik destekli olabilir. Kumu ve atıkları toplar, elek ile kumu geri bırakır, atığı hazneye alır.
- Zemin/Tehlikeli Nesne Tarama: Ön/alt/yan sensörlerle belirli koordinatlarda anomali/hedef tarama. Tehlikeli gerçek kullanım yalnızca yetkili uzmanlık ve izinli ortamda; prototip inert hedefler veya simülasyonla yapılmalıdır.
- Robot Kol + Numune Toplama: Üste takılan manipülatör ve numune haznesi. Nesneyi alır, kaydeder, konum/görüntü/analizle ilişkilendirir.

Gelecek modüller:

- Yangın müdahale.
- Çevresel sensör paketi.
- Termal keşif.
- Kargo.
- Tarım.

## 10. Sunum Vizyonu

Önerilen sunum akışı:

1. Genel Proje Vizyonu.
2. Temel Rover Platformu.
3. Sistem Mimarisi.
4. Otonomi/Haritalama.
5. AI/Algılama.
6. Yer İstasyonu.
7. Modüler Görev Sistemleri.
8. Final Görev Senaryosu.
9. Yol Haritası.

Yöneticiye anlatılacak ana cümle:

> Tek bir rover, farklı görevler için farklı modüller.

## 11. Kesinleşenler

- ROS2 rover iç dili olacak.
- Gazebo ortak test/simülasyon ortamı olacak.
- Ground Station gerçek donanım gelmeden fake data ve Gazebo ile geliştirilecek.
- İlker + Baran AI/perception tarafında birlikte çalışacak.
- Zeynep Ground Station tarafını üstlenecek.
- Oğuzhan otonomi + donanım entegrasyon merkezinde olacak.
- Sümeyye mekanik entegrasyon ve modül bağlantılarını üstlenecek.
- Drone Dock ikinci dönem modülü olarak konumlandırıldı.

## 12. TBD / Need Decision

- GNSS/RTK modeli.
- Kamera modeli.
- Stereo kameranın ilk fazda olup olmayacağı.
- 4G modem ve telemetri donanımı.
- NVMe SSD kapasitesi.
- E-stop ve güç güvenliği mimarisi.
- Elektrik/elektronik rolü ekip içinde kimde olacak?
- Operasyon/yarışma/fon/sponsor takip rolü kimde olacak?
- MQTT topic isimleri ve mesaj şemalarının son hali.
- ROS2 topic isimlerinin son hali.
- Modül fiziksel bağlantı standardı.
- Modül güç/data standardı.
- Veritabanı seçimi: SQLite mı PostgreSQL mi?
- Harita altyapısı: MapLibre mı Leaflet mı?
- Video altyapısı: WebRTC mi RTSP mi?
- Ubuntu, ROS2 ve Gazebo sürüm matrisi.
- Modern Gazebo mu Gazebo Classic mi kullanılacağı.
- Simülasyon paket adları ve kesin launch komutları.

## 13. Teknik Bölüm Bazlı Çalışma ve Proje Hafızası

Çakışmayı azaltmak ve AI oturumları arasında hafızayı korumak için teknik çalışma alanları [workspaces/README.md](workspaces/README.md) altında bölümlere ayrılmıştır:

- `rover_core`: Oğuzhan.
- `ai_perception`: İlker + Baran.
- `ground_station`: Zeynep.
- `_shared`: Planlı ortak entegrasyon.
- `_unassigned`: Sahibi veya bölümü henüz belirlenmemiş işler.

Sümeyye ve Tuna Çakar Hoca için şimdilik ayrı workspace yoktur; rolleri ve proje bilgileri `docs/` altında korunur.

Her teknik bölüm alanında şu kayıtlar bulunur:

- `STATUS.md`: Güncel seviye, tamamlananlar, devam edenler, sıradaki iş ve engeller.
- `ACTIVE_TASK.md`: O anda üzerinde çalışılan iş, planlanan dosyalar ve son kontrol noktası.
- `WORKLOG.md`: Tarihli, eklemeli çalışma günlüğü; AI ve insan katkısı ayrı yazılır.
- `HANDOFF.md`: Başka kişiye aktarılacak arayüz, ihtiyaç, karar veya teslim.

AI araçları bu kayıtları görev başında, anlamlı kontrol noktalarında ve görev sonunda güncellemek zorundadır. Bölümde birden fazla kişi varsa gerçek görev sahibi ayrıca yazılır. Ortak dosya değişiklikleri ancak diğer bölüm alanlarındaki aktif görevlerle çakışmadığı doğrulandıktan sonra yapılır.
