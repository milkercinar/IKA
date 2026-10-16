# Status - Ground Station

Son güncelleme: 2026-10-14

- Ana sorumlu: Zeynep Çakır
- Genel durum: READY_FOR_FIRST_IMPLEMENTATION
- Güncel aşama: SIMULATION_ONLY provider period. Exact MQTT/QoS/retain/schema boundary, macOS workflow, one-transport adapter rule and hardware-independent Fake/Gazebo/future-Physical parity architecture documented; no physical rover endpoint exists.
- Tamamlanan: Role onboarding, `CONTRACT_USAGE.md`, Fake Rover state/migration design, 8 JSON Schemas, 9 valid examples and negative contract tests; Gateway Python baseline and local-map/WGS84 gate clarified.
- Devam eden: Kayıtlı Ground Station implementation task yok.
- Sıradaki: Zeynep'i gerçek görev sahibi olarak belirleyip backend + separate Fake Rover + single `RoverTransport` taskını açmak; provider'a göre schema/API fork'u oluşturmamak.
- Engeller: Database, map library, WebRTC/RTSP and broker/auth deployment remain TBD.
- Son doğrulama: 9 examples and 2 negative cases passed JSON Schema validation; repository structured/link checks passed. No frontend/backend broker or end-to-end Gazebo Gateway test run.

Not: Zeynep Çakır documentation/setup work does not mean Zeynep completed the technical implementation. Baran 2026-10-16 itibarıyla AI/Perception alanındadır.
