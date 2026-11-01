# Status - Ground Station

Son güncelleme: 2026-11-01

- Ana sorumlu: Zeynep Çakır
- Genel durum: BACKEND_V0_1_MERGED, FRONTEND_V0_2_IN_REVIEW (Fake Rover v0.1 integrated partial)
- Güncel aşama: Fake/Gazebo provider period; partial physical platform `reported_present_unverified`, accepted physical Gateway/sensor/network endpoint yok. Tek RoverTransport ve Fake/Gazebo/Physical outward parity geçerli.
- Tamamlanan tasarım: Role onboarding, `CONTRACT_USAGE.md`, Fake Rover parity design ve canonical survey polygon/status/anomaly/route şemaları/örnekleri.
- Zeynep'in PR #2 çıktısı: Standalone Fake Rover v0.1 `navigate`, `stop`, `return_home` ve 5 outward topic'i işler; `1a14dc2` ile develop'ta. Survey topic ve senaryoları bu sürümde yoktur.
- GS-BACKEND-001 (PR #8, develop'ta `2af755f`): `ground_station/backend/` FastAPI v0.1. Tek `RoverTransport` (paho-mqtt) 8 inbound topic'e abone olur; komutlar canonical envelope ile kurulur, şemayla doğrulanır, registry QoS ve retain=false ile gönderilir; broker yoksa 503 (kuyruğa alınmaz). Gelen mesajlar: JSON, şema, rover_id, message_id dedupe, bayat retained kontrolü. Local-map ve WGS84 pose ayrı tutulur; WGS84 navigate 409. HTTP/WS arayüzü `ground_station/backend/README.md` içinde. Görev geçmişi yalnız bellekte. Gerçek uvicorn'da `/ws` için `websockets` bağımlılığı `a178dc9` ile eklendi.
- GS-FRONTEND-001 (feature/ground-station-frontend-screen): `ground_station/frontend/` React + TypeScript + Vite v0.2 ("Saha kontrol" koyu tema). Tarayıcı yalnız Vite (5173) ile konuşur, `/api` ve `/ws` backend'e (8000) aktarılır. 2D local_map haritası, rover yönü ve izi, seçili (kesik) ve gönderilen (dolu, rota çizgili) hedef, navigate/stop/return_home, aktif görev ve geçmiş, telemetri kutuları, reddedilen mesaj sayısı. Harita tıklaması komut göndermez. 10 vitest. Ayrıntı `ground_station/frontend/README.md`.
- Sıradaki: Frontend PR review/merge; GS-FAKE-002 sahte rover survey senaryoları (kod `feature/ground-station-fake-survey` dalında, kayıt/PR bekliyor); survey_area backend route'u ve poligon çizimi; WGS84/RTK ayrı görünümü (W02); Gazebo provider geçiş denemesi.
- Engeller: Database, WGS84 harita kütüphanesi, 3D viewer (Three.js önerisi), point-cloud/map stream transport, WebRTC/RTSP ve broker/auth deployment TBD. Full Fake/Gazebo/Physical parity ve survey ekranı henüz uygulanmadı.
- Son doğrulama: 2026-11-01 Zeynep'in macOS'u (Python 3.10.22, uv, Node + npm, mosquitto 127.0.0.1:1883, ROVER_ID ika-dev-zeynep, Safari): backend 23/23 pytest; frontend 10/10 vitest ve build; tarayıcıdan navigate completed, stop -> cancelled, return_home completed, backend yeniden başlayınca otomatik yeniden bağlanma. Gazebo/Physical/survey test edilmedi.

Not: Zeynep Çakır documentation/setup work does not mean Zeynep completed the technical implementation. Baran 2026-10-16 itibarıyla AI/Perception alanındadır.
