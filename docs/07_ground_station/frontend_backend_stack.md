# Frontend / Backend Stack

## Önerilen Stack

- Frontend: React.
- Backend: FastAPI.
- Canlı veri: WebSocket.
- Rover haberleşmesi: MQTT.
- Veritabanı: SQLite (tek Ground Station bilgisayarı, tek dosya; GS-MISSION-DB-001, 2026-12-17).
- Harita: MapLibre veya Leaflet + OSM.
- Video: WebRTC veya RTSP.
- ROS2 entegrasyonu: Rover Gateway üzerinden.

## Açık Kararlar

- ~~SQLite mı PostgreSQL mi?~~ Tek GS için SQLite seçildi (GS-MISSION-DB-001). Çok kullanıcılı/ortak veritabanı gerekirse yeniden açılır.
- MapLibre mı Leaflet mı?
- WebRTC mi RTSP mi?
- Authentication gerekecek mi?
- Multi-rover desteği ilk fazda olacak mı?

