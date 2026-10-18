# Status - Ground Station

Son güncelleme: 2026-10-18

- Ana sorumlu: Zeynep Çakır
- Genel durum: IN_PROGRESS
- Güncel aşama: SIMULATION_ONLY provider period. Exact MQTT/QoS/retain/schema boundary, macOS workflow, one-transport adapter rule and hardware-independent Fake/Gazebo/future-Physical parity architecture documented; no physical rover endpoint exists.
- Tamamlanan: Role onboarding, CONTRACT_USAGE.md, Fake Rover parity design ve survey schema/örnekleri (Zeynep Çakır, 2026-10-16). GS-FAKE-001: standalone Fake Rover v0.1 (navigate, stop, return_home; 3 komut + 5 dış topic) MQTT registry 1.1.0 / payload 1.0.0 ile uyumlu hale getirildi, README düzenine taşındı ve 4 contract testi eklendi (Zeynep Çakır yazdı; Zeynep inceledi, düzeltmeleri yazdı ve macOS'ta test etti).
- Devam eden: GS-FAKE-001 develop'a PR/merge bekliyor.
- Sıradaki: Native backend (FastAPI + tek RoverTransport) görevi; ardından Fake survey senaryoları ve katmanlı survey UI.
- Engeller: Database, 2D/3D map library, point-cloud/map stream transport, WebRTC/RTSP ve broker/auth deployment TBD. Backend/frontend kodunun repodaki yeri TBD (Oğuzhan'a sorulacak).
- Son doğrulama: 2026-10-18 macOS: Fake Rover pytest 4 passed; Fake Rover + MQTT navigate uçtan uca completed. Backend, UI, WebSocket, Gazebo testi yok.

Not: Zeynep Çakır documentation/setup work does not mean Zeynep completed the technical implementation. Baran 2026-10-16 itibarıyla AI/Perception alanındadır.
