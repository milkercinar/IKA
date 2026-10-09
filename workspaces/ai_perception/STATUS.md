# Status - AI / Perception

Son güncelleme: 2026-10-09

- Ana sorumlular: Mustafa İlker Çınar + Baran Azabağaoğlu
- Genel durum: READY_FOR_FIRST_IMPLEMENTATION (İlker laptop AI ortamı doğrulandı)
- Güncel aşama: Exact camera input, detection output, QoS/frame, Gateway ownership and laptop-vs-Jetson boundary documented; no camera or Jetson is selected/available.
- Tamamlanan: Role onboarding, `CONTRACT_USAGE.md`, detection JSON Schema/example and mandatory model/dataset metadata rules. AI-ENV-001: `Dockerfile.ai` pinned (`numpy<2`, torch 2.14.1+cu130, torchvision 0.29.1, onnx/onnxruntime 1.23.2) and verified on İlker's GPU laptop.
- Devam eden: Kayıtlı AI implementation task yok.
- Sıradaki: Gerçek görev sahibini belirleyip `dataset_v0.1` and offline detection/segmentation baseline taskını açmak.
- Engeller: Camera/Jetson exact models, dataset classes and actual JetPack stack TBD; AI requirements must feed H0-H2 hardware review before Ahmet's CAD handoff.
- Son doğrulama: 2026-10-09 `ika-dev-ai` container (Jammy/Humble, Python 3.10) on host Ubuntu 24.04.4 + driver 595.99.02 / RTX 3050 Ti 4 GB: torch CUDA available, CUDA matmul, cv2 4.5.4, cv_bridge, vision_msgs, onnx/onnxruntime (CPU provider) passed. No model, camera, Jetson or Gazebo test run.

Not: ekip documentation/setup work does not mean İlker or Baran completed the technical implementation.
