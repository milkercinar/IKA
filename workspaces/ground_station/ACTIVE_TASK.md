# Aktif Görev - Ground Station

Status: IN_REVIEW

- Son güncelleme: 2026-11-25
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (AI aracı; kodu, testleri, ders planını ve kayıt taslaklarını yazdı, önce bulutta AI örnek paketiyle uçtan uca denedi). Zeynep dosyaları kendi Mac'ine kurulum sayfasındaki betiklerle ekledi, testleri ve canlı denemeyi kendisi çalıştırdı.
- Görev kimliği: GS-PERCEPTION-VIEW-001 (ekip planı AI/Ground W07)
- Branch: `feature/gs-perception-view` (develop `2cfd074` üzerinden)
- Amaç: AI ekibinin `ai/samples/ground_station_v0.1` örnek paketiyle Gazebo açmadan (1) `perception/detections` tespitlerini ve (2) renkli 3B LiDAR bulutunu (`/perception/lidar/colorized_points` PLY örneği) Ground Station ekranında göstermek.
- Ortak bileşen: MQTT registry 1.1.0 / payload 1.0.0 ve `perception_detections.schema.json` yalnız okunur, değiştirilmedi.
- Değişen dosyalar: `ros2_ws/src/rover_mock/standalone/{pyproject.toml, README.md, src/rover_mock_gateway/replay_detections.py (yeni), tests/test_replay_detections.py (yeni)}`; `ground_station/backend/{README.md, src/gs_backend/{config.py, main.py, cloud.py (yeni)}, tests/{test_cloud.py, test_detections.py} (yeni)}`; `ground_station/frontend/{README.md, package.json, package-lock.json, vite.config.ts, src/{types,api,roverState,roverState.test,App,styles}, src/{detections.ts, detections.test.ts, DetectionPanel.tsx, CloudView.tsx} (yeni)}`; bu kayıtlar.
- Son doğrulama: 2026-11-25 macOS: Fake Rover 18 passed, backend 30 passed + 1 skipped, frontend 29 passed, build temiz; canlı: mosquitto + Fake Rover + `rover-mock-detections --loop` + backend + ekran.
- Blokaj notu: Canlı 3B aktarım protokolü TBD (ham bulut MQTT ile gitmez); ekran şimdilik örnek PLY dosyalarını `/api/cloud` üzerinden açar.
- Sonraki adım: PR incelemesi; İlker'e geri bildirim (PLY uygun; nesne mesafesi opsiyonel şema alanı olarak ADR ile eklensin); 3B aktarım kararı gelince `cloud.py` yerine canlı kaynak.
