# Status - AI / Perception

Son güncelleme: 2026-10-21

- Ana sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Genel durum: READY_FOR_FIRST_IMPLEMENTATION (İlker laptop AI container ortamı doğrulandı)
- Güncel aşama: SIMULATION/DATA-ONLY. Exact camera input, detection output, QoS/frame, Gateway ownership and laptop-vs-Jetson boundary documented; no camera, Jetson or other project hardware is selected, ordered, received or available.
- Tamamlanan: Role onboarding, `CONTRACT_USAGE.md`, detection JSON Schema/example and mandatory model/dataset metadata rules. AI-ENV-001: `Dockerfile.ai` pinned (`numpy<2`, torch 2.14.1+cu130, torchvision 0.29.1, onnx/onnxruntime 1.23.2) and verified on İlker's GPU laptop; integrated into `origin/develop` via PR #1 (`7a9beeb`). AI-DATASET-001: görsel `dataset_v0.1` (COCO 2017; `person/car/truck/backpack`; 8000/1000/1994) PR #4 ile `3357ad8`.
- Devam eden: İlker hattı `AI-BASELINE-001` (I2): `EXP_AI_001` torchvision Faster R-CNN MobileNetV3-FPN zero-shot test AP 27.3 / AP50 49.5 (backpack AP 10.0); `EXP_AI_002` YOLOX-S AP 0.363 (32 ms, 84 MB) ve RF-DETR-N AP 0.404 (backpack 0.223; 40 ms, 154 MB); `EXP_AI_003` RF-DETR-N fine-tune test AP 0.391 (zero-shot 0.404'ün altında); mevcut görsel model zero-shot RF-DETR-N. Baran hattı (zemin anomalisi) iş bölümü onayını bekliyor.
- Sıradaki: İlker: I3 ONNX export + masaüstü ölçüm (`EXP_AI_004`); ardından `/perception/detections` node ve core RGB–LiDAR renklendirme (2026-10-25 teslim sırası). Baran: iş bölümünü onaylayıp B1 `ground_anomaly_dataset_v0.1` spesifikasyonunu açmak. İş bölümü `README.md` içinde (2026-10-21).
- Engeller: Camera/Jetson/ground-detector exact models, visual/anomaly label policy, physical signal behavior and actual JetPack stack TBD. Current AI work uses public/synthetic/Gazebo/replay/inert data plus laptop tooling.
- Son doğrulama: 2026-10-09 `ika-dev-ai` container (Jammy/Humble, Python 3.10) on host Ubuntu 24.04.4 + driver 595.99.02 / RTX 3050 Ti 4 GB: torch CUDA available, CUDA matmul, cv2 4.5.4, cv_bridge, vision_msgs, onnx/onnxruntime (CPU provider) passed. No model, camera, Jetson or Gazebo test run.

Not: 2026-10-16 sonrası aktif AI/Perception owners İlker + Baran'dır. 2026-10-14 geçici rol kaydı superseded edilmiştir. ekip documentation/setup work does not mean either person completed technical implementation.
Not: A future camera/Jetson requirement does not mean Oğuzhan selected, ordered or received that hardware.
