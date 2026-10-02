# Decisions - Architecture Decision Log

## 2026-10-02 - Linux Host Ubuntu 24.04.4 LTS, Humble Runtime Jammy Container

Status: Accepted

Context:
- Ekip Linux geliştirme makinelerinde Ubuntu 24.04.4 LTS kullanacak.
- ROS 2 Humble resmi proje runtime standardı Ubuntu 22.04 Jammy container ile korunmalı.

Decision:
- Linux host standardı Ubuntu 24.04.4 LTS amd64 olacaktır.
- Docker, VS Code, Git, X11 ve isteğe bağlı NVIDIA GPU erişimi hostta çalışır.
- ROS 2 Humble, Gazebo Fortress ve CycloneDDS Ubuntu 22.04 Jammy container içinde build/test edilir.
- Hostta kurulu Jazzy veya başka bir ROS sürümü proje doğrulaması yerine geçmez ve build ortamına karıştırılmaz.

Consequences:
- Her test kaydı host ile container/runtime sürümlerini ayrı yazar.
- X11/GPU/device ayarları ortak Compose dosyasına değil yerel override dosyasına yazılır.

## 2026-10-02 - Architecture Freeze v0.1 ve Current SDP Scope

Status: Accepted

Context:
- Paralel geliştirmede sürüm, isim ve scope ayrışmasını önlemek gerekiyor.

Decision:
- ROS 2 Humble, Ubuntu 22.04 Jammy container, Gazebo Fortress, CycloneDDS, colcon, Python 3.10 ve C++17 frozen platformdur.
- Fiziksel paletli rover primary target; simülasyon contingency ve geliştirme yöntemidir.
- Current sensor seti tek 4D/3D LiDAR, IMU, GNSS/RTK, encoder odometry ve front RGB camera'dır.
- Çoklu/360 camera aktif mimariden çıkarılmıştır. RGB–LiDAR colorization yalnızca optional end-of-project advanced extension'dır.
- Drone Dock/autonomous drone future vision'dır. Beach cleaner, robot arm ve mine detector current SDP scope değildir.

Consequences:
- Değişiklikler ADR gerektirir; canonical docs/config/examples birlikte güncellenir.

## 2026-10-02 - Gateway Remote Boundary ve macOS Stratejisi

Status: Accepted

Context:
- Zeynep macOS kullanıyor; raw DDS'i uzak ağda taşımak güvenilir/güvenli ana sınır değildir.

Decision:
- Ground Station rover'a Gateway üzerinden MQTT + API/WebSocket ile bağlanır; video WebRTC/RTSP'dir.
- Tailscale özel API/Gateway/SSH erişimi sağlar; raw ROS 2/DDS primary transport değildir.
- Zeynep native macOS'ta UI/backend/Fake Rover geliştirir; full ROS/Gazebo gerektiğinde Remote SSH ile Ubuntu container kullanır.

Consequences:
- Fake/Gazebo/Real outward contract aynı kalır; macOS'ta Gazebo GUI zorunlu değildir.

## 2026-10-02 - Canonical Interface v1

Status: Accepted

Context:
- Önceki topic adları draft ve birbiriyle çelişkiliydi.

Decision:
- `docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md` tek doğru kaynaktır.
- REP-103 ve `map -> odom -> base_link` kullanılır.
- Topic/frame/MQTT isimleri ADR olmadan değişmez; standard ROS messages tercih edilir, Nav2 action kullanılır.
- `/cmd_vel` = `geometry_msgs/msg/Twist`, `/navigation/status` = `action_msgs/msg/GoalStatusArray`, `/vehicle/status` = `diagnostic_msgs/msg/DiagnosticArray` olarak v1 içinde sabittir.
- MQTT QoS/retain/schema eşlemesi `compatibility/mqtt_contract.yaml`; JSON payload authority `interfaces/schemas/` olacaktır.
- Runtime identity için tek environment değişkeni `ROVER_ID` ve tek profil kaynağı `compatibility/runtime_profiles.yaml` olacaktır.

Consequences:
- Eski `/ai/*`, `/vehicle/cmd_vel`, `/sensors/imu` ve generic camera adları kullanılmaz.
- Fake/Gazebo/Physical provider değişimi consumer schema veya UI business logic değişikliği gerektiremez.



Bu dosya kısa karar kayıtları içindir. Yeni karar eklerken en üste ekleyin.

Format:

```text
## YYYY-MM-DD - Karar Başlığı

Status: Proposed | Accepted | Superseded | TBD

Context:
- ...

Decision:
- ...

Consequences:
- ...
```

## 2026-09-28 - Workspaces Teknik Bölümlere Göre Ayrılacak

Status: Accepted

Context:
- Kişi başına klasör yaklaşımı, aynı teknik bölümde birlikte çalışan İlker ve Baran için gereksiz ayrım oluşturuyordu.
- Çalışma yapısının organizasyon şemasından çok sistem mimarisini yansıtması isteniyor.

