# TURAN BARS — Modüler Otonom Paletli Platform

**TURAN Robotics** ekip/marka adıdır; sloganı **Engineering the Future of Autonomy**. `IKA` repository adıdır. Önceki BÖRÜ adı tarihsel marka bağlamıdır. Güncel ürün yönü, sabit paletli platform + sabit algılama/otonomi + çıkarılabilir ön görev modülleridir. İlk modül hedefi zemin araştırmasıdır; modül tanıma/CAN ve fiziksel modül henüz uygulanmadı. [Tek kaynak ürün mimarisi](docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md).

**Teslim kanıtı ayrımı (2026-11-04):** Okul yazılım gösterimi `SIMULATION_ONLY` doğrulanır. Kısmi fiziksel platform `reported_present_unverified` durumundadır; Airy 96 LiDAR, UM982 GNSS ve panorama kamera düzeni aday/hedeftir, alınmış veya çalışır sayılmaz. [Sensör tasarımı](docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md), [TURAN Ground hedefi](docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md), [modül standardı](docs/09_modules/module_standard.md).

İKA, tehlikeli veya erişimi zor alanlarda keşif, core 3B haritalama, mayın farkındalıklı alan taraması ve AI destekli durumsal farkındalık için geliştirilen okul/Senior Design projesidir. Birincil hedef fiziksel paletli roverdır. ROS 2/Gazebo geliştirme yöntemi zorunludur; donanım/sponsorluk başarısız olursa aynı sözleşmeleri kullanan simülasyon tabanlı gösterim contingency planıdır.

**Bugünkü fiziksel durum (2026-10-25): Paletli platform, monte motor/sürücüler, batarya, Jetson Orin NX 16 GB, FlySky i6 sistemi ve ESP32 sınıfı parçalar `reported_present_unverified`dır.** Exact kimlik/rating/çalışırlık kabulü tamamlanmamıştır; LiDAR, RGB kameralar, GNSS/RTK, IMU, ground detector ve saha haberleşmesi mevcut değildir. Aktif mod `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`dır: yazılım Fake/Gazebo ile ilerler, güvenlik kabulü olmadan ROS-controlled fiziksel hareket yapılmaz. Ayrıntı: [canonical hardware state](docs/03_hardware/CURRENT_HARDWARE_STATE.md).

TURAN ürün kimliği mevcut ROS/MQTT/TF sözleşmelerini kendiliğinden değiştirmez. Yeni kamera, modül ve görev komutları ADR ve contract revizyonu gerektirir.

## Architecture Freeze v0.1

ADR olmadan değiştirilemez:

- Linux host: Ubuntu 24.04.4 LTS amd64.
- Project runtime: ROS 2 Humble in Ubuntu 22.04 Jammy container; Gazebo Fortress.
- CycloneDDS, `colcon`, Python 3.10, C++17, URDF/Xacro.
- Docker + VS Code Dev Containers; Git/GitHub.
- Rover içinde ROS 2. Dış sınırda Rover Gateway üzerinden MQTT + WebSocket/API.
- Tailscale yalnızca özel Gateway/API/SSH erişimi içindir; ham DDS birincil uzak bağlantı değildir.
- Video MQTT ile taşınmaz; WebRTC veya RTSP kullanılır (seçim TBD).
- Tek canonical Gazebo roverı; Fake/Gazebo/Physical aynı dış mantıksal sözleşmeyi korur.
- Core mantıksal sensörler: tek 4D/3D LiDAR, IMU, GNSS/RTK, encoder/odometry, minimum tek ön RGB kamera ve fiziksel modeli henüz TBD olan tek ground-detector head.
- Minimum ön kamerayla RGB–LiDAR colorized point cloud core 3B harita çıktısıdır; çoklu kamera/panorama güncel ürün hedefidir, mevcut contract'a eklenmesi ADR-gated'dır.

## AI ve Yeni Üye Okuma Sırası

