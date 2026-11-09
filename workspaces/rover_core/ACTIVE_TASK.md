# Aktif Görev - Rover Core

Status: DONE (Gateway telemetri dilimi; Current MVP R8)

- Son güncelleme: 2026-11-11
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("tamam başla")
- Görev kimliği: `GATEWAY-TELEMETRY-033` (önceki `R7-FRESHNESS-INTERLOCK-032` `524ddbb`)
- Branch: `feature/gateway-telemetry-slice`
- Amaç: 13 Kasım sunumu için simülasyon (canlı veya rosbag) verisini Zeynep'in Ground Station UI'ında göstermek: R9'un yalnız telemetri dilimi öne çekildi.
- Ortak bileşen: `rover_gateway` (MQTT dış sınırı), `rover_bringup` kayıt betiği, `docs/07_ground_station`, Zeynep'in backend/UI'ı (değişmedi).
- Mevcut kontrol noktası: Telemetri dilimi teslim; Zeynep handoff CLOSED (2026-11-11, Zeynep'in Ubuntu makinesinde bag tekrar oynatması UI'da görüldü); R8 NEXT.
- Son doğrulama: `rover_gateway` 14 birim testi; tam build + smoke/freshness 25 test, 0 hata; canlı headless sim → mosquitto 2.0.18 → Gateway → `gs-backend` v0.1 → frontend: konum/durum/batarya alındı, backend reddi 0; sürüşte `idle → manual → idle`, LiDAR kesilince `stopped/LIDAR_STALE`; 26 s kayıt 5.4 MB; `Dockerfile.ros` tabanlı imajda (yerel saat sorunu yüzünden apt tarih kontrolü kapalı doğrulama kopyası) yalnız `rover_gateway` derlenip bag tekrar oynatıldı, reddi 0; kayıt betiği ve üzerine yazma koruması; altı repo validatörü (node_modules hariç kopyada).
- Sonraki adım: MVP R8 (Nav2 + teleop komut zinciri). Gösterim kaydı `demo_drive_20261108` alındı (2026-11-08) ve Zeynep'te oynatıldı (2026-11-11).
- Çakışma kontrolü: `origin/develop` `524ddbb`'den beri değişiklik yok (commit öncesi yeniden kontrol edilecek).