Decision:
- Aktif çalışma klasörleri `rover_core`, `ai_perception` ve `ground_station` olacak.
- Oğuzhan `rover_core`, İlker + Baran ortak `ai_perception`, Zeynep `ground_station` bölümünde ilerleyecek.
- `_shared` ve `_unassigned` koordinasyon alanları korunacak.
- Sümeyye ve Tuna Çakar Hoca için şimdilik ayrı workspace oluşturulmayacak; rolleri kalıcı proje dokümantasyonunda kalacak.
- Gazebo/ROS2 runtime profilleri eşzamanlı oturum izolasyonu için gerektiğinde kişi bazında kalabilir.

Consequences:
- Teknik alanın durumu tek yerde izlenecek.
- İlker ve Baran aynı AI günlüğü ve handoff alanını paylaşacak; her görevde gerçek görev sahibi ayrıca yazılacak.
- Önceki kişi bazlı workspace kararı bu kararla değiştirilmiştir.

## 2026-09-28 - Kişi Bazlı Çalışma Alanları ve Zorunlu AI Günlüğü

Status: Superseded by "Workspaces Teknik Bölümlere Göre Ayrılacak"

Context:
- Birden fazla kişi ve AI aracı aynı proje klasöründe çalışacak.
- Ortak durum dosyaları eşzamanlı düzenlemede çakışabilir ve önceki oturumların bağlamı kaybolabilir.

Decision:
- Her kişi `workspaces/<kisi>/` altında ayrı çalışma, durum, aktif görev, günlük ve devir kayıtlarına sahip olacak.
- AI araçları işe başlamadan önce aktif görev kaydı açacak; anlamlı kontrol noktalarında kaydı güncelleyecek; görev sonunda durum, iş günlüğü ve devir dosyalarını tamamlayacak.
- Ortak dosyalar düzenlenmeden önce bütün kişi alanlarındaki aktif görevler kontrol edilecek.

Consequences:
- Başka bir AI veya ekip üyesi projeyi yeniden okuduğunda kimin hangi seviyede olduğunu görebilecek.
- Çoğu ilerleme kaydı kişi klasöründe kalacağı için ortak dosya çakışmaları azalacak.
- Kayıt güncellemesi görev kabul kriterinin parçası olacak.

## 2026-09-28 - Paralel Gazebo Geliştirme Profilleri

Status: Accepted

Context:
- Aynı ağda veya aynı makinede birden fazla ROS2/Gazebo oturumu birbirini keşfedebilir.
- Aynı entity, rover kimliği veya MQTT topic'i kullanılırsa test verileri karışabilir.

Decision:
- Normal geliştirmede her kişi ayrı `ROS_DOMAIN_ID`, Gazebo partition ve geliştirme rover kimliği kullanacak.
- Ortak entegrasyon profili yalnızca koordineli test sırasında kullanılacak.
- Ayrılan aktif proje içi domain numaraları 41-44, ortak entegrasyon domain'i 49 olacaktır. Yeni profile ihtiyaç olursa yeni değer karar ile eklenir.

Consequences:
- Kişisel simülasyon oturumları varsayılan olarak birbirinden izole olur.
- Ortak entegrasyon testi bilinçli olarak aynı profile geçmeyi gerektirir.
- Architecture Freeze v0.1 ile Gazebo Fortress kesinleşmiştir; aktif partition mekanizması `GZ_PARTITION`dır. Gazebo Classic current architecture değildir.

## 2026-09-28 - ROS2 İç Dil, MQTT/API Dış Dil

Status: Accepted

Context:
- Rover tarafında düşük gecikmeli robotik entegrasyon, sensörler, navigation ve control için ROS2 gerekiyor.
- Yer istasyonu, uzaktan haberleşme ve görev komutları için ağ dostu bir sınır katmanı gerekiyor.

Decision:
- Rover iç mimarisinde ROS2 kullanılacak.
- Rover dış dünya haberleşmesinde MQTT/API yaklaşımı kullanılacak.
- Gateway katmanı MQTT komutlarını ROS2 aksiyon/topic/service yapılarına çevirecek.

Consequences:
- Ground Station doğrudan ROS2 karmaşıklığına bağlanmayacak.
- Simülasyon ve gerçek rover aynı komut/telemetri sözleşmesini paylaşabilecek.

## 2026-09-28 - Gazebo Ortak Test Ortamı

Status: Accepted

Context:
- Gerçek donanım gelmeden Ground Station, AI ve otonomi geliştirmesi yapılmalı.
- Ekip üyelerinin ortak test ortamına ihtiyacı var.

Decision:
- Gazebo ortak simülasyon ve test ortamı olarak kullanılacak.
- Geliştirme sırası fake data -> Gazebo -> recorded/bench test -> gerçek rover olacak.

Consequences:
- Interface contract erken sabitlenmeli.
- Gerçek donanım gelince simülasyonda çalışan akışların korunması hedeflenmeli.

## 2026-09-28 - Drone Dock İkinci Dönem Modülü

Status: Accepted

Context:
- Drone Dock yüksek karmaşıklık içeriyor: kara-hava koordinasyonu, hassas iniş, şarj, ayrı enerji sistemi.
- İlk dönemde ana rover platformunun olgunlaşması daha kritik.

Decision:
- Drone Dock ikinci dönem projesi olarak konumlandırıldı.

Consequences:
- İlk dönem ana rover, otonomi, AI, Ground Station ve interface mimarisine odaklanacak.
- Modüler bağlantı standardı ilk dönemden düşünülmeli.
