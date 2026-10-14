# Status - Ground Station

Son güncelleme: 2026-10-14

- Ana sorumlular: Zeynep Çakır + Baran Azabağaoğlu
- Genel durum: READY_FOR_FIRST_IMPLEMENTATION
- Güncel aşama: SIMULATION_ONLY provider period. Exact MQTT/QoS/retain/schema boundary, macOS workflow, one-transport adapter rule and hardware-independent Fake/Gazebo/future-Physical parity architecture documented; no physical rover endpoint exists.
- Tamamlanan: Role onboarding, `CONTRACT_USAGE.md`, Fake Rover state/migration design, 8 JSON Schemas, 9 valid examples and negative contract tests; Gateway Python baseline and local-map/WGS84 gate clarified.
- Devam eden: Kayıtlı Ground Station implementation task yok.
- Sıradaki: Zeynep veya Baran'ı gerçek görev sahibi olarak belirleyip shared backend + separate Fake Rover + single `RoverTransport` taskını açmak; iki ayrı schema/API fork'u oluşturmamak.
- Engeller: Database, map library, WebRTC/RTSP and broker/auth deployment remain TBD.
- Son doğrulama: 9 examples and 2 negative cases passed JSON Schema validation; repository structured/link checks passed. No frontend/backend broker or end-to-end Gazebo Gateway test run.

Not: Zeynep Çakır documentation/setup work does not mean Zeynep or Baran completed the technical implementation. Baran'ın önceki AI/Perception kayıtları tarihsel; aktif rolü 2026-10-14 sonrası Ground Station'dır.
