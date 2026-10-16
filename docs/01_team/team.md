# Team and Responsibilities

## Çekirdek Ekip

| Kişi | Ana rol | Sorumluluk alanı |
| --- | --- | --- |
| Oğuzhan Elmas | Captain; Autonomous Robotics + Embedded/Hardware Integration | ROS 2 core, canonical Gazebo rover, LiDAR, SLAM/mapping, localization, GNSS/RTK, IMU, encoder odometry, sensor fusion, Nav2, obstacle avoidance, vehicle control, hardware bring-up ve saha entegrasyonu |
| Mustafa İlker Çınar | AI/Perception | Dataset pipeline, detection/segmentation, fine-tuning, Jetson deployment, ONNX/TensorRT; advanced intelligence later |
| Baran Azabağaoğlu | AI/Perception | İlker ile dataset, detection/segmentation, fine-tuning, deployment/optimization ve stable ROS 2 perception outputs; gerçek görev sahibi her işte ayrıca yazılır |
| Zeynep Çakır | Ground Station / Backend / IoT / Remote Communication | Tek sorumlu; React/equivalent, FastAPI, MQTT, WebSocket, map/mission, telemetry, camera, detections, logs/history ve Fake/Gazebo parity; macOS-first workflow |
| Nisa Koyak | Elektrik / Elektronik Sorumlusu | Güç mimarisi, batarya/BMS/DC-DC, protection, physical E-stop, wiring/connectors, grounding/EMI, schematics, harness ve electrical acceptance planning |
| Ahmet Bağcı | Mechanical Lead | Mechanical team formation, selected-hardware packaging, canonical CAD/production drawings, structure/manufacturability, fabrication coordination and as-built revision ownership |
| Sümeyye | Mechanical Design & Module Integration | Ahmet Bağcı'nın mekanik ekibinde CAD/mount/mesh/production and module-integration work; task ownership is recorded per assignment |
| Tuna Çakar | Akademik danışman | Teknik/akademik yönlendirme, proje değerlendirmesi, rapor ve sunum geri bildirimi |

Teknik bölüm bazlı güncel durum ve iş günlükleri [../../workspaces/README.md](../../workspaces/README.md) altında tutulur. Kişi adına AI tarafından yapılan tüm işler ise [../../people/README.md](../../people/README.md) kurallarına göre `people/<person_id>/AI_WORKLOG.md` içinde newest-first tutulur. “İlker en son ne yaptı?” gibi kişi soruları önce `people/registry.yaml` ile doğru kişiye çözülür ve kişisel günlükten cevaplanır; gerektiğinde aynı task ID ile teknik workspace kaydı çapraz kontrol edilir. Bu tablo kişi rollerini tanımlar; güncel teknik seviye için ilgili bölümün `STATUS.md` ve `ACTIVE_TASK.md` kayıtları esas alınır.

## Değişiklik Notu

2026-10-16 rol güncellemesi: Muhammed Ali Taştan artık projede değildir ve aktif kişi/runtime kayıtlarından çıkarılmıştır. Baran tekrar Mustafa İlker Çınar ile AI/Perception eş sorumlusudur. Zeynep Ground Station'ın tek sorumlusudur. Nisa Koyak Elektrik/Elektronik sorumlusu olarak eklenmiştir. 2026-10-14 kararı tarihsel kayıttır ve bu güncel kararla superseded edilmiştir.

## Elektrik / Elektronik Entegrasyon

Status: Assigned to Nisa Koyak. Current work remains `SIMULATION_ONLY`; assignment does not imply selected hardware or frozen electrical values.

Muhtemel sorumluluklar:

- Güç dağıtımı.
- DC-DC seçimi.
- Sigorta, kontaktör, E-stop.
- EMI ve kablolama düzeni.
- Konektör standardı.
- CAN/UART/Ethernet fiziksel altyapısı.
- Modül power/data standardı.

## Açık Roller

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
- Mekanik ekip frame adlarını değiştirmez; measured mount transforms/CAD revisions Rover Core’a documented handoff ile verilir.
- Ortak dosya değişiklikleri [../04_software/file_ownership_and_conflict_policy.md](../04_software/file_ownership_and_conflict_policy.md) uyarınca tek aktif sahip ile yürütülmelidir.
- Today there is no project hardware and the team works `SIMULATION_ONLY` ([CURRENT_HARDWARE_STATE.md](../03_hardware/CURRENT_HARDWARE_STATE.md)). The **future** hardware sequence, started only when Oğuzhan explicitly activates it, is requirements/candidates -> accepted BOM -> Ahmet's CAD -> Rover Core Xacro/Gazebo import -> as-built correlation. Mechanical and simulation/ROS teams then proceed in parallel with revisioned handoffs.
- Her görevde `İnsan sahibi` ve `İşi yapan AI/kişi` ayrı kaydedilir. Ortak rolde bile kişisel kayıt yalnız gerçek görev sahibinin günlüğüne yazılır; sahip bilinmiyorsa `_unassigned` kullanılır.
