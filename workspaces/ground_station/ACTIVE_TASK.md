# Aktif Görev - Ground Station

Status: IN_REVIEW

- Son güncelleme: 2026-10-29
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (AI aracı; kodu ve testleri yazdı, bulutta denedi). Zeynep dosyaları kendi Mac'inde tek tek oluşturdu, her dosyanın açıklamasını inceledi, testleri ve uçtan uca denemeleri kendisi çalıştırdı.
- Görev kimliği: GS-BACKEND-001
- Branch: `feature/ground-station-backend-transport` (develop `83b56a7` üzerinden)
- Amaç: `ground_station/backend/` altında FastAPI + tek `RoverTransport` + schema-valid MQTT akışı; HTTP/WebSocket arayüzünü ve testlerini kaydetmek
- Ortak bileşen: MQTT sözleşmesi (`compatibility/mqtt_contract.yaml`, `interfaces/schemas/`) yalnızca okunur, değiştirilmez
- Planlanan dosyalar: `ground_station/backend/{pyproject.toml, uv.lock, README.md, src/gs_backend/*, tests/*}`; `workspaces/ground_station/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`; `people/zeynep_cakir/AI_WORKLOG.md`
- Sonuç: v0.1 backend; `/api/health`, `/api/rover`, `/api/missions`, `POST /api/missions/navigate`, `POST /api/missions/{mission_id}/stop`, `POST /api/missions/return_home`, `/ws`. Survey komutu/katmanları bu görevde yok.
- Son doğrulama: 2026-10-29 macOS, 23/23 pytest (broker-backed test dahil); Fake Rover ile navigate completed, WGS84 409, hareket sırasında stop -> cancelled.
- Sonraki adım: PR incelemesi ve develop'a merge; ardından frontend dilimi ve survey Fake senaryoları ayrı görevler.
- Çakışma kontrolü: `ground_station/backend/` yalnız Ground Station alanında; rover_mock'a dokunulmadı.
