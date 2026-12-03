# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-04
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, belge, kayıt taslakları). Zeynep Mac'te uyguladı, ekranı kontrol etti ve uçtan uca kontrolü koşturdu.
- Görev kimliği: GS-LIVE-MAP-001 (HANDOFF 2026-12-03, Zeynep 2; ADR 2026-12-03 "Canlı 3B Harita Yer İstasyonunda")
- Branch: `feature/gs-live-map`
- Amaç: 3B harita paneli roverın canlı haritasını göstersin; MQTT sözleşmesi 1.2.0 (`mapping_cloud`) aynı teslimde.
- Ortak bileşen: MQTT contract 1.1.0 -> 1.2.0 (ek konu); payload şemaları 1.0.0 aynı. Ground Station HTTP'ye ek uç `GET /api/map/live`.
- Son doğrulama: 2026-12-04 backend 215 passed; Fake Rover 43 passed; frontend 120 passed + build (Mac). gs_e2e_check demo 13/13 geçti (Mac, Fake Rover; D13 canlı 3B harita panele geliyor, anlık durumda değil).
- Blokaj notu: Gazebo denemesi TURAN uyanınca; `rover_gateway` ROS testleri Rover Core'da.
- Sonraki adım: PR incelemesi ve merge; Gazebo'da canlı harita denemesi.
