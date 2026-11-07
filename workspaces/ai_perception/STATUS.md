# Status - AI / Perception

Son güncelleme: 2026-11-04

- Ana sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Genel durum: READY_FOR_FIRST_IMPLEMENTATION (İlker laptop AI container ortamı doğrulandı)
- Güncel aşama: SIMULATION/DATA-ONLY. Exact camera input, detection output, QoS/frame, Gateway ownership and laptop-vs-Jetson boundary documented; no camera, Jetson or other project hardware is selected, ordered, received or available.
- Tamamlanan: Role onboarding, `CONTRACT_USAGE.md`, detection JSON Schema/example and mandatory model/dataset metadata rules. AI-ENV-001: `Dockerfile.ai` pinned (`numpy<2`, torch 2.14.1+cu130, torchvision 0.29.1, onnx/onnxruntime 1.23.2) and verified on İlker's GPU laptop; integrated into `origin/develop` via PR #1 (`7a9beeb`). AI-DATASET-001: görsel `dataset_v0.1` (COCO 2017; `person/car/truck/backpack`; 8000/1000/1994) PR #4 ile `3357ad8`.
- Devam eden: İlker hattı `AI-FINETUNE-002` (I8) DONE: `EXP_AI_008` önceden sabitlenmiş üç kriter geçti (v0.2 test AP 0.607→0.681, backpack AP 0.392→0.712, backpack recall@0.5 0.18→0.90; v0.1 test AP 0.404→0.391); bedeli simde araç precision düşüşü. Fine-tune aday; node hâlâ zero-shot ONNX. I5 (#17) ve EXP_AI_006 (#16) `develop`ta.
- Sıradaki: İlker: I6 RGB–LiDAR renklendirme (W04; çıktı kararı: yalnız renkli noktalar `x,y,z,rgb`); fine-tune dağıtımı (ONNX + eşdeğerlik + sınıf eşleme + val eşiği) İlker onayıyla.
- Engeller: Camera/Jetson/ground-detector exact models, visual/anomaly label policy, physical signal behavior and actual JetPack stack TBD. Current AI work uses public/synthetic/Gazebo/replay/inert data plus laptop tooling.
- Son doğrulama: 2026-10-09 `ika-dev-ai` container (Jammy/Humble, Python 3.10) on host Ubuntu 24.04.4 + driver 595.99.02 / RTX 3050 Ti 4 GB: torch CUDA available, CUDA matmul, cv2 4.5.4, cv_bridge, vision_msgs, onnx/onnxruntime (CPU provider) passed. No model, camera, Jetson or Gazebo test run.

Not: 2026-10-16 sonrası aktif AI/Perception owners İlker + Baran'dır. 2026-10-14 geçici rol kaydı superseded edilmiştir. ekip documentation/setup work does not mean either person completed technical implementation.
Not: A future camera/Jetson requirement does not mean Oğuzhan selected, ordered or received that hardware.
