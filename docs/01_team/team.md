# Team and Responsibilities

## Çekirdek Ekip

| Kişi | Ana rol | Sorumluluk alanı |
| --- | --- | --- |
| Oğuzhan | Autonomous Robotics + Embedded/Hardware Integration | ROS2, LiDAR, SLAM, mapping, localization, GNSS/RTK, IMU, sensor fusion, Nav2, path planning, obstacle avoidance, waypoint autonomy, motor/vehicle integration, Gazebo testleri, saha entegrasyonu |
| İlker | AI/Perception | Object detection, segmentation, terrain analysis, anomaly detection, dataset, fine-tuning, model optimizasyonu |
| Baran | AI/Perception | İlker ile birlikte AI/perception pipeline, Gazebo ve gerçek kamera/LiDAR entegrasyonu |
| Zeynep | Ground Station / Backend / IoT / Remote Communication | React frontend, FastAPI backend, MQTT, WebSocket, harita, görev yönetimi, telemetri, sistem durumu, loglar, görev geçmişi |
| Sümeyye | Mechanical Design & Module Integration | Mekanik entegrasyon, sensör/elektronik mount'ları, modüler bağlantı noktaları, arka çeki sistemi, üst/ön/alt mekanik arayüzler, CAD, üretim koordinasyonu, ağırlık dağılımı |
| Tuna Çakar Hoca | Akademik danışman | Teknik/akademik yönlendirme, proje değerlendirmesi, rapor ve sunum geri bildirimi |

Teknik bölüm bazlı güncel durum ve iş günlükleri [../../workspaces/README.md](../../workspaces/README.md) altında tutulur. Bu tablo kişi rollerini tanımlar; güncel ilerleme için ilgili bölümün `STATUS.md` ve `ACTIVE_TASK.md` kayıtları esas alınır.

## Değişiklik Notu

Altay ekipten çıkmıştır. AI/perception tarafında İlker ile birlikte Baran görev alacaktır.

## Açık Roller

### Elektrik / Elektronik Entegrasyon

Status: TBD / Need decision

Muhtemel sorumluluklar:

- Güç dağıtımı.
- DC-DC seçimi.
- Sigorta, kontaktör, E-stop.
- EMI ve kablolama düzeni.
- Konektör standardı.
- CAN/UART/Ethernet fiziksel altyapısı.
- Modül power/data standardı.

### Operasyon / Yarışma / Fon / Sponsor Takibi

Status: TBD / Need decision

Muhtemel sorumluluklar:

- TEKNOFEST takibi.
- TÜBİTAK takibi.
- Yarışma şartnameleri.
- Burs/fon başvuruları.
- Rapor ve dokümantasyon takibi.
- Sponsor görüşmeleri.
- Satın alma takibi.
- Toplantı notları.

## Sorumluluk Sınırı Prensibi

Her ekip alanı kendi çıktısını üretebilir, fakat arayüzler ortak tutulmalıdır:

- Ground Station, rover'a MQTT/API sözleşmesi üzerinden bağlanır.
- AI çıktıları ROS2 topic veya event olarak standardize edilir.
- Otonomi sistemi gerçek sensör ile simülasyon sensörünü aynı interface ile tüketmeye çalışır.
- Mekanik modül tasarımı güç/veri/yazılım kimliği standardıyla uyumlu olmalıdır.
- Ortak dosya değişiklikleri [../04_software/file_ownership_and_conflict_policy.md](../04_software/file_ownership_and_conflict_policy.md) uyarınca tek aktif sahip ile yürütülmelidir.
