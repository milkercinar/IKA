# Status - Ground Station

Son güncelleme: 2026-10-29

- Ana sorumlu: Zeynep Çakır
- Genel durum: BACKEND_V0_1_IN_REVIEW (Fake Rover v0.1 integrated partial)
- Güncel aşama: Fake/Gazebo provider period; partial physical platform `reported_present_unverified`, accepted physical Gateway/sensor/network endpoint yok. Tek RoverTransport ve Fake/Gazebo/Physical outward parity geçerli.
- Tamamlanan tasarım: Role onboarding, `CONTRACT_USAGE.md`, Fake Rover parity design ve canonical survey polygon/status/anomaly/route şemaları/örnekleri.
- Zeynep'in PR #2 çıktısı: Standalone Fake Rover v0.1 `navigate`, `stop`, `return_home` ve 5 outward topic'i işler; `1a14dc2` ile develop'ta. Survey topic ve senaryoları bu sürümde yoktur.
- GS-BACKEND-001 (feature/ground-station-backend-transport): `ground_station/backend/` FastAPI v0.1. Tek `RoverTransport` (paho-mqtt) 8 inbound topic'e abone olur; komutlar canonical envelope ile kurulur, şemayla doğrulanır, registry QoS ve retain=false ile gönderilir; broker yoksa 503 (kuyruğa alınmaz). Gelen mesajlar: JSON, şema, rover_id, message_id dedupe, bayat retained kontrolü. Local-map ve WGS84 pose ayrı tutulur; WGS84 navigate 409. HTTP/WS arayüzü `ground_station/backend/README.md` içinde. Görev geçmişi yalnız bellekte.
- Sıradaki: PR review/merge; `ground_station/frontend/` UI dilimi; Fake survey/anomaly/route senaryoları ayrı kabul dilimi; survey_area route'u; Gazebo provider geçiş denemesi.
- Engeller: Database, 2D/3D map library, point-cloud/map stream transport, WebRTC/RTSP ve broker/auth deployment TBD. Full Fake/Gazebo/Physical parity ve survey henüz uygulanmadı.
- Son doğrulama: 2026-10-29 Zeynep'in macOS'u (Python 3.10.22, uv, mosquitto 127.0.0.1:1883, ROVER_ID ika-dev-zeynep): backend 23/23 pytest; Fake Rover ile navigate completed, WGS84 409, stop -> cancelled. Gazebo/Physical/frontend/survey test edilmedi.

Not: Zeynep Çakır documentation/setup work does not mean Zeynep completed the technical implementation. Baran 2026-10-16 itibarıyla AI/Perception alanındadır.
