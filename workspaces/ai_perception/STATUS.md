# Status - AI / Perception

Son güncelleme: 2026-10-07

- Ana sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Genel durum: READY_FOR_FIRST_IMPLEMENTATION
- Güncel aşama: SIMULATION/DATA-ONLY. Exact camera input, detection output, QoS/frame, Gateway ownership and laptop-vs-Jetson boundary documented; no camera, Jetson or other project hardware is selected, ordered, received or available.
- Tamamlanan: Role onboarding, `CONTRACT_USAGE.md`, detection JSON Schema/example and mandatory model/dataset metadata rules.
- Devam eden: Kayıtlı AI implementation task yok.
- Sıradaki: Gerçek görev sahibini belirleyip `dataset_v0.1` and offline detection/segmentation baseline taskını açmak.
- Engeller: Camera/Jetson exact models, dataset classes and actual JetPack stack TBD. Hardware review is a future gated phase; current AI work must not wait for it and uses public/synthetic/Gazebo/team data plus laptop tooling.
- Son doğrulama: Detection example passed executable JSON Schema validation; no model, camera, Jetson or Gazebo test run.

Not: ekip documentation/setup work does not mean İlker or Baran completed the technical implementation.
Not: A future camera/Jetson requirement does not mean Oğuzhan selected, ordered or received that hardware.
