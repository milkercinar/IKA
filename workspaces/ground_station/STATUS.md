# Status - Ground Station

Son güncelleme: 2026-10-16

- Ana sorumlu: Zeynep Çakır
- Genel durum: READY_FOR_FIRST_IMPLEMENTATION
- Güncel aşama: SIMULATION_ONLY provider period. Exact MQTT/QoS/retain/schema boundary, macOS workflow, one-transport adapter rule and hardware-independent Fake/Gazebo/future-Physical parity architecture documented; no physical rover endpoint exists.
- Tamamlanan: Role onboarding, `CONTRACT_USAGE.md`, Fake Rover parity design and additive survey polygon/status/anomaly/route schemas/examples; exact current counts are recorded by validation output rather than hardcoded here.
- Devam eden: Kayıtlı Ground Station implementation task yok.
- Sıradaki: Zeynep owner task: backend + separate Fake Rover + single `RoverTransport`, local-map survey polygon and separate 3D/traversability/evidence/hazard/route UI layers; provider'a göre schema/API fork'u oluşturmamak.
- Engeller: Database, 2D/3D map library, point-cloud/map stream transport, WebRTC/RTSP and broker/auth deployment remain TBD.
- Son doğrulama: 9 examples and 2 negative cases passed JSON Schema validation; repository structured/link checks passed. No frontend/backend broker or end-to-end Gazebo Gateway test run.

Not: Zeynep Çakır documentation/setup work does not mean Zeynep completed the technical implementation. Baran 2026-10-16 itibarıyla AI/Perception alanındadır.
