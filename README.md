# İKA — Otonom Paletli Keşif Roverı

İKA, tehlikeli veya erişimi zor alanlarda keşif, core 3B haritalama, mayın farkındalıklı alan taraması ve AI destekli durumsal farkındalık için geliştirilen okul/Senior Design projesidir. Birincil hedef fiziksel paletli roverdır. ROS 2/Gazebo geliştirme yöntemi zorunludur; donanım/sponsorluk başarısız olursa aynı sözleşmeleri kullanan simülasyon tabanlı gösterim contingency planıdır.

**Bugünkü fiziksel durum (2026-10-09): Proje donanımı yoktur; exact seçim/sipariş/teslim kanıtı yoktur ve aktif geliştirme modu `SIMULATION_ONLY` — yalnız Fake/Gazebo/replay'dir.** Donanım gelecekte geldiğinde Oğuzhan [canonical hardware state](docs/03_hardware/CURRENT_HARDWARE_STATE.md) ve BOM dosyalarını açıkça güncelleyecektir. Bir donanım kategorisinin dokümanda geçmesi o parçanın seçildiği veya elde bulunduğu anlamına gelmez.

`BÖRÜ` takım/marka adı olarak kullanılabilir; teknik sistem ve repository adı `İKA`dır. Marka, teknik kapsamı değiştirmez.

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
- Core mantıksal sensörler: tek 4D/3D LiDAR, IMU, GNSS/RTK, encoder/odometry, tek ön RGB kamera ve fiziksel modeli henüz TBD olan tek ground-detector head.
- RGB–LiDAR colorization yalnızca dönem sonu optional advanced extension'dır; 360° kamera sistemi aktif mimaride yoktur.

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
- `config/hardware/`, `config/mechanical/`: exact BOM and revisioned CAD handoff state; currently no hardware selected/available.
- `workspaces/`: alan bazlı görev/durum/devir hafızası.
- `people/`: kişi bazlı AI faaliyet profilleri ve newest-first ayrıntılı günlükler; “kim en son ne yaptı?” sorgusunun canonical kaynağı.
- `docs/99_archive/`: pre-freeze içerik koruması; canonical değildir.

Her kişi `compatibility/env/<kisi>.env.example` dosyasını ignored `.env` olarak kopyalar; genel `.env.example` boş kimliklerle yalnız seçim şablonudur. Gerçek `.env`, anahtar ve tokenlar commit edilmez.

Mechanical Lead Ahmet Bağcı'dır; Sümeyye onun ekibinde çalışır. Elektrik/Elektronik sorumlusu Nisa Koyak'tır; bu atama donanım veya exact elektrik değeri seçildiği anlamına gelmez. Canonical physical/digital flow: exact hardware evidence/BOM + Nisa electrical review -> Ahmet's CAD/production package -> Oğuzhan's Xacro/Gazebo behavior import -> as-built measurement correlation. CAD appearance alone is not simulated behavior; simulation electrical safety certification değildir.
