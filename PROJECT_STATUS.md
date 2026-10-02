# Project Status

Son güncelleme: 2026-10-02

## Durum

Architecture Freeze v0.1 ve canonical interface v1 dokümante edildi. Docker/devcontainer, compatibility ve ROS 2 package skeleton'ları oluşturuldu. On iskelet paket host ROS Jazzy altında geçici colcon scaffold build'i geçti; hedef Humble container/Gazebo ve hardware testi henüz çalıştırılmadı.

## Frozen / Tamamlanan Tasarım

- Humble + Jammy + Fortress + CycloneDDS + colcon + Python 3.10/C++17.
- Linux host standardı Ubuntu 24.04.4 LTS amd64; Humble runtime Jammy container olarak ayrıldı.
- Tek rover digital twin ve Fake/Gazebo/Physical contract parity.
- Rover içi ROS 2; dış sınır Gateway MQTT/API/WebSocket; video WebRTC/RTSP.
- Canonical TF/topic/MQTT/schema sözleşmeleri.
- `/cmd_vel`, navigation status and vehicle status message types exact; MQTT QoS/retain/stale rules machine-readable.
- Eight executable JSON Schemas, nine valid examples and two negative contract cases validated.
- Role-specific onboarding + `CONTRACT_USAGE.md` files and mandatory end-of-session memory loop.
- Separate, ROS-independent Fake Rover provider architecture designed for no-change Gazebo/physical migration.
- Per-person environment templates and fail-fast runtime tuple validation; no implicit default person/profile.
- Tek LiDAR + IMU + GNSS + odometry + front RGB camera current sensor seti.
- macOS Ground Station ve Tailscale/Remote SSH entegrasyon yolu.
- AI safety boundary ve dataset/experiment standardı.
- RGB–LiDAR fusion optional advanced olarak ayrıldı.

## Şimdi Başlatılabilir İlk İşler

1. Oğuzhan: `rover_description` Xacro iskeleti, base frames, minimal Fortress spawn ve sensor stubs.
2. Zeynep: single `RoverTransport` + separate `rover_mock` process with native macOS backend/frontend.
3. İlker/Baran: dataset v0.1 standardı, offline pretrained detection baseline ve `/perception/detections` adapter tasarımı.
4. Ortak: first broker-backed end-to-end Fake Rover mission test; schemas are already executable and validated.

Her kişi başlamadan önce kendi `compatibility/env/<kisi>.env.example` dosyasını `.env` yapıp runtime profile validator'ını çalıştırır.

## Entegrasyon Milestone'u

Her 1–2 haftada canonical hazardous-area reconnaissance senaryosu test edilir: UI hedef seçimi -> navigate command -> Nav2 -> mapping/navigation -> perception detection -> telemetry/report UI.

## Blockers / TBD

- Exact LiDAR, RGB camera, GNSS/RTK, IMU, motor driver ve encoder modelleri.
- Jetson board image/JetPack/CUDA/TensorRT matrisi.
- SLAM stack ve primary 2D/3D map output.
- WebRTC vs RTSP; SQLite vs PostgreSQL; MapLibre vs Leaflet.
- Power, E-stop, limits, network security/auth ve broker deployment.
- Gerçek calibration ölçümleri.

Bu değerler gelmeden model/driver/calibration sayıları uydurulmaz.
