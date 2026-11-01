# Aktif Görev - Ground Station

Status: IN_REVIEW

- Son güncelleme: 2026-11-01
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (AI aracı; kodu, testleri ve bu kaydın taslağını yazdı, bulut kopyasında Fake Rover + backend ile denedi). Zeynep dosyaları kendi Mac'inde tek tek oluşturdu, her dosyanın açıklamasını inceledi, testleri ve tarayıcıdaki uçtan uca denemeleri kendisi çalıştırdı. Görünüm seçimini (Koyu saha, sonra "Saha kontrol") Zeynep yaptı.
- Görev kimliği: GS-FRONTEND-001
- Branch: `feature/ground-station-frontend-screen` (develop `ffca552` üzerinden; GS-BACKEND-001 merge'ünden sonra develop `2af755f` alındı)
- Amaç: `ground_station/frontend/` altında ilk operatör ekranı: 2D yerel harita, rover ve iz, hedef seçme, navigate/stop/return_home, görev listesi, durum/telemetri; yalnız backend'in HTTP/WebSocket arayüzü üzerinden
- Ortak bileşen: Backend HTTP/WS arayüzü (`ground_station/backend/README.md`) ve MQTT sözleşmesi yalnızca kullanılır, değiştirilmez
- Planlanan dosyalar: `ground_station/frontend/{package.json, package-lock.json, .gitignore, index.html, tsconfig.json, vite.config.ts, README.md, src/*}`; `workspaces/ground_station/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`; `people/zeynep_cakir/AI_WORKLOG.md`
- Sonuç: v0.2 ekran (React + TypeScript + Vite, npm). Harita tıklaması yalnız hedef seçer, komut yalnız butonla gider; sonuç `/ws` üzerinden gösterilir; local_map ve WGS84 ayrı; WebSocket kopunca 2 sn'de bir yeniden bağlanır. Survey, WGS84/RTK görünümü ve 3B bu görevde yok.
- Son doğrulama: 2026-10-29 ve 2026-11-01 macOS Safari, Fake Rover + backend: 10/10 vitest, `npm run build` temiz; navigate completed, hareket sırasında stop -> cancelled, return_home completed, backend kapatılıp açılınca sayfa yenilenmeden yeniden bağlanma.
- Sonraki adım: PR incelemesi ve develop'a merge; ardından GS-FAKE-002 (sahte rover tarama senaryoları) kayıt ve PR'ı.
- Çakışma kontrolü: Yalnız `ground_station/frontend/` ve Ground Station kayıtları değişti; backend ve rover_mock'a bu dalda dokunulmadı.