1. [AI_CONTEXT.md](AI_CONTEXT.md)
2. [AGENTS.md](AGENTS.md)
3. [CURRENT_HARDWARE_STATE.md](docs/03_hardware/CURRENT_HARDWARE_STATE.md)
4. [PROJECT_STATUS.md](PROJECT_STATUS.md)
5. [SYSTEM_ARCHITECTURE.md](docs/02_system_architecture/SYSTEM_ARCHITECTURE.md)
6. [ROVER_COMMUNICATION_INTERFACE_V1.md](docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md)
7. [DEVELOPMENT_ENVIRONMENT.md](docs/04_software/DEVELOPMENT_ENVIRONMENT.md)
8. [GIT_WORKFLOW.md](docs/04_software/GIT_WORKFLOW.md) ve [TEAM_MACHINE_SETUP.md](docs/04_software/TEAM_MACHINE_SETUP.md)
9. [Kişi bazlı AI hafızası](people/README.md), `people/registry.yaml` ve gerçek sahibin `people/<person_id>/AI_WORKLOG.md` dosyası.
10. Kişinin [rol başlangıç belgesi](docs/01_team/README.md) ve `workspaces/<alan>/` kayıtları.
11. İlgili `workspaces/<alan>/CONTRACT_USAGE.md` dosyası.

Her AI/insan oturumu önce salt okunur `bash scripts/check_dev_setup.sh` kontrolünü, temizse ardından `bash scripts/sync_develop.sh` çalıştırarak `origin/develop` baseline'ını yükler. Tamamlanan görevler feature branch -> `develop` -> `origin/develop` akışıyla ekip ve diğer sohbetler için görünür olur. `main` günlük geliştirme branch'i değildir; yalnız kabul testleri geçmiş, gösterilebilir sürüm `develop`tan release olarak alınır.

## Ana Ürün Akışı

```text
Fake Rover / Gazebo Rover / Physical Rover
        -> aynı ROS 2 ve Gateway contract'ları
        -> MQTT + API/WebSocket
        -> Ground Station
```

Core: otonom navigasyon, 3B SLAM/mapping, localization, GNSS/RTK+IMU+encoder füzyonu, engelden kaçınma, bounded coverage survey, ground-anomaly işaretleme/kaçınma, AI detection/segmentation, Ground Station ve uzak görev/izleme. `scanned_no_indication` güvenli/temiz arazi iddiası değildir; `suspected_hazard` doğrulanmış mayın değildir.

Future vision: Drone Dock ve otonom drone. Beach cleaner ve robot arm güncel SDP scope değildir. Mine-aware survey current core'dur; yalnız simulation/replay/inert-target geliştirmesi öğrenci ekibinin bağımsız kapsamındadır. Ayrıntı: [Mine-Aware Area Survey](docs/00_overview/MINE_AWARE_AREA_SURVEY.md).

## Repo Alanları

- `docs/`: mimari, rol, araştırma ve test belgeleri.
- `compatibility/`: frozen host/runtime, TF, QoS, topic, MQTT ve hardware contract’ları.
- `docker/`, `.devcontainer/`: ortak geliştirme ortamı.
- `ros2_ws/src/`: canonical ROS 2 paket sınırları için iskelet.
- `interfaces/examples/`: Gateway JSON örnekleri.
- `interfaces/schemas/` + `interfaces/tests/`: executable Gateway contract and validation.
- `config/calibration/`: calibration dosya adları ve TBD şablonları.
- `config/hardware/`, `config/mechanical/`: exact BOM, reported-present evidence ve revisioned CAD handoff state; unknown values remain TBD.
- `workspaces/`: alan bazlı görev/durum/devir hafızası.
- `people/`: kişi bazlı AI faaliyet profilleri ve newest-first ayrıntılı günlükler; “kim en son ne yaptı?” sorgusunun canonical kaynağı.
- `docs/99_archive/`: pre-freeze içerik koruması; canonical değildir.

Her kişi `compatibility/env/<kisi>.env.example` dosyasını ignored `.env` olarak kopyalar; genel `.env.example` boş kimliklerle yalnız seçim şablonudur. Gerçek `.env`, anahtar ve tokenlar commit edilmez.

Mechanical Lead Ahmet Bağcı'dır; Sümeyye Sultan Çetinkaya onun ekibinde çalışır. Elektrik/Elektronik sorumlusu Nisa Koyak'tır. Physical baseline; external keyed control + contactor + coordinated fusing + E-stop + external charge interlock, rigid LiDAR-camera mast, two GNSS antenna masts ve ayrı communication mast/feed-through gerektirir. Canonical flow: hardware evidence/BOM + Nisa electrical review -> Ahmet's CAD/production package -> Oğuzhan's Xacro/Gazebo behavior import -> as-built correlation. CAD appearance behavior veya elektrik güvenlik sertifikası değildir.
