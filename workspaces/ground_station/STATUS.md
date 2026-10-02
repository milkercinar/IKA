# Status - Ground Station

Son güncelleme: 2026-10-02

- Ana sorumlu: Zeynep Çakır
- Genel durum: READY_FOR_FIRST_IMPLEMENTATION
- Güncel aşama: Exact MQTT/QoS/retain/schema boundary, macOS workflow, one-transport adapter rule and Fake Rover parity architecture documented.
- Tamamlanan: Role onboarding, `CONTRACT_USAGE.md`, Fake Rover state/migration design, 8 JSON Schemas, 9 valid examples and negative contract tests.
- Devam eden: Kayıtlı Ground Station implementation task yok.
- Sıradaki: Native macOS backend + separate Fake Rover + single `RoverTransport` taskını açmak.
- Engeller: Database, map library, WebRTC/RTSP and broker/auth deployment remain TBD.
- Son doğrulama: 9 examples and 2 negative cases passed JSON Schema validation; no frontend/backend broker or Gazebo runtime test run.

Not: Zeynep Çakır documentation/setup work does not mean Zeynep completed the technical implementation.
